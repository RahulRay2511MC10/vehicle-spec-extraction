
import json

with open(
    "data/processed/chunks.json",
    "r",
    encoding="utf-8"
) as file:
    chunks = json.load(file)


# Check the two differential bearing-cap torque chunks
target_chunk_ids = [486, 591]

for chunk_id in target_chunk_ids:

    chunk = chunks[chunk_id]

    print("\n" + "=" * 60)
    print("CHUNK ID:", chunk_id)
    print("PDF PAGE:", chunk["metadata"]["page"])
    print("SECTION:", chunk["metadata"].get("section"))
    print(
        "AXLE CONFIGURATION:",
        chunk["metadata"].get("axle_configuration")
    )
    print("TEXT:", chunk["text"][:500])
