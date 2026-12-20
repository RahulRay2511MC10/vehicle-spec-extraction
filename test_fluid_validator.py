
from src.validation.fluid_validator import validate_fluid_capacity
from src.extraction.schemas import VehicleSpecification

context = """
[SOURCE PAGE: 636]

2014 F-150 Workshop Manual

SECTION 206-03: Front Disc Brake

High Performance DOT 3
Motor Vehicle Brake Fluid
1,420 ml
(3 pt)
"""

specification = VehicleSpecification(
    specification_type="fluid_capacity",
    component="Front Disc Brake",
    vehicle="2015 Ford F-150",
    fluid_name="High Performance DOT 3 Motor Vehicle Brake Fluid",
    capacity_value=1420.0,
    capacity_unit="ml",
    capacity_equivalent_value=3.0,
    capacity_equivalent_unit="pt",
    source_page=636
)

result = validate_fluid_capacity(specification, context)

print("\n===== FLUID VEHICLE VALIDATION =====")
print("Validation status:", result["is_valid"])
print("Message:", result["message"])
assert result["is_valid"] is False, (
    "FAIL: Incorrect vehicle identity was accepted."
)

print("PASS: Incorrect vehicle identity was rejected.")
