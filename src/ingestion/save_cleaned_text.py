
import json
from pathlib import Path

from src.ingestion.cleaner import clean_text

INPUT_PATH = "data/processed/extracted_text.json"
OUTPUT_PATH = "data/processed/cleaned_text.json"


def save_cleaned_text():

    # Load the original extracted pages
    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        documents = json.load(file)

    cleaned_documents = []

    for document in documents:

        # Clean the page text
        cleaned_page = clean_text(document["text"])

        # Preserve the original metadata
        cleaned_documents.append({
            "text": cleaned_page,
            "metadata": document["metadata"]
        })

    # Create the output directory if necessary
    Path(OUTPUT_PATH).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save cleaned pages as JSON
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(
            cleaned_documents,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("Cleaning completed!")
    print("Original pages:", len(documents))
    print("Cleaned pages:", len(cleaned_documents))
    print("Output:", OUTPUT_PATH)


if __name__ == "__main__":
    save_cleaned_text()
