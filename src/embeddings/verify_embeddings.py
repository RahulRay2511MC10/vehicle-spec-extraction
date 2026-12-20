
import json
import numpy as np

# Load the generated embeddings
with open("data/processed/embedded_chunks.json", "r", encoding="utf-8") as file:
    data = json.load(file)

# Extract embedding vectors
vectors = np.array([item["embedding"] for item in data])

# Verify the dataset
print("Number of embeddings:", len(vectors))
print("Vector matrix shape:", vectors.shape)
print("Data type:", vectors.dtype)

# Check for invalid numerical values
print("Contains NaN:", np.isnan(vectors).any())
print("Contains infinity:", np.isinf(vectors).any())

# Verify metadata
print("First chunk metadata:", data[0]["metadata"])
