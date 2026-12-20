
import json
import re


def load_page_documents(
    file_path="data/processed/cleaned_text.json"
):
    with open(file_path, "r", encoding="utf-8") as file:
        documents = json.load(file)

    return {
        document["metadata"]["page"]: document["text"]
        for document in documents
    }


def get_retrieved_page_evidence(context):

    # Split the supplied context into page-specific sections.
    page_pattern = r"\[SOURCE PAGE:\s*(\d+)\]"

    matches = list(re.finditer(page_pattern, context))

    evidence = {}

    for index, match in enumerate(matches):

        page_number = int(match.group(1))

        start = match.end()

        # Find where the next page section begins.
        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(context)

        page_text = context[start:end].strip()

        evidence[page_number] = page_text

    return evidence
