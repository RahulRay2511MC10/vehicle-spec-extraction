
import json
import pickle
import faiss
import numpy as np
from pathlib import Path

# Load generated embeddings
with open("data/processed/embedded_chunks.json", "r", encoding="utf-8") as file:
    data = json.load(file)

# Convert embeddings into a NumPy float32 matrix
vectors = np.array(
    [item["embedding"] for item in data],
    dtype=np.float32
)

# Normalize vectors to unit length
faiss.normalize_L2(vectors)

# Get embedding dimension
dimension = vectors.shape[1]

# Create a FAISS index using inner product
index = faiss.IndexFlatIP(dimension)

# Add all vectors to the index
index.add(vectors)

# Create vector store directory if it doesn't exist
Path("vector_store").mkdir(parents=True, exist_ok=True)

# Save FAISS index
faiss.write_index(index, "vector_store/index.faiss")

# Save corresponding text and metadata
metadata = [
    {
        "text": item["text"],
        "metadata": item["metadata"]
    }
    for item in data
]

with open("vector_store/metadata.pkl", "wb") as file:
    pickle.dump(metadata, file)

# Display index information
print("FAISS index created successfully!")
print("Total vectors:", index.ntotal)
print("Vector dimension:", index.d)
print("Index type:", type(index).__name__)
print("Saved FAISS index and metadata.")
