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

specification = VehicleSpecification(
    specification_type="torque",
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=27,
    equivalent_unit="lb-ft",
    source_page=636
)

result = validate_torque(specification, context)

print("\n===== VALID TORQUE SPECIFICATION TEST =====")
print(result)

if result["is_valid"]:
    print("\nPASS: Correct torque specification was accepted.")
else:
    print("\nFAIL: Correct torque specification was rejected.")
