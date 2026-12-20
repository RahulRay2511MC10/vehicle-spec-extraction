
import json

with open("data/evaluation/ground_truth.json", "r", encoding="utf-8") as file:
    ground_truth = json.load(file)

required_fields = [
    "id",
    "query",
    "answer_available",
    "relevant_chunk_ids"
]

for example in ground_truth:
    missing_fields = [
        field for field in required_fields
        if field not in example
    ]

    if missing_fields:
        print("Record ID:", example.get("id", "Unknown"))
        print("Missing fields:", missing_fields)
        print("Record:", example)
        print("-" * 60)
