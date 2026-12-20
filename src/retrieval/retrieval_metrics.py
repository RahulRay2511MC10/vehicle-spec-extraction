
def precision_at_k(retrieved_ids, relevant_ids, k):
    """
    Measures the fraction of the top K retrieved chunks
    that are relevant.
    """
    top_k = retrieved_ids[:k]

    if not top_k:
        return 0.0

    relevant_retrieved = sum(
        1 for chunk_id in top_k
        if chunk_id in relevant_ids
    )

    return relevant_retrieved / len(top_k)


def recall_at_k(retrieved_ids, relevant_ids, k):
    """
    Measures the fraction of all relevant chunks
    found within the top K results.
    """
    if not relevant_ids:
        return 0.0

    top_k = retrieved_ids[:k]

    relevant_retrieved = sum(
        1 for chunk_id in top_k
        if chunk_id in relevant_ids
    )

    return relevant_retrieved / len(relevant_ids)


def reciprocal_rank(retrieved_ids, relevant_ids):
    """
    Returns the reciprocal rank of the first relevant chunk.
    """
    for rank, chunk_id in enumerate(retrieved_ids, start=1):
        if chunk_id in relevant_ids:
            return 1 / rank

    return 0.0


def mean_reciprocal_rank(all_retrieved_ids, all_relevant_ids):
    """
    Calculates average reciprocal rank across queries.
    """
    reciprocal_ranks = []

    for retrieved_ids, relevant_ids in zip(
        all_retrieved_ids, all_relevant_ids
    ):
        reciprocal_ranks.append(
            reciprocal_rank(retrieved_ids, relevant_ids)
        )

    if not reciprocal_ranks:
        return 0.0

    return sum(reciprocal_ranks) / len(reciprocal_ranks)
