
import json
import pickle

# Load the newly generated chunks
with open(
    "data/processed/chunks.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)

# Load the existing FAISS metadata
with open("vector_store/metadata.pkl", "rb") as file:
    old_metadata = pickle.load(file)

# Safety check: ensure the number and order of chunks are unchanged
assert len(chunks) == len(old_metadata), (
    "Chunk count mismatch. Do not update metadata."
)

# Check that each chunk still corresponds to the same text
for index, chunk in enumerate(chunks):
    assert chunk["text"] == old_metadata[index]["text"], (
        f"Chunk text mismatch at index {index}"
    )

# Replace metadata while preserving the original chunk order
updated_metadata = [
    {
        "text": chunk["text"],
        "metadata": chunk["metadata"]
    }
    for chunk in chunks
]

# Save the updated metadata
with open("vector_store/metadata.pkl", "wb") as file:
    pickle.dump(updated_metadata, file)

print("Vector metadata updated successfully!")
print("Total chunks:", len(updated_metadata))
print(
    "Chunk 486 axle:",
    updated_metadata[486]["metadata"]["axle_configuration"]
)
print(
    "Chunk 591 axle:",
    updated_metadata[591]["metadata"]["axle_configuration"]
)
