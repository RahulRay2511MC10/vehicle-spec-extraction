
import re

from src.validation.evidence_matcher import get_retrieved_page_evidence


def normalize_text(text):
    """Normalize text while preserving meaningful words."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def vehicle_matches(expected_vehicle, evidence):
    """Check vehicle year and model against manual evidence."""

    expected = normalize_text(expected_vehicle)
    actual = normalize_text(evidence)

    # Extract the vehicle year.
    expected_year = re.search(r"\b20\d{2}\b", expected)
    actual_year = re.search(r"\b20\d{2}\b", actual)

    if not expected_year or not actual_year:
        return False

    if expected_year.group() != actual_year.group():
        return False

    # Check the F-150 model, allowing Ford to be omitted
    # from the workshop manual's title.
    expected_model = "f 150" in expected or "f150" in expected
    actual_model = "f 150" in actual or "f150" in actual

    return expected_model and actual_model



def normalize_capacity_unit(unit):
    """Normalize common fluid capacity units."""
    unit = unit.lower().strip()

    unit_mapping = {
        "ml": "ml",
        "l": "L",
        "liter": "L",
        "liters": "L",
        "litre": "L",
        "litres": "L",
        "pt": "pt",
        "pint": "pt",
        "pints": "pt",
        "qt": "qt",
        "quart": "qt",
        "quarts": "qt",
        "gal": "gal",
        "gallon": "gal",
        "gallons": "gal"
    }

    return unit_mapping.get(unit)


def component_matches(component, section):
    """Check whether the requested component matches the section."""
    expected = set(normalize_text(component).split())
    actual = set(normalize_text(section).split())

    return bool(expected) and expected.issubset(actual)


def validate_fluid_capacity(specification, context):

    # 1. Check whether the primary capacity exists.
    if specification.capacity_value is None:
        return {
            "is_valid": False,
            "message": "Fluid capacity value is missing."
        }

    expected_unit = normalize_capacity_unit(
        specification.capacity_unit or ""
    )

    if expected_unit is None:
        return {
            "is_valid": False,
            "message": "Unsupported or missing capacity unit."
        }

    # 2. Extract page-specific evidence.
    page_evidence = get_retrieved_page_evidence(context)

    if not page_evidence:
        return {
            "is_valid": False,
            "message": "No page evidence was found."
        }
    
    # Verify vehicle identity using the retrieved evidence.
    if not vehicle_matches(
        specification.vehicle,
        context
    ):
        return {
            "is_valid": False,
            "message": "Vehicle identity does not match the evidence."
        }


    # 3. Prepare expected values.
    expected_value = float(specification.capacity_value)
    expected_equivalent = specification.capacity_equivalent_value

    expected_equivalent_unit = normalize_capacity_unit(
        specification.capacity_equivalent_unit or ""
    )

    expected_component = specification.component
    expected_fluid = normalize_text(specification.fluid_name or "")

    if not expected_fluid:
        return {
            "is_valid": False,
            "message": "Fluid name is missing."
        }

    # 4. Collect matching capacity specifications.
    observed_specifications = set()

    for page_number, page_text in page_evidence.items():

        

        lines = [
            line.strip()
            for line in page_text.splitlines()
            if line.strip()
        ]

        # Identify the section heading.
        section_lines = [
            line for line in lines
            if "SECTION" in line.upper()
        ]

        section_context = " ".join(section_lines)

        # Ensure the requested component belongs to this section.
        if not component_matches(
            expected_component,
            section_context
        ):
            continue

        # 5. Find the requested fluid name across multiple lines.
        normalized_page = normalize_text(" ".join(lines))

        if expected_fluid not in normalized_page:
            continue

        # Find the line containing the beginning of the fluid name.
        fluid_words = expected_fluid.split()
        fluid_start = None

        for index in range(len(lines)):

            window = normalize_text(" ".join(lines[index:index + 4]))

            if " ".join(fluid_words) in window:
                fluid_start = index
                break

        if fluid_start is None:
            continue

        # 6. Read the nearby capacity evidence.
        # The manual may place primary and equivalent capacities
        # on separate lines after the fluid name.
        evidence_window = " ".join(
            lines[fluid_start:fluid_start + 12]
        )

        capacity_pattern = (
            r"(\d[\d,]*(?:\.\d+)?)\s*"
            r"(ml|liters?|litres?|l|pt|pints?|qt|quarts?|"
            r"gal|gallons?)\b"
        )

        matches = re.findall(
            capacity_pattern,
            evidence_window,
            flags=re.IGNORECASE
        )

        capacities = []

        for value, unit in matches:

            normalized_unit = normalize_capacity_unit(unit)

            if normalized_unit is not None:
                capacities.append(
                    (float(value.replace(",", "")), normalized_unit)
                )

        # Separate primary and equivalent capacities.
        primary_values = [
            value for value, unit in capacities
            if unit == expected_unit
        ]

        if not primary_values:
            continue

        primary_value = primary_values[0]

        equivalent_value = None

        if expected_equivalent_unit is not None:

            equivalent_values = [
                value for value, unit in capacities
                if unit == expected_equivalent_unit
            ]

            if equivalent_values:
                equivalent_value = equivalent_values[0]

        observed_specifications.add(
            (primary_value, equivalent_value)
        )


  

    # 7. Reject missing evidence.
    if not observed_specifications:
        return {
            "is_valid": False,
            "message": "No matching fluid capacity was found."
        }

    # 8. Reject conflicting specifications.
    if len(observed_specifications) > 1:
        return {
            "is_valid": False,
            "message": "Conflicting fluid capacities were found."
        }

    observed_value, observed_equivalent = next(
        iter(observed_specifications)
    )

    # 9. Compare the primary capacity.
    if abs(observed_value - expected_value) >= 0.01:
        return {
            "is_valid": False,
            "message": "Primary fluid capacity does not match."
        }

    # 10. Compare the equivalent capacity when supplied.
    if expected_equivalent is not None:

        if expected_equivalent_unit is None:
            return {
                "is_valid": False,
                "message": "Equivalent capacity unit is missing or unsupported."
            }

        if observed_equivalent is None:
            return {
                "is_valid": False,
                "message": "Equivalent fluid capacity was not found."
            }

        if abs(
            observed_equivalent - float(expected_equivalent)
        ) >= 0.01:
            return {
                "is_valid": False,
                "message": "Equivalent fluid capacity does not match."
            }

    return {
        "is_valid": True,
        "message": (
            "Fluid name, component and available capacity "
            "values match the evidence."
        )
    }
