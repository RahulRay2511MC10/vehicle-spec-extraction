
from src.evaluation.retrieval_metrics import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
    mean_reciprocal_rank
)

# Example retrieved chunk IDs
retrieved = [10, 20, 30, 40, 50]

# Ground-truth relevant chunk IDs
relevant = [20, 40]

print("Precision@5:", precision_at_k(retrieved, relevant, 5))
print("Recall@5:", recall_at_k(retrieved, relevant, 5))
print("Reciprocal Rank:", reciprocal_rank(retrieved, relevant))

# Evaluate two different queries
all_retrieved = [
    [10, 20, 30, 40, 50],
    [60, 70, 80, 90, 100]
]

all_relevant = [
    [20, 40],
    [80]
]

print(
    "MRR:",
    mean_reciprocal_rank(all_retrieved, all_relevant)
)
