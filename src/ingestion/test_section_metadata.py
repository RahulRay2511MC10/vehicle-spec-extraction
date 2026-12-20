
import json

from src.ingestion.section_metadata import assign_section_metadata


# Load the cleaned PDF pages
with open(
    "data/processed/cleaned_text.json",
    "r",
    encoding="utf-8"
) as file:
    documents = json.load(file)


# Assign section metadata
updated_documents = assign_section_metadata(documents)


# Inspect important pages
test_pages = [258, 309, 316, 330, 340, 390, 398, 437]

for page_number in test_pages:

    # Find the requested PDF page
    for document in updated_documents:

        if document["metadata"]["page"] == page_number:

            print("\n" + "=" * 60)
            print("PDF PAGE:", page_number)
            print("SECTION:", document["metadata"]["section"])
            print(
                "AXLE CONFIGURATION:",
                document["metadata"]["axle_configuration"]
            )
            break
