
import json

# Load all extracted and cleaned PDF pages
with open(
    "data/processed/cleaned_text.json",
    "r",
    encoding="utf-8"
) as file:
    pages = json.load(file)

# These headings mark the beginning of the two axle sections
headings = [
    "SECTION 205-02A: Rear Drive Axle/Differential",
    "SECTION 205-02B: Rear Drive Axle/Differential"
]

# Find every page containing either section heading
for heading in headings:
    print("\n" + "=" * 70)
    print("HEADING:", heading)
    print("=" * 70)

    for page in pages:
        if heading.lower() in page["text"].lower():
            print("PDF PAGE:", page["metadata"]["page"])
            print(page["text"][:250])
