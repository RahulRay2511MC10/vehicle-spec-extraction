
from src.retrieval.search import search_documents

# Test query
query = "What is the torque specification for front brake caliper guide pin bolts?"

# Retrieve the top 5 matching chunks
results = search_documents(query, top_k=5)

# Display retrieved results
for i, result in enumerate(results, start=1):

    print(f"\n===== RESULT {i} =====")
    print("Similarity:", round(result["similarity_score"], 4))
    print("Source:", result["source"])
    print("Page:", result["page"])
    print("Content:")
    print(result["text"])
    print("-" * 70)
