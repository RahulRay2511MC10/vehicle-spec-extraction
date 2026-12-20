
from src.extraction.schemas import VehicleSpecification
from src.validation.torque_validator import validate_torque


# Evidence retrieved from the workshop manual
# Evidence retrieved from the workshop manual.
# The page marker is required by the evidence parser.
# Evidence retrieved from the workshop manual.
# The description and torque columns are represented separately.
context = """
[SOURCE PAGE: 636]

Description
Nm lb-ft lb-in
Brake caliper anchor plate bolts
250
184
—
Brake caliper flow bolt
35
26
—
Brake caliper guide pin bolts
37
27
—
"""

# Test 1: Correct torque value
correct_specification = VehicleSpecification(
    specification_type="torque",  # Required by the updated schema
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
   
    torque_value=37,
    torque_unit="Nm",
    source_page=636
)

print("TEST 1: Correct torque")
print(validate_torque(correct_specification, context))


# Test 2: Incorrect torque value
incorrect_specification = VehicleSpecification(
    specification_type="torque",  # Required by the updated schema
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
   
    torque_value=50,
    torque_unit="Nm",
    source_page=636)

print("\nTEST 2: Incorrect torque")
print(validate_torque(incorrect_specification, context))
# Test 3: Correct primary torque but incorrect equivalent torque.
incorrect_equivalent_specification = VehicleSpecification(
    specification_type="torque",
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
  
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=30,       # Incorrect: evidence says 27 lb-ft
    equivalent_unit="lb-ft",
    source_page=636
)

print("\nTEST 3: Incorrect equivalent torque value")
print(validate_torque(incorrect_equivalent_specification, context))
# Test 4: Correct primary torque but incorrect equivalent unit.
incorrect_equivalent_unit_specification = VehicleSpecification(
    specification_type="torque",
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
  
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=27,
    equivalent_unit="Nm",      # Incorrect: should be lb-ft
    source_page=636
)

print("\nTEST 4: Incorrect equivalent torque unit")
print(validate_torque(incorrect_equivalent_unit_specification, context))
# Test 5: Front brake specification with front brake evidence.
front_brake_context = """
[SOURCE PAGE: 636]

SECTION 206-03: Front Disc Brake

Description
Nm lb-ft lb-in
Brake caliper guide pin bolts
37
27
—
"""

front_brake_specification = VehicleSpecification(
    specification_type="torque",
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    brake_type="Front disc brake",
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=27,
    equivalent_unit="lb-ft",
    source_page=636
)

print("\nTEST 5: Front brake with front brake evidence")
print(validate_torque(front_brake_specification, front_brake_context))
# Test 6: Front brake specification with rear brake evidence.
rear_brake_context = """
[SOURCE PAGE: 652]

SECTION 206-04: Rear Disc Brake

Description
Nm lb-ft lb-in
Brake caliper guide pin bolts
37
27
—
"""

wrong_brake_type_specification = VehicleSpecification(
    specification_type="torque",
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    brake_type="Front disc brake",  # Expected front brake
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=27,
    equivalent_unit="lb-ft",
    source_page=652
)

print("\nTEST 6: Front brake specification with rear brake evidence")
print(validate_torque(wrong_brake_type_specification, rear_brake_context))