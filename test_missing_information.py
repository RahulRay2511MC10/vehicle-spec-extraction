
from src.pipeline import query_vehicle_manual

# Ask for a specification that is not verified in our manual.
query = (
    "What is the torque specification for the "
    "engine oil pump mounting bolts of the "
    "2014 Ford F-150?"
)

try:
    result = query_vehicle_manual(query)

    print("\n===== MISSING INFORMATION TEST =====")
    print(result.model_dump_json(indent=2))

    # Check whether the model avoided inventing a torque value.
    if result.torque_value is None:
        print("\nPASS: No unsupported torque value was returned.")
    else:
        print("\nWARNING: A torque value was returned.")
        print("We need to verify it against direct manual evidence.")

except ValueError as error:
    print("\nNo relevant information retrieved:", error)
