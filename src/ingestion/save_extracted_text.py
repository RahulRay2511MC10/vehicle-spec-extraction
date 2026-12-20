import json
from pathlib import Path

from src.ingestion.pdf_loader import extract_text_from_pdf


PDF_PATH = "data/raw/workshop_manual.pdf"
OUTPUT_PATH = "data/processed/extracted_text.json"


def save_extracted_text():

    # Extract text page by page
    documents = extract_text_from_pdf(PDF_PATH)

    # Create the output directory if necessary
    Path(OUTPUT_PATH).parent.mkdir(parents=True, exist_ok=True)

    # Save text and metadata as JSON
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(documents, file, ensure_ascii=False, indent=2)

    print(f"Saved {len(documents)} pages to {OUTPUT_PATH}")


if __name__ == "__main__":
    save_extracted_text()