
import json
import pickle
import re
from rank_bm25 import BM25Okapi

# Load the original chunks
with open("data/processed/chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)

# Simple tokenizer:
# Convert text to lowercase and extract words/numbers.
def tokenize(text):
    return re.findall(r"[a-zA-Z0-9]+", text.lower())

# Tokenize every chunk for BM25
tokenized_corpus = [
    tokenize(chunk["text"])
    for chunk in chunks
]

# Build BM25 index
bm25 = BM25Okapi(tokenized_corpus)

# Preserve original chunk information
metadata = [
    {
        "text": chunk["text"],
        "metadata": chunk["metadata"]
    }
    for chunk in chunks
]

# Save BM25 index and metadata
with open("vector_store/bm25_index.pkl", "wb") as file:
    pickle.dump(bm25, file)

with open("vector_store/bm25_metadata.pkl", "wb") as file:
    pickle.dump(metadata, file)

print("BM25 index created successfully!")
print("Total indexed chunks:", len(tokenized_corpus))
print("Saved BM25 index and metadata.")
