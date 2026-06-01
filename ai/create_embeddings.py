from __future__ import annotations

from pathlib import Path

from rag_assistant import CHROMA_DIR, CHUNKS_PATH, build_or_refresh_index


def main() -> None:
    print("Creating local ChromaDB embeddings for shop documents...")

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            f"Document chunks not found: {CHUNKS_PATH}. Run `python ai/ingest_documents.py` first."
        )

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    added_count, total_count = build_or_refresh_index()

    print(f"Input chunks: {CHUNKS_PATH}")
    print(f"ChromaDB path: {CHROMA_DIR}")
    print(f"Chunks embedded or updated: {added_count}")
    print(f"Total chunks in vector store: {total_count}")
    print("Embedding creation completed successfully.")


if __name__ == "__main__":
    main()
