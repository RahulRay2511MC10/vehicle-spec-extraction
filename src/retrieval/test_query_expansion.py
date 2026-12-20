
from src.retrieval.hybrid_search import hybrid_search


queries = [
    "differential bearing cap bolts",
    "differential bearing cap bolt installation torque",
    "install four differential bearing cap bolts tighten to specified torque",
    "differential bearing caps tightening torque specification"
]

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
    print(f"\n========== {config['name']} ==========")

    for query in queries:
        results = hybrid_search(
            query,
            top_k=1337,
            axle_configuration=config["configuration"]
        )

        # Locate the expected chunk's rank
        rank = next(
            (
                i for i, result in enumerate(results, start=1)
                if result["chunk_id"] == config["expected_chunk"]
            ),
            None
        )

        print(f"\nQuery: {query}")
        print(f"Expected chunk rank: {rank}")
