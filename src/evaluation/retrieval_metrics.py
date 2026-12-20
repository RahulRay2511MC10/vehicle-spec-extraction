
def precision_at_k(retrieved_ids, relevant_ids, k):
    # Consider only the top K retrieved chunks
    top_k = retrieved_ids[:k]

    if not top_k:
        return 0.0

    # Count how many retrieved chunks are relevant
    relevant_count = sum(
        1 for chunk_id in top_k
        if chunk_id in relevant_ids
    )

    return relevant_count / len(top_k)


def recall_at_k(retrieved_ids, relevant_ids, k):
    # Avoid division by zero
    if not relevant_ids:
        return 0.0

    # Consider only the top K retrieved chunks
    top_k = retrieved_ids[:k]

    # Count relevant chunks retrieved
    relevant_count = sum(
        1 for chunk_id in top_k
        if chunk_id in relevant_ids
    )

    return relevant_count / len(relevant_ids)


def reciprocal_rank(retrieved_ids, relevant_ids):
    # Find the rank of the first relevant retrieved chunk
    for rank, chunk_id in enumerate(retrieved_ids, start=1):
        if chunk_id in relevant_ids:
            return 1 / rank

    # No relevant chunk was retrieved
    return 0.0


def mean_reciprocal_rank(all_retrieved, all_relevant):
    # Calculate reciprocal rank for every query
    scores = [
        reciprocal_rank(retrieved, relevant)
        for retrieved, relevant in zip(all_retrieved, all_relevant)
    ]

    if not scores:
        return 0.0

    return sum(scores) / len(scores)
