
import json

from src.retrieval.search import search_documents
from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents

from src.evaluation.retrieval_metrics import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank
)


# Load ground-truth dataset
with open(
    "data/evaluation/ground_truth.json",
    "r",
    encoding="utf-8"
) as file:
    ground_truth = json.load(file)


def get_query(example):
    """Support both query and question fields."""
    return example.get("query") or example.get("question")


def get_axle_configuration(query):
    """
    Identify axle configuration from the question.
    Return None for queries without an axle configuration.
    """
    query_lower = query.lower()

    if "8.8-inch" in query_lower:
        return "Ford 8.8-Inch Ring Gear"

    if "9.75-inch" in query_lower:
        return "Ford 9.75-Inch Ring Gear"

    return None


# 1. Semantic search
def semantic_retriever(example, k):
    query = get_query(example)
    return search_documents(query, top_k=k)


# 2. Normal hybrid search
def hybrid_retriever(example, k):
    query = get_query(example)
    return hybrid_search(query, top_k=k)


# 3. Configuration-aware hybrid search
def configuration_aware_retriever(example, k):
    query = get_query(example)
    axle_configuration = get_axle_configuration(query)

    return hybrid_search(
        query,
        top_k=k,
        axle_configuration=axle_configuration
    )


# 4. Hybrid search + cross-encoder reranking
def reranked_retriever(example, k):
    query = get_query(example)
    axle_configuration = get_axle_configuration(query)

    # Retrieve a larger candidate set before reranking
    candidates = hybrid_search(
        query,
        top_k=30,
        axle_configuration=axle_configuration
    )

    # Cross-encoder scores each query-document pair
    reranked_results = rerank_documents(
        query,
        candidates,
        top_k=k
    )

    return reranked_results


def evaluate_retriever(retriever, retriever_name, k=5):

    all_precision = []
    all_recall = []
    all_rr = []

    for example in ground_truth:

        # Skip questions whose answers are unavailable
        if not example["answer_available"]:
            continue

        query = get_query(example)
        relevant_ids = example["relevant_chunk_ids"]

        # Retrieve documents
        results = retriever(example, k)

        retrieved_ids = [
            result["chunk_id"] for result in results
        ]

        # Calculate evaluation metrics
        precision = precision_at_k(
            retrieved_ids, relevant_ids, k
        )

        recall = recall_at_k(
            retrieved_ids, relevant_ids, k
        )

        rr = reciprocal_rank(
            retrieved_ids, relevant_ids
        )

        # Print unsuccessful retrievals
        if rr == 0:
            print("\nFAILED QUERY:", query)
            print("Expected chunks:", relevant_ids)
            print("Retrieved chunks:", retrieved_ids)

        all_precision.append(precision)
        all_recall.append(recall)
        all_rr.append(rr)

    total = len(all_precision)

    if total == 0:
        print("No answerable queries found.")
        return

    # Calculate average metrics
    print(f"\n===== {retriever_name} =====")
    print("Total queries:", total)

    print(
        f"Average Precision@{k}: "
        f"{sum(all_precision) / total:.4f}"
    )

    print(
        f"Average Recall@{k}: "
        f"{sum(all_recall) / total:.4f}"
    )

    print(
        f"MRR: {sum(all_rr) / total:.4f}"
    )


if __name__ == "__main__":

    evaluate_retriever(
        semantic_retriever,
        "Semantic Search"
    )

    evaluate_retriever(
        hybrid_retriever,
        "Hybrid Search"
    )

    evaluate_retriever(
        configuration_aware_retriever,
        "Configuration-Aware Hybrid Search"
    )

    evaluate_retriever(
        reranked_retriever,
        "Hybrid Search + Cross-Encoder Reranking"
    )
