
import json
from collections import Counter

# Load the complete ground-truth dataset.
with open(
    "data/evaluation/ground_truth.json",
    "r",
    encoding="utf-8"
) as file:
    ground_truth = json.load(file)

# Count records by specification type.
type_counts = Counter()

for example in ground_truth:
    if example.get("torque_value") is not None:
        spec_type = "torque"

    elif example.get("capacity_value") is not None:
        spec_type = "fluid_capacity"

    elif example.get("part_number") is not None:
        spec_type = "part_number"

    else:
        spec_type = "unknown"

    type_counts[spec_type] += 1

# Display dataset statistics.
print("TOTAL RECORDS:", len(ground_truth))
print("\nSPECIFICATION COUNTS:")

for spec_type, count in type_counts.items():
    print(f"{spec_type}: {count}")

# Display answer availability.
available = sum(
    1 for item in ground_truth
    if item.get("answer_available", False)
)

print("\nANSWERABLE RECORDS:", available)
print("UNAVAILABLE RECORDS:", len(ground_truth) - available)

# Inspect one example from each specification type.
for target_type in [
    "torque",
    "fluid_capacity",
    "part_number"
]:
    print(f"\n===== {target_type.upper()} EXAMPLE =====")

    for example in ground_truth:
        if (
            target_type == "torque"
            and example.get("torque_value") is not None
        ) or (
            target_type == "fluid_capacity"
            and example.get("capacity_value") is not None
        ) or (
            target_type == "part_number"
            and example.get("part_number") is not None
        ):
            print(json.dumps(example, indent=2))
            break
