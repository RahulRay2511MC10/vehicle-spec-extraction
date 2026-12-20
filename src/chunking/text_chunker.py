
import json
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.ingestion.section_metadata import assign_section_metadata

def load_cleaned_documents(file_path):
    """Load the cleaned page-level documents from JSON."""

    with open(file_path, "r", encoding="utf-8") as file:
        documents = json.load(file)

    return documents


def create_chunks(documents):
    """Split each page into smaller chunks while preserving metadata."""

    # Configure the recursive text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", " ", ""],
        length_function=len
    )

    all_chunks = []

    for document in documents:

        # Extract page text and its metadata
        page_text = document["text"]
        metadata = document["metadata"]

        # Split the current page into smaller text pieces
        page_chunks = text_splitter.split_text(page_text)

        # Store every chunk with its original page metadata
        for chunk in page_chunks:
            all_chunks.append({
                "text": chunk,
                "metadata": metadata.copy()
            })

    return all_chunks


def save_chunks(chunks, output_path):
    """Save all generated chunks as JSON."""

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=2
        )

    print(f"Saved {len(chunks)} chunks to {output_path}")


if __name__ == "__main__":

    INPUT_PATH = "data/processed/cleaned_text.json"
    OUTPUT_PATH = "data/processed/chunks.json"

    # Load the cleaned PDF pages
    documents = load_cleaned_documents(INPUT_PATH)

    # Attach section and axle configuration metadata
    documents = assign_section_metadata(documents)

    # Generate chunks without changing their text or boundaries
    chunks = create_chunks(documents)

    # Save chunks with the new metadata
    save_chunks(chunks, OUTPUT_PATH)