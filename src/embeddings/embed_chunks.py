
import json
import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

# Load environment variables from .env
load_dotenv()

# Initialize the embedding model
embeddings_model = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

# Load the previously generated chunks
with open("data/processed/chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)

print(f"Total chunks loaded: {len(chunks)}")

# Extract text from each chunk
texts = [chunk["text"] for chunk in chunks]

# Generate embeddings in batches
BATCH_SIZE = 100
all_vectors = []

for start in range(0, len(texts), BATCH_SIZE):

    # Select the current batch
    batch = texts[start:start + BATCH_SIZE]

    # Generate embeddings for this batch
    batch_vectors = embeddings_model.embed_documents(batch)

    all_vectors.extend(batch_vectors)

    print(f"Processed {len(all_vectors)}/{len(texts)} chunks")

# Combine vectors with their original metadata
embedded_chunks = []

for chunk, vector in zip(chunks, all_vectors):
    embedded_chunks.append({
        "text": chunk["text"],
        "metadata": chunk["metadata"],
        "embedding": vector
    })

# Save embeddings and metadata
output_path = "data/processed/embedded_chunks.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(embedded_chunks, file, ensure_ascii=False)

print("\nEmbedding generation completed!")
print("Total embeddings:", len(embedded_chunks))
print("Embedding dimension:", len(all_vectors[0]))
print("Saved to:", output_path)

