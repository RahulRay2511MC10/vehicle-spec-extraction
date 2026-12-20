
from src.extraction.schemas import VehicleSpecification
from src.validation.part_number_validator import validate_part_number


# Simulated evidence based on the actual page 812 table.
context = """
[SOURCE PAGE: 812]
Hydraulic Control Unit (HCU)
SECTION 206-09: Anti-Lock Brake System (ABS) and Stability Control
2014 F-150 Workshop Manual

Item
Part
Number
Description
6
2C215
HCU (also part of 2C405)
7
2C304
HCU bracket (also part of 2C405)
8
W506424
HCU bracket bolts (3 required)
"""


def run_test(component, part_number, expected_result, test_name):

    specification = VehicleSpecification(
        specification_type="part_number",
        component=component,
        vehicle="2014 Ford F-150",
        part_number=part_number,
        source_page=812
    )

    result = validate_part_number(
        specification=specification,
        context=context
    )

    print(f"\n===== {test_name} =====")
    print("Component:", component)
    print("Part number:", part_number)
    print("Validation:", result["is_valid"])
    print("Message:", result["message"])

    assert result["is_valid"] == expected_result

    print("PASS")


# Test 1: Correct HCU part number.
run_test(
    "Hydraulic Control Unit (HCU)",
    "2C215",
    True,
    "CORRECT HCU PART NUMBER"
)

# Test 2: HCU bracket number must not match HCU.
run_test(
    "Hydraulic Control Unit (HCU)",
    "2C304",
    False,
    "WRONG COMPONENT"
)

# Test 3: HCU bracket bolts must not match HCU.
run_test(
    "Hydraulic Control Unit (HCU)",
    "2C304",
    False,
    "WRONG PART NUMBER FOR HCU"
)

print("\nALL PART-NUMBER VALIDATION TESTS PASSED.")
specification = VehicleSpecification(
    specification_type="part_number",
    component="Hydraulic Control Unit (HCU)",
    vehicle="2015 Ford F-150",
    part_number="2C215",
    source_page=812
)

result = validate_part_number(
    specification=specification,
    context=context
)

print("\n===== WRONG VEHICLE TEST =====")
print("Validation:", result["is_valid"])
print("Message:", result["message"])

assert result["is_valid"] is False

print("PASS: Wrong vehicle identification was rejected.")
# Context contains HCU information but no part-number table.
missing_table_context = """
[SOURCE PAGE: 812]
Hydraulic Control Unit (HCU)
SECTION 206-09: Anti-Lock Brake System
2014 F-150 Workshop Manual

The HCU is part of the anti-lock braking system.
The HCU must be replaced if it fails testing.
"""

specification = VehicleSpecification(
    specification_type="part_number",
    component="Hydraulic Control Unit (HCU)",
    vehicle="2014 Ford F-150",
    part_number="2C215",
    source_page=812
)

result = validate_part_number(
    specification=specification,
    context=missing_table_context
)

print("\n===== MISSING TABLE EVIDENCE TEST =====")
print("Validation:", result["is_valid"])
print("Message:", result["message"])

assert result["is_valid"] is False

print("PASS: Missing table evidence was rejected.")
specification = VehicleSpecification(
    specification_type="part_number",
    component="HCU bracket",
    vehicle="2014 Ford F-150",
    part_number="2C215",
    source_page=812
)

result = validate_part_number(
    specification=specification,
    context=context
)

print("\n===== PART NUMBER / COMPONENT MISMATCH =====")
print("Validation:", result["is_valid"])
print("Message:", result["message"])

assert result["is_valid"] is False

print("PASS: Part number belonging to another component was rejected.")
specification = VehicleSpecification(
    specification_type="part_number",
    component="Hydraulic Control Unit (HCU)",
    vehicle="2014 Ford F-150",
    part_number="XYZ999",
    source_page=812
)

result = validate_part_number(
    specification=specification,
    context=context
)

print("\n===== FABRICATED PART NUMBER TEST =====")
print("Validation:", result["is_valid"])
print("Message:", result["message"])

assert result["is_valid"] is False

print("PASS: Fabricated part number was rejected.")