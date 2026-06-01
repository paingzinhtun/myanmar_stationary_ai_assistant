from __future__ import annotations

import hashlib
import math
import os
import re
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

from business_context import build_full_business_context
from prompts import RETRIEVAL_ANSWER_PROMPT, SYSTEM_PROMPT

try:
    import chromadb
except ImportError as error:
    raise ImportError(
        "ChromaDB is required for local RAG retrieval. Install project dependencies with "
        "`pip install -r requirements.txt` and run this script again."
    ) from error


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHUNKS_PATH = PROJECT_ROOT / "data" / "processed" / "document_chunks.csv"
CHROMA_DIR = PROJECT_ROOT / "ai" / "chroma_store"
COLLECTION_NAME = "shop_documents"
EMBEDDING_DIMENSION = 384
TOP_K = 4

TEST_QUESTIONS = [
    "Which products should I reorder this week?",
    "What should we do with slow-moving products?",
    "How should we handle damaged goods?",
    "When should we reorder fast-moving products?",
    "What should we check before ordering from suppliers?",
]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9]+", text.lower())


def embed_text(text: str, dimension: int = EMBEDDING_DIMENSION) -> list[float]:
    vector = [0.0] * dimension
    tokens = tokenize(text)

    for token in tokens:
        digest = hashlib.md5(token.encode("utf-8")).hexdigest()
        index = int(digest[:8], 16) % dimension
        sign = 1.0 if int(digest[8:10], 16) % 2 == 0 else -1.0
        vector[index] += sign

    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        return vector
    return [value / norm for value in vector]


def get_chroma_collection():
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(name=COLLECTION_NAME)


def load_document_chunks() -> pd.DataFrame:
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            f"Document chunks not found: {CHUNKS_PATH}. Run `python ai/ingest_documents.py` first."
        )
    return pd.read_csv(CHUNKS_PATH)


def build_or_refresh_index() -> tuple[int, int]:
    chunks = load_document_chunks()
    collection = get_chroma_collection()

    if chunks.empty:
        return 0, collection.count()

    ids = chunks["chunk_id"].astype(str).tolist()
    documents = chunks["text"].astype(str).tolist()
    embeddings = [embed_text(text) for text in documents]
    metadatas = [
        {
            "file_name": row["file_name"],
            "source_path": row["source_path"],
        }
        for _, row in chunks.iterrows()
    ]

    collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)
    return len(ids), collection.count()


def retrieve_context(question: str, top_k: int = TOP_K) -> list[dict[str, str]]:
    build_or_refresh_index()
    collection = get_chroma_collection()

    results = collection.query(
        query_embeddings=[embed_text(question)],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    contexts = []
    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for chunk_id, text, metadata, distance in zip(ids, documents, metadatas, distances):
        contexts.append(
            {
                "chunk_id": chunk_id,
                "file_name": metadata.get("file_name", ""),
                "source_path": metadata.get("source_path", ""),
                "text": text,
                "distance": distance,
            }
        )

    return contexts


def format_context(context: list[dict[str, str]]) -> str:
    parts = []
    for item in context:
        parts.append(
            f"Source: {item['file_name']} | Chunk: {item['chunk_id']}\n{item['text']}"
        )
    return "\n\n---\n\n".join(parts)


def generate_answer(
    question: str,
    context: list[dict[str, str]],
    business_context: str | None = None,
) -> str:
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.getenv("OPENAI_API_KEY")
    context_text = format_context(context)
    business_context = business_context or build_full_business_context(question)

    if api_key and api_key != "your_openai_api_key_here":
        return generate_openai_answer(question, context_text, business_context, api_key)

    return generate_retrieval_answer(question, context, business_context)


def generate_openai_answer(question: str, context_text: str, business_context: str, api_key: str) -> str:
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        user_prompt = RETRIEVAL_ANSWER_PROMPT.format(
            question=question,
            context=context_text,
            business_context=business_context,
        )
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content.strip()
    except Exception as error:
        fallback = generate_retrieval_answer(question, [], business_context)
        return (
            "OpenAI generation was not available, so here is a retrieval-based answer.\n\n"
            f"{fallback}\n\nOpenAI error: {error}"
        )


def generate_retrieval_answer(
    question: str,
    context: list[dict[str, str]],
    business_context: str | None = None,
) -> str:
    if not context and not business_context:
        return (
            "I could not find relevant shop document or business context for this question. "
            "Please check whether documents have been ingested and analytics have been run."
        )

    sections = []
    if business_context:
        sections.append("Structured business context:\n" + business_context)

    relevant_notes = extract_relevant_notes(question, context) if context else []
    if not relevant_notes:
        relevant_notes = [
            {
                "file_name": item["file_name"],
                "text": summarize_chunk(item["text"], max_sentences=1),
            }
            for item in context[:TOP_K]
        ]

    if relevant_notes:
        bullet_points = [f"- {note['text']} ({note['file_name']})" for note in relevant_notes[:6]]
        sections.append("Relevant shop document notes:\n" + "\n".join(bullet_points))

    return (
        "Based on the shop documents and analytics data:\n\n"
        + "\n\n".join(sections)
        + "\n\nRecommended action: use the structured data for product decisions, and use the document notes for operating rules and policy guidance."
    )


def extract_relevant_notes(question: str, context: list[dict[str, str]]) -> list[dict[str, str]]:
    question_terms = {
        token
        for token in tokenize(question)
        if len(token) >= 4 and token not in {"what", "when", "with", "from", "should", "before"}
    }
    notes = []

    for item in context:
        for sentence in split_sentences(item["text"]):
            if looks_like_fragment(sentence):
                continue
            sentence_terms = set(tokenize(sentence))
            score = len(question_terms & sentence_terms)
            if score > 0:
                notes.append(
                    {
                        "file_name": item["file_name"],
                        "text": sentence.strip(),
                        "score": score,
                    }
                )

    notes.sort(key=lambda note: note["score"], reverse=True)
    deduped = []
    seen = set()
    for note in notes:
        normalized = note["text"].lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        deduped.append(note)
    return deduped


def looks_like_fragment(sentence: str) -> bool:
    stripped = sentence.strip()
    if not stripped:
        return True
    first_character = stripped[0]
    return first_character.islower()


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", cleaned) if sentence.strip()]


def summarize_chunk(text: str, max_sentences: int = 3) -> str:
    sentences = split_sentences(text)
    selected = sentences[:max_sentences]
    return " ".join(selected)


def ask_assistant(question: str) -> str:
    context = retrieve_context(question)
    business_context = build_full_business_context(question)
    return generate_answer(question, context, business_context)


def main() -> None:
    print("Myanmar Stationary Retail RAG Assistant")
    print("=" * 72)

    for index, question in enumerate(TEST_QUESTIONS, start=1):
        print(f"\nQuestion {index}: {question}")
        print("-" * 72)
        answer = ask_assistant(question)
        print(answer)


if __name__ == "__main__":
    main()
