from src.ingestion.pdf_loader import extract_text_from_pdf

PDF_PATH = "data/raw/workshop_manual.pdf"


def test_pdf_extraction():

    documents = extract_text_from_pdf(PDF_PATH)

    # Total pages containing extractable text
    total_pages = len(documents)

    # Calculate total extracted characters
    total_characters = sum(
        len(doc["text"]) for doc in documents
    )

    # Identify pages with very little text
    short_pages = [
        doc["metadata"]["page"]
        for doc in documents
        if len(doc["text"].strip()) < 50
    ]

    print("\n===== PDF EXTRACTION REPORT =====")
    print(f"Pages containing text: {total_pages}")
    print(f"Total extracted characters: {total_characters}")
    print(f"Pages with fewer than 50 characters: {len(short_pages)}")

    print("\nFirst page metadata:")
    print(documents[0]["metadata"])

    print("\nFirst 300 characters:")
    print(documents[0]["text"][:300])


if __name__ == "__main__":
    test_pdf_extraction()