
import faiss
import pickle
import numpy as np
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

# Load API key from .env
load_dotenv()

# Initialize the same embedding model used during indexing
embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

# Load the saved FAISS index
index = faiss.read_index("vector_store/index.faiss")

# Load corresponding chunk text and metadata
with open("vector_store/metadata.pkl", "rb") as file:
    metadata = pickle.load(file)


def search_documents(query, top_k=5):

    # Convert user query into an embedding
    query_vector = embedding_model.embed_query(query)

    # Convert query vector to float32 NumPy array
    query_vector = np.array(
        [query_vector],
        dtype=np.float32
    )

    # Normalize query vector for cosine similarity
    faiss.normalize_L2(query_vector)

    # Search for the top-K most similar chunks
    scores, indices = index.search(query_vector, top_k)

    results = []

    # Collect retrieved chunks and their scores
    for score, idx in zip(scores[0], indices[0]):

        # Skip invalid indices
        if idx == -1:
            continue

        results.append({
    "chunk_id": int(idx),  # Original chunk position in chunks.json
    "text": metadata[idx]["text"],
    "source": metadata[idx]["metadata"]["source"],
    "page": metadata[idx]["metadata"]["page"],
    "similarity_score": float(score)
})

    return results

