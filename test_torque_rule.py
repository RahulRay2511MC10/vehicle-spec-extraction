
from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents
from src.extraction.schemas import VehicleSpecification
from src.validation.torque_validator import validate_torque


query = "What is the torque for front brake caliper guide pin bolts?"

# Retrieve and rerank the manual evidence.
results = hybrid_search(query=query, top_k=30)
results = rerank_documents(query, results, top_k=5)

# Prepare source-tagged context.
context = ""

for result in results:
    context += (
        f"\n[SOURCE PAGE: {result['page']}]\n"
        f"{result['text']}\n"
    )

# Create the expected specification for this test.
specification = VehicleSpecification(
    specification_type="torque",
    component="front brake caliper guide pin bolts",
    vehicle="2014 Ford F-150",
    torque_value=37,
    torque_unit="Nm",
    equivalent_value=27,
    equivalent_unit="lb-ft",
    source_page=642
)

# Run the rule-based validator directly.
result = validate_torque(specification, context)

print("\n===== RULE VALIDATION RESULT =====")
print(result)

if result["is_valid"]:
    print("\nPASS: Valid torque evidence was accepted.")
else:
    print("\nFAIL: Valid torque evidence was rejected.")
