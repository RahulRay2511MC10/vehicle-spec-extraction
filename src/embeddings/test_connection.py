import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

# Load environment variables from .env
load_dotenv()

# Initialize the embedding model
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

# Generate an embedding for a test sentence
vector = embeddings.embed_query(
    "Torque specification for brake caliper bolts"
)

# Verify the generated vector
print("API connection successful!")
print("Embedding dimension:", len(vector))
print("First 5 values:", vector[:5])