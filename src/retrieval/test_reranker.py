
from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents


query = "differential bearing caps tightening torque specification"

configurations = [
    {
        "name": "Ford 8.8-Inch",
        "configuration": "Ford 8.8-Inch Ring Gear",
        "expected_chunk": 486
    },
    {
        "name": "Ford 9.75-Inch",
        "configuration": "Ford 9.75-Inch Ring Gear",
        "expected_chunk": 591
    }
]

for config in configurations:

    # Retrieve a larger candidate set using hybrid search
    candidates = hybrid_search(
        query,
        top_k=30,
        axle_configuration=config["configuration"]
    )

    # Rerank the retrieved candidates
    results = rerank_documents(
        query,
        candidates,
        top_k=10
    )

    # Find the expected chunk's new rank
    expected_rank = next(
        (
            rank
            for rank, result in enumerate(results, start=1)
            if result["chunk_id"] == config["expected_chunk"]
        ),
        None
    )

    print(f"\n===== {config['name']} =====")
    print("Expected chunk:", config["expected_chunk"])
    print("Reranked position:", expected_rank)

    for rank, result in enumerate(results, start=1):
        print("\nRank:", rank)
        print("Chunk:", result["chunk_id"])
        print("Page:", result["page"])
        print("Reranker score:", round(result["reranker_score"], 4))

        # Print the text so we can inspect what the model preferred
        print("Text:", result["text"][:1000])
