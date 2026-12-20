
from src.retrieval.hybrid_search import hybrid_search
from src.extraction.extractor import extract_specification

# Ask for a specific part number from the 2014 Ford F-150 manual.
query = (
    "What is the part number of the HCU "
    "(Hydraulic Control Unit) for the 2014 Ford F-150?"
)

# Retrieve relevant manual sections.
results = hybrid_search(query, top_k=10)

# Combine retrieved text and preserve source-page information.
context = ""

for result in results:
    context += (
        f"\n[SOURCE PAGE: {result['page']}]\n"
        f"{result['text']}\n"
    )

# Extract the part number using the structured LLM.
prediction = extract_specification(query, context)

print("\n===== PART NUMBER EXTRACTION RESULT =====")
print(prediction.model_dump_json(indent=2))
