
import re

from src.validation.evidence_matcher import get_retrieved_page_evidence


def normalize_text(text):
    """Normalize text while preserving meaningful component words."""
    text = text.lower()
    text = re.sub(r"\bbolts\b", "bolt", text)
    text = re.sub(r"\bnuts\b", "nut", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_unit(unit):
    """Convert common torque unit variations into standard forms."""
    unit = unit.lower().replace(" ", "").replace("-", "")

    if unit == "nm":
        return "Nm"

    if unit in ("lbft", "lbsft"):
        return "lb-ft"

    return None


def component_matches(component, evidence):
    """
    Check whether the important component words appear
    in the evidence block.

    Directional words such as front/rear must be supported
    by either the evidence or the section heading.
    """
    expected = set(normalize_text(component).split())
    actual = set(normalize_text(evidence).split())

    # Check all requested component words.
    return bool(expected) and expected.issubset(actual)


def extract_table_values(lines, component_index):
    """
    Extract torque values from the three table columns:
    Nm, lb-ft and lb-in.

    Supports both:
    250 184
    —

    And separate lines:
    250
    184
    —
    """

    values = []

    # Read the lines immediately following the component description.
    for line in lines[component_index + 1:component_index + 6]:

        line = line.strip()

        if not line:
            continue

        # Stop when another component description begins.
        if re.search(r"[a-zA-Z]", line):
            break

        # Extract all numerical values from this line.
        tokens = re.findall(
            r"\d+(?:\.\d+)?|—|–|-",
            line
        )

        if not tokens:
            break

        for token in tokens:

            # Preserve empty cells to maintain column alignment.
            if token in ("—", "–", "-"):
                values.append(None)

            else:
                values.append(float(token))

            # We only need the three torque columns.
            if len(values) == 3:
                return values

    return values


def value_matches(expected_value, expected_unit, evidence):
    """Check whether the requested value and unit occur together."""
    pattern = r"(\d+(?:\.\d+)?)\s*(Nm|lb[- ]?ft)\b"

    for value, unit in re.findall(
        pattern, evidence, flags=re.IGNORECASE
    ):
        found_unit = normalize_unit(unit)

        if (
            found_unit == expected_unit
            and abs(float(value) - float(expected_value)) < 0.01
        ):
            return True

    return False



def validate_torque(specification, context):

    # 1. Check whether the extracted torque exists.
    if specification.torque_value is None:
        return {
            "is_valid": False,
            "message": "Torque specification is missing."
        }

    expected_unit = normalize_unit(
        specification.torque_unit or ""
    )

    if expected_unit is None:
        return {
            "is_valid": False,
            "message": "Unsupported or missing torque unit."
        }

    # 2. Extract page-specific evidence.
    page_evidence = get_retrieved_page_evidence(context)

    if not page_evidence:
        return {
            "is_valid": False,
            "message": "No page evidence was found."
        }

    expected_value = float(specification.torque_value)
    expected_equivalent = specification.equivalent_value
    expected_equivalent_unit = normalize_unit(
        specification.equivalent_unit or ""
    )

    component = specification.component

    # 3. Check vehicle identity when explicitly stated
    # in the supplied evidence.
    expected_vehicle = normalize_text(specification.vehicle)

    vehicle_pattern = r"\b(20\d{2}\s+Ford\s+F[\s-]?150)\b"

    evidence_vehicles = set(
        normalize_text(match)
        for match in re.findall(
            vehicle_pattern,
            context,
            flags=re.IGNORECASE
        )
    )

    if evidence_vehicles:
        if expected_vehicle not in evidence_vehicles:
            return {
                "is_valid": False,
                "message": "Vehicle identity does not match the evidence."
            }

    # 4. Collect all matching torque specifications.
    table_specifications = set()
    procedure_specifications = set()
        # Check whether the evidence belongs to the requested brake type.
    expected_brake_type = normalize_text(
        specification.brake_type or ""
    )

    if expected_brake_type:
        matching_page_evidence = {}

        for page_number, page_text in page_evidence.items():

            # Read section headings from the retrieved page evidence.
            section_headings = [
                line
                for line in page_text.splitlines()
                if "section" in normalize_text(line).split()
            ]

            # Combine and normalize the section headings.
            section_text = normalize_text(" ".join(section_headings))

            # Keep only pages whose section matches the requested brake type.
            if expected_brake_type in section_text:
                matching_page_evidence[page_number] = page_text

        # Reject if the requested brake type cannot be verified.
        if not matching_page_evidence:
            return {
                "is_valid": False,
                "message": (
                    f"Brake type mismatch or insufficient section evidence. "
                    f"Expected: {specification.brake_type}"
                )
            }

        # Continue torque validation only with matching pages.
        page_evidence = matching_page_evidence

    for page_number, page_text in page_evidence.items():
        print(f"\nChecking evidence from page: {page_number}")

        lines = [
            line.strip()
            for line in page_text.splitlines()
            if line.strip()
        ]

        section_context = " ".join(
            line for line in lines
            if "SECTION" in line.upper()
        )

        # Detect both same-line and separate-line headers.
        header_found = False

        for i in range(len(lines) - 1):
            if (
                "Nm" in lines[i]
                and "lb-ft" in lines[i]
            ):
                header_found = True
                break

            if (
                lines[i].lower() == "nm"
                and lines[i + 1].lower() in ("lb-ft", "lb ft")
            ):
                header_found = True
                break

               # 5. Extract table specifications.
        if header_found:

            for index, line in enumerate(lines):

                # Check whether this table line identifies the requested component.
                # Include the section heading to account for front/rear context.
                # Match the component against its own table row, not the entire page.
                if not component_matches(
                    component,
                    section_context + " " + line
                ):
                    continue

                table_values = extract_table_values(lines, index)

                # The first two columns represent Nm and lb-ft.
                # The third column (lb-in) is intentionally kept separate.
                if len(table_values) >= 2 and table_values[0] is not None:

                    table_specifications.add(
                        (
                            table_values[0],
                            table_values[1]
                        )
                    )
                
                # 6. Extract procedure-based specifications.
            # Associate each torque value with its nearest relevant
            # fastener instruction instead of using a broad text window.

        for index, line in enumerate(lines):

                # Extract torque values from the current line.
                matches = re.findall(
                    r"(\d+(?:\.\d+)?)\s*(Nm|lb[- ]?ft)\b",
                    line,
                    flags=re.IGNORECASE
                )

                if not matches:
                    continue

                # Look backwards for the nearest instruction describing
                # the component being tightened.
                instruction_lines = []

                for previous_index in range(index - 1, max(-1, index - 5), -1):

                    previous_line = lines[previous_index]

                    # Stop at a numbered procedure step.
                    if re.match(r"^\d+\.?$", previous_line):
                        break

                    instruction_lines.insert(0, previous_line)

                    # Stop when we reach an explicit component instruction.
                    if re.search(
                        r"\b(install|tighten|remove|loosen|hold)\b",
                        previous_line,
                        flags=re.IGNORECASE
                    ):
                        break

                instruction_window = " ".join(
                    instruction_lines + [line]
                )

                combined_evidence = (
                    section_context + " " + instruction_window
                )

                if not component_matches(component, combined_evidence):
                    continue

                nm_values = []
                lbft_values = []

                for value, unit in matches:

                    normalized = normalize_unit(unit)

                    if normalized == "Nm":
                        nm_values.append(float(value))

                    elif normalized == "lb-ft":
                        lbft_values.append(float(value))

                if nm_values and lbft_values:
                    procedure_specifications.add(
                        (nm_values[0], lbft_values[0])
                    )

                elif nm_values:
                    procedure_specifications.add(
                        (nm_values[0], None)
                    )

                elif lbft_values:
                    procedure_specifications.add(
                        (None, lbft_values[0])
                    )
        # 7. Select the strongest available evidence.
    # Prefer torque specifications found in tables.
    # Use procedure-based evidence only when no table evidence exists.

    observed_specifications = (
        table_specifications
        if table_specifications
        else procedure_specifications
    )                
                

    # 7. Reject missing evidence.
    if not observed_specifications:
        return {
            "is_valid": False,
            "message": "No matching torque value was found."
        }
   
   
    # 8. Reject ambiguous specifications.
    if len(observed_specifications) > 1:
        return {
            "is_valid": False,
            "message": "Conflicting torque specifications were found."
        }

    observed_nm, observed_lbft = next(
        iter(observed_specifications)
    )

    # 9. Compare primary torque value and unit.
    actual_value = (
        observed_nm if expected_unit == "Nm"
        else observed_lbft
    )

    if (
        actual_value is None
        or abs(actual_value - expected_value) >= 0.01
    ):
        return {
            "is_valid": False,
            "message": "Primary torque value does not match."
        }

    # 10. Compare equivalent torque when supplied.
    if expected_equivalent is not None:

        if expected_equivalent_unit is None:
            return {
                "is_valid": False,
                "message": "Equivalent torque unit is missing or unsupported."
            }

        actual_equivalent = (
            observed_lbft if expected_unit == "Nm"
            else observed_nm
        )

        if (
            actual_equivalent is None
            or abs(
                actual_equivalent - float(expected_equivalent)
            ) >= 0.01
        ):
            return {
                "is_valid": False,
                "message": "Equivalent torque value does not match."
            }

        # Check that the equivalent unit is the expected unit.
        actual_equivalent_unit = (
            "lb-ft" if expected_unit == "Nm" else "Nm"
        )

        if expected_equivalent_unit != actual_equivalent_unit:
            return {
                "is_valid": False,
                "message": "Equivalent torque unit does not match."
            }

    return {
        "is_valid": True,
        "message": "Torque, equivalent value, component and available vehicle evidence match."
    }
