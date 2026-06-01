from __future__ import annotations

import csv
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_DIR = PROJECT_ROOT / "data" / "documents"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "document_chunks.csv"

MIN_CHUNK_SIZE = 500
MAX_CHUNK_SIZE = 800
CHUNK_OVERLAP = 100


def load_text_documents(documents_dir: Path = DOCUMENTS_DIR) -> list[dict[str, str]]:
    documents = []
    for file_path in sorted(documents_dir.glob("*.txt")):
        text = file_path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        documents.append(
            {
                "file_name": file_path.name,
                "source_path": str(file_path),
                "text": text,
            }
        )
    return documents


def split_text_into_chunks(
    text: str,
    min_chunk_size: int = MIN_CHUNK_SIZE,
    max_chunk_size: int = MAX_CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    normalized_text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    chunks = []
    start = 0

    while start < len(normalized_text):
        end = min(start + max_chunk_size, len(normalized_text))

        if end < len(normalized_text):
            split_at = find_split_position(normalized_text, start, end, min_chunk_size)
            end = split_at if split_at > start else end

        chunk = normalized_text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(normalized_text):
            break

        start = max(0, end - overlap)

    return chunks


def find_split_position(text: str, start: int, end: int, min_chunk_size: int) -> int:
    preferred_start = start + min_chunk_size
    paragraph_break = text.rfind("\n", preferred_start, end)
    if paragraph_break != -1:
        return paragraph_break

    sentence_break = max(
        text.rfind(". ", preferred_start, end),
        text.rfind("? ", preferred_start, end),
        text.rfind("! ", preferred_start, end),
    )
    if sentence_break != -1:
        return sentence_break + 1

    space_break = text.rfind(" ", preferred_start, end)
    if space_break != -1:
        return space_break

    return end


def create_document_chunks(documents: list[dict[str, str]]) -> list[dict[str, str]]:
    rows = []

    for document in documents:
        chunks = split_text_into_chunks(document["text"])
        for local_chunk_index, chunk_text in enumerate(chunks, start=1):
            chunk_id = f"{Path(document['file_name']).stem}_{local_chunk_index:03d}"
            rows.append(
                {
                    "chunk_id": chunk_id,
                    "file_name": document["file_name"],
                    "text": chunk_text,
                    "source_path": document["source_path"],
                }
            )

    return rows


def save_chunks(chunks: list[dict[str, str]], output_path: Path = OUTPUT_PATH) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["chunk_id", "file_name", "text", "source_path"])
        writer.writeheader()
        writer.writerows(chunks)


def main() -> None:
    documents = load_text_documents()
    chunks = create_document_chunks(documents)
    save_chunks(chunks)

    print(f"Documents loaded: {len(documents)}")
    print(f"Chunks created: {len(chunks)}")
    print(f"Output path: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
