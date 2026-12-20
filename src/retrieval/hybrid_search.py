
import faiss
import pickle
import numpy as np
import re

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

load_dotenv()

# Initialize the embedding model
embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

# Load FAISS index and metadata
faiss_index = faiss.read_index("vector_store/index.faiss")

with open("vector_store/metadata.pkl", "rb") as file:
    faiss_metadata = pickle.load(file)

# Load BM25 index and metadata
with open("vector_store/bm25_index.pkl", "rb") as file:
    bm25 = pickle.load(file)

with open("vector_store/bm25_metadata.pkl", "rb") as file:
    bm25_metadata = pickle.load(file)


# Tokenize query for BM25
def tokenize(text):
    return re.findall(r"[a-zA-Z0-9]+", text.lower())



def hybrid_search(
    query,
    top_k=5,
    candidate_k=10,
    rrf_k=60,
    axle_configuration=None
):
    # Generate and normalize the query embedding
    query_vector = embedding_model.embed_query(query)
    query_vector = np.array([query_vector], dtype=np.float32)
    faiss.normalize_L2(query_vector)

    # Search all chunks when a configuration filter is requested.
    # Otherwise, retain the original candidate limit.
    search_k = (
        faiss_index.ntotal
        if axle_configuration is not None
        else candidate_k
    )

    # Semantic retrieval
    _, semantic_indices = faiss_index.search(
        query_vector,
        search_k
    )

    # Keyword retrieval
    query_tokens = tokenize(query)
    keyword_scores = bm25.get_scores(query_tokens)

    # Build the list of allowed chunk IDs
    if axle_configuration is not None:
        allowed_indices = {
            idx
            for idx, item in enumerate(faiss_metadata)
            if item["metadata"].get("axle_configuration")
            == axle_configuration
        }
    else:
        allowed_indices = set(range(len(faiss_metadata)))

    # Keep semantic results belonging to the requested configuration
    semantic_ranked = [
        int(idx)
        for idx in semantic_indices[0]
        if idx != -1 and int(idx) in allowed_indices
    ]

    # Rank keyword results and apply the same filter
    keyword_ranked = [
        int(idx)
        for idx in np.argsort(keyword_scores)[::-1]
        if int(idx) in allowed_indices and keyword_scores[idx] > 0
    ]

    # Limit keyword candidates only after filtering
    if axle_configuration is None:
        keyword_ranked = keyword_ranked[:candidate_k]

    # Reciprocal Rank Fusion
    rrf_scores = {}

    for rank, idx in enumerate(semantic_ranked, start=1):
        rrf_scores[idx] = (
            rrf_scores.get(idx, 0) + 1 / (rrf_k + rank)
        )

    for rank, idx in enumerate(keyword_ranked, start=1):
        rrf_scores[idx] = (
            rrf_scores.get(idx, 0) + 1 / (rrf_k + rank)
        )

    # Sort by combined score
    ranked_indices = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    results = []

    for idx in ranked_indices[:top_k]:
        item = faiss_metadata[idx]
        metadata = item["metadata"]

        results.append({
            "text": item["text"],
            "source": metadata["source"],
            "page": metadata["page"],
            "section": metadata.get("section"),
            "axle_configuration": metadata.get("axle_configuration"),
            "rrf_score": rrf_scores[idx],
            "chunk_id": int(idx)
        })

    return results
