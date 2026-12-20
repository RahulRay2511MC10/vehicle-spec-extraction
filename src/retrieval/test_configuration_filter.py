
from src.retrieval.hybrid_search import hybrid_search


query = "differential bearing cap bolts"

tests = [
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

for test in tests:
    results = hybrid_search(
        query,
        top_k=1337,
        axle_configuration=test["configuration"]
    )

    expected_id = test["expected_chunk"]

    # Find the expected chunk in the complete ranked results
    matching = [
        (rank, result)
        for rank, result in enumerate(results, start=1)
        if result["chunk_id"] == expected_id
    ]

    print(f"\n===== {test['name']} =====")

    if matching:
        rank, result = matching[0]

        print("Expected chunk:", expected_id)
        print("Actual rank:", rank)
        print("RRF score:", result["rrf_score"])
        print("Page:", result["page"])
        print("Text:", result["text"][:500])
    else:
        print("Expected chunk was not retrieved.")

    print("\nTop 5 results:")
    for result in results[:5]:
        print(
            result["chunk_id"],
            result["page"],
            round(result["rrf_score"], 5)
        )
