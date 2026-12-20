
import json

from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents
from src.extraction.extractor import extract_specification


# Load ground truth
with open(
    "data/evaluation/ground_truth.json",
    "r",
    encoding="utf-8"
) as file:
    ground_truth = json.load(file)


# Select the first answerable question
example = next(
    item for item in ground_truth
    if item["answer_available"]
)

query = example.get("query") or example.get("question")

print("\nQUESTION:", query)


# Step 1: Retrieve 30 candidate chunks
candidates = hybrid_search(
    query,
    top_k=30,
    axle_configuration=None
)


# Step 2: Rerank candidates and select top 5
retrieved_chunks = rerank_documents(
    query,
    candidates,
    top_k=5
)


# Step 3: Combine retrieved text into context

# Include the page number alongside every retrieved chunk.
# This allows the LLM to identify which page supports the answer.
context = "\n\n".join(
    f"[SOURCE PAGE: {chunk['page']}]\n{chunk['text']}"
    for chunk in retrieved_chunks
)

# Extract the specification using page-labelled evidence.
result = extract_specification(
    query=query,
    context=context
)



# Step 6: Display extracted result
print("\n===== EXTRACTED SPECIFICATION =====")

print(
    json.dumps(
        result.model_dump(),
        indent=4
    )
)


# Step 7: Display expected answer
print("\n===== EXPECTED ANSWER =====")

print(json.dumps(example, indent=4))
