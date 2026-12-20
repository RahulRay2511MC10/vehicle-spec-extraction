import pymupdf
from pathlib import Path


def extract_text_from_pdf(pdf_path):
    """
    Extract text page by page from a PDF.

    Returns a list of dictionaries containing
    page text and metadata.
    """

    documents = []

    # Open the PDF document
    pdf = pymupdf.open(pdf_path)

    # Iterate through every page
    for page_number, page in enumerate(pdf):

        # Extract text from the current page
        text = page.get_text("text")

        # Skip pages with no extractable text
        if not text.strip():
            continue

        # Store text along with its metadata
        documents.append({
            "text": text,
            "metadata": {
                "source": Path(pdf_path).name,
                "page": page_number + 1
            }
        })

    pdf.close()

    return documents