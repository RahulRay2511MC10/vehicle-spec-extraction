
import re

from src.validation.evidence_matcher import get_retrieved_page_evidence


def normalize_text(text):
    """Normalize text while preserving alphanumeric information."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_part_number(part_number):
    """Normalize part numbers for exact comparison."""
    return re.sub(r"[^A-Z0-9]", "", part_number.upper())


def vehicle_matches(expected_vehicle, evidence):
    """Verify vehicle year and model against manual evidence."""

    expected = normalize_text(expected_vehicle)
    actual = normalize_text(evidence)

    expected_year = re.search(r"\b20\d{2}\b", expected)
    actual_year = re.search(r"\b20\d{2}\b", actual)

    if not expected_year or not actual_year:
        return False

    if expected_year.group() != actual_year.group():
        return False

    expected_model = "f 150" in expected or "f150" in expected
    actual_model = "f 150" in actual or "f150" in actual

    return expected_model and actual_model


def parse_part_number_table(page_text):
    """
    Parse the Item / Part Number / Description table.

    Expected extracted layout:

    Item
    Part
    Number
    Description
    6
    2C215
    HCU
    7
    2C304
    HCU bracket
    """

    lines = [
        line.strip()
        for line in page_text.splitlines()
        if line.strip()
    ]

    normalized_lines = [
        normalize_text(line)
        for line in lines
    ]

    # Locate the actual part-number table header.
    header_index = None

    for i in range(len(normalized_lines) - 3):

        if normalized_lines[i:i + 4] == [
            "item",
            "part",
            "number",
            "description"
        ]:
            header_index = i + 4
            break

    if header_index is None:
        return []

    rows = []
    i = header_index

    # Parse each table row.
    while i < len(lines):

        # Every row begins with an item number.
        if not re.fullmatch(r"\d+", lines[i]):
            i += 1
            continue

        item_number = lines[i]

        # The next line should contain the part number.
        if i + 1 >= len(lines):
            break

        raw_part_number = lines[i + 1]

        # A dash indicates that no separate part number is listed.
        if raw_part_number in ["—", "-", "–"]:
            part_number = None
        elif re.fullmatch(r"[A-Za-z0-9-]+", raw_part_number):
            part_number = raw_part_number
        else:
            i += 1
            continue

        # Description can extend across multiple lines.
        description_lines = []
        j = i + 2

        while j < len(lines):

            # Stop when the next table row begins.
            if (
                re.fullmatch(r"\d+", lines[j])
                and j + 1 < len(lines)
            ):
                break

            description_lines.append(lines[j])
            j += 1

        description = " ".join(description_lines).strip()

        rows.append({
            "item": item_number,
            "part_number": part_number,
            "description": description
        })

        i = j

    return rows


def component_matches_description(component, description):
    """
    Compare the requested component with its table description.
    Ignore parenthetical notes before normalizing the text.
    """

    expected = normalize_text(component)

    # Remove parenthetical notes BEFORE normalization.
    description_without_notes = re.sub(
        r"\([^)]*\)",
        "",
        description
    )

    actual = normalize_text(description_without_notes)

    # Handle Hydraulic Control Unit and its abbreviation.
    if (
        "hydraulic control unit" in expected
        or expected == "hcu"
    ):
        return actual == "hcu"

    # Default: exact normalized description matching.
    return expected == actual
def validate_part_number(specification, context):
    """
    Validate part number using structured table evidence.

    Checks:
    1. Part number is present.
    2. Vehicle identity matches.
    3. Part number occurs in a parsed table row.
    4. That row describes the requested component.
    """

    # STEP 1: Check extracted part number.
    if not specification.part_number:
        return {
            "is_valid": False,
            "message": "Part number is missing."
        }

    expected_part = normalize_part_number(
        specification.part_number
    )

    if not expected_part:
        return {
            "is_valid": False,
            "message": "Part number is invalid."
        }

    # STEP 2: Extract page-specific evidence.
    page_evidence = get_retrieved_page_evidence(context)
    

    for page_number, page_text in page_evidence.items():
       
      

        rows = parse_part_number_table(page_text)

   
      



    if not page_evidence:
        return {
            "is_valid": False,
            "message": "No page evidence was found."
        }

    # STEP 3: Verify vehicle identity.
    if not vehicle_matches(specification.vehicle, context):
        return {
            "is_valid": False,
            "message": "Vehicle identity does not match."
        }

    observed_matches = []

    # STEP 4: Parse and inspect table rows.
    for page_number, page_text in page_evidence.items():

        rows = parse_part_number_table(page_text)

        for row in rows:

            if not row["part_number"]:
                continue

            actual_part = normalize_part_number(
                row["part_number"]
            )

            if actual_part != expected_part:
                continue

            if component_matches_description(
                specification.component,
                row["description"]
            ):
                observed_matches.append({
                    "page": page_number,
                    "item": row["item"],
                    "part_number": row["part_number"],
                    "description": row["description"]
                })

    

    # STEP 5: Return validation result.
    if not observed_matches:
        return {
            "is_valid": False,
            "message": (
                "Part number was not found in a table row "
                "belonging to the requested component."
            )
        }

    return {
        "is_valid": True,
        "message": (
            "Part number matches the requested component "
            "in the manual table."
        )
    }
