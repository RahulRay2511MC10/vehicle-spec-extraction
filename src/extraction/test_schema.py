
from pydantic import ValidationError
from src.extraction.schemas import VehicleSpecification


# Test 1: Valid specification
specification = VehicleSpecification(
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    brake_type="Front disc brake",
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=27,
    equivalent_unit="lb-ft",
    source_page=636
)

print("VALID OUTPUT:")
print(specification.model_dump())


# Test 2: Invalid data type
try:
    VehicleSpecification(
        component="Brake caliper guide pin bolts",
        vehicle="2014 Ford F-150",
        brake_type="Front disc brake",
        torque_value="thirty-seven",
        torque_unit="Nm",
        source_page=636
    )

except ValidationError as error:
    print("\nVALIDATION ERROR:")
    print(error)

# Test 3: Missing optional fields
missing_specification = VehicleSpecification(
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150"
)

print("\nMISSING SPECIFICATION TEST:")
print(missing_specification.model_dump())

# Verify that missing torque is represented as None
assert missing_specification.torque_value is None

print("\nOptional field test passed!")
