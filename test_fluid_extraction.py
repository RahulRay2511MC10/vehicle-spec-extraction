
from src.retrieval.hybrid_search import hybrid_search
from src.extraction.extractor import extract_specification


# Ask a fluid capacity question.
query = (
    "What is the fill capacity of High Performance "
    "DOT 3 Motor Vehicle Brake Fluid in Section "
    "206-03 Front Disc Brake?"
)

# Retrieve relevant manual passages.
results = hybrid_search(query, top_k=15)
print("\n===== RETRIEVED CHUNKS =====")

for i, result in enumerate(results, 1):
    print(f"\n--- Result {i} ---")
    print("Page:", result["page"])
    print("Score:", result.get("score"))
    print(result["text"])

# Add source page labels to the retrieved context.
context = ""

for result in results:
    context += (
        f"\n[SOURCE PAGE: {result['page']}]\n"
        f"{result['text']}\n"
    )

# Extract the structured specification.
prediction = extract_specification(query, context)

print("\n===== FLUID EXTRACTION RESULT =====")
print(prediction.model_dump_json(indent=2))
