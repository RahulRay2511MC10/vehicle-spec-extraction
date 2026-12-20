
from sentence_transformers import CrossEncoder

# Load the cross-encoder model.
# The model scores how relevant a text passage is to a query.
reranker_model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def rerank_documents(query, documents, top_k=5):
    """
    Rerank retrieved documents using a cross-encoder.

    Args:
        query: User's search query.
        documents: Candidate chunks from hybrid retrieval.
        top_k: Number of final results to return.

    Returns:
        Documents sorted by cross-encoder relevance score.
    """

    if not documents:
        return []

    # Create query-document pairs for the model
    pairs = [
        (query, document["text"])
        for document in documents
    ]

    # Calculate relevance scores
    scores = reranker_model.predict(pairs)

    # Attach each score to its corresponding document
    reranked_documents = []

    for document, score in zip(documents, scores):
        updated_document = document.copy()
        updated_document["reranker_score"] = float(score)

        reranked_documents.append(updated_document)

    # Sort by cross-encoder score, highest first
    reranked_documents.sort(
        key=lambda item: item["reranker_score"],
        reverse=True
    )

    return reranked_documents[:top_k]
