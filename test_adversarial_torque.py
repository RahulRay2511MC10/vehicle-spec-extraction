
from src.validation.torque_validator import validate_torque
from src.extraction.schemas import VehicleSpecification

context = """
[SOURCE PAGE: 636]

2014 Ford F-150

SECTION 206-03: Front Disc Brake

Description
Nm lb-ft lb-in

Brake caliper guide pin bolts
37
27
—
"""

# The retrieved evidence is for front brakes,
# but the prediction claims it is for rear brakes.
specification = VehicleSpecification(
    specification_type="torque",
    component="Rear brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    torque_value=37.0,
    torque_unit="Nm",
    equivalent_value=27.0,
    equivalent_unit="lb-ft"
)

result = validate_torque(specification, context)

print("\n===== ADVERSARIAL TEST: FRONT/REAR MISMATCH =====")
print("Validation status:", result["is_valid"])
print("Message:", result["message"])

assert result["is_valid"] is False, (
    "FAIL: Front brake torque was accepted for a rear brake component."
)

print("PASS: Front/rear component mismatch was rejected.")
