
import re


def assign_section_metadata(documents):
    """
    Track the active manual section across pages.

    When a new section heading appears:
    - Store its section number.
    - Store the axle configuration if it is 205-02A or 205-02B.
    - Reset the axle configuration for unrelated sections.
    """

    updated_documents = []

    active_section = None
    active_axle_configuration = None

    # Detect section headings in the extracted PDF text
    section_pattern = re.compile(
        r"SECTION\s+(\d{3}-\d{2}[A-Z]?)\s*:",
        re.IGNORECASE
    )

    for document in documents:

        # Copy the document so the original data is not modified
        updated_document = {
            "text": document["text"],
            "metadata": document["metadata"].copy()
        }

        page_text = document["text"]

        # Find section headings present on this page
        matches = list(section_pattern.finditer(page_text))

        for match in matches:
            section_code = match.group(1).upper()

            active_section = section_code

            # Identify the axle configuration
            if section_code == "205-02A":
                active_axle_configuration = (
                    "Ford 8.8-Inch Ring Gear"
                )

            elif section_code == "205-02B":
                active_axle_configuration = (
                    "Ford 9.75-Inch Ring Gear"
                )

            else:
                # Avoid carrying an old axle configuration
                # into an unrelated manual section
                active_axle_configuration = None

        # Attach the active section information to this page
        updated_document["metadata"]["section"] = active_section

        updated_document["metadata"]["axle_configuration"] = (
            active_axle_configuration
        )

        updated_documents.append(updated_document)

    return updated_documents
