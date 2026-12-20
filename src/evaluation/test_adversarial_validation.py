
from src.validation.torque_validator import validate_torque
from src.extraction.schemas import VehicleSpecification


# Controlled manual evidence for testing.
# Controlled manual evidence represented as a torque table.
context = """
[SOURCE PAGE: 636]

Description
Nm lb-ft lb-in

Brake caliper guide pin bolts
37
27
—

Brake caliper anchor plate bolts
250
184
—
"""


def run_test(name, component, torque, unit):
    specification = VehicleSpecification(
    specification_type="torque",  # Identifies this as a torque specification
    component=component,
    vehicle="2014 Ford F-150",
    torque_value=torque,
    torque_unit=unit
)
    

    result = validate_torque(specification, context)

    print(f"\nTEST: {name}")
    print("RESULT:", result)


# Test 1: Correct component and correct torque.
run_test(
    "Correct extraction",
    "Brake caliper guide pin bolts",
    37,
    "Nm"
)

# Test 2: Correct component but incorrect torque.
run_test(
    "Incorrect torque",
    "Brake caliper guide pin bolts",
    50,
    "Nm"
)

# Test 3: Wrong component but a valid torque from another component.
run_test(
    "Wrong component",
    "Brake caliper piston bolts",
    250,
    "Nm"
)

# Test 4: Correct component and value, but incorrect unit.
run_test(
    "Incorrect unit",
    "Brake caliper guide pin bolts",
    37,
    "lb-ft"
)

# Test 5: Component exists but torque evidence is missing.
run_test(
    "Missing torque evidence",
    "Brake caliper guide pin bolts",
    100,
    "Nm"
)
def run_procedure_test(name, component, torque, unit, procedure_context):

    specification = VehicleSpecification(
        specification_type="torque",
        component=component,
        vehicle="2014 Ford F-150",
        torque_value=torque,
        torque_unit=unit
    )

    result = validate_torque(specification, procedure_context)

    print(f"\nPROCEDURE TEST: {name}")
    print("RESULT:", result)
# --------------------------------------------------
# Procedure-based torque tests
# --------------------------------------------------

# Test 6: Front cam bolt torque, page 14.
front_cam_context = """
[SOURCE PAGE: 14]

9.
With the weight of the vehicle resting on the wheel and
tire assemblies, hold the front cam bolt and
tighten the nut to 350 Nm (258 lb-ft).
"""

run_procedure_test(
    "Front cam bolt torque",
    "front cam bolt",
    350,
    "Nm",
    front_cam_context
)


# Test 7: Stabilizer bar link lower nut torque, page 15.
stabilizer_context = """
[SOURCE PAGE: 15]

Install the 2 new stabilizer bar link lower nuts.
Tighten the nuts to 80 Nm (59 lb-ft).
"""

run_procedure_test(
    "Stabilizer bar link lower nut torque",
    "stabilizer bar link lower nuts",
    80,
    "Nm",
    stabilizer_context
)


# Test 8: Differential bearing cap bolt torque, page 447.
differential_context = """
[SOURCE PAGE: 447]

Install the RH side differential bearing cap and tighten
the 2 LH side and 2 RH side differential bearing cap bolts.
Tighten to 105 Nm (77 lb-ft).
"""

run_procedure_test(
    "Differential bearing cap bolt torque",
    "differential bearing cap bolts",
    105,
    "Nm",
    differential_context
)    
# --------------------------------------------------
# Negative procedure-based tests
# --------------------------------------------------

# Test 9: Rear cam bolt requested, but only front cam evidence exists.
run_procedure_test(
    "Rear cam bolt with only front cam evidence",
    "rear cam bolt",
    350,
    "Nm",
    front_cam_context
)


# Test 10: Stabilizer bar link requested, but unrelated evidence exists.
unrelated_context = """
[SOURCE PAGE: 447]

Install the RH side differential bearing cap.
Tighten the differential bearing cap bolts to 105 Nm (77 lb-ft).
"""

run_procedure_test(
    "Stabilizer bar link with differential evidence",
    "stabilizer bar link lower nuts",
    80,
    "Nm",
    unrelated_context
)