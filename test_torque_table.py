
from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents
from src.extraction.schemas import VehicleSpecification
from src.validation.torque_validator import validate_torque

# Retrieve evidence for a torque specification in the table.
query = "What is the torque for brake caliper anchor plate bolts?"

results = hybrid_search(query=query, top_k=30)
results = rerank_documents(query, results, top_k=5)

# Attach source-page information to every retrieved chunk.
context = ""

for result in results:
    context += (
        f"\n[SOURCE PAGE: {result['page']}]\n"
        f"{result['text']}\n"
    )

# Expected specification from the manual's torque table.
specification = VehicleSpecification(
    specification_type="torque",
    component="brake caliper anchor plate bolts",
    vehicle="2014 Ford F-150",
    torque_value=250,
    torque_unit="Nm",
    equivalent_value=184,
    equivalent_unit="lb-ft",
    source_page=636
)

# Validate the specification against retrieved evidence.
result = validate_torque(specification, context)

print("\n===== TABLE RULE VALIDATION =====")
print(result)

if result["is_valid"]:
    print("\nPASS: Valid table-based torque evidence was accepted.")
else:
    print("\nFAIL: Valid table-based torque evidence was rejected.")
