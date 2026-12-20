
from src.extraction.schemas import VehicleSpecification
from src.validation.llm_judge import judge_extraction


query = "What is the torque for front brake caliper guide pin bolts?"

context = """
Brake caliper anchor plate bolts 250 184
Brake caliper flow bolt 35 26
Brake caliper guide pin bolts 37 27

The torque table columns represent Nm and lb-ft.
"""


# Test 1: Correct extraction
correct_specification = VehicleSpecification(
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    brake_type="Front disc brake",
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=27,
    equivalent_unit="lb-ft",
    source_page=636
)

print("TEST 1: Correct extraction")

correct_result = judge_extraction(
    query,
    context,
    correct_specification
)

print(correct_result.model_dump())


# Test 2: Incorrect extraction
incorrect_specification = VehicleSpecification(
    component="Brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    brake_type="Front disc brake",
    torque_value=50,
    torque_unit="Nm",
    source_page=636
)

print("\nTEST 2: Incorrect extraction")

incorrect_result = judge_extraction(
    query,
    context,
    incorrect_specification
)

print(incorrect_result.model_dump())
