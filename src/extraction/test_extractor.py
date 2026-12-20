
from src.extraction.extractor import extract_specification

# Question we want the LLM to answer

query = "What is the torque for the engine oil pump mounting bolts?"

context = """
The following information is available:

Brake caliper anchor plate bolts 250 184
Brake caliper flow bolt 35 26
Brake caliper guide pin bolts 37 27

Torque values are represented in Nm and lb-ft.
"""

result = extract_specification(
    query=query,
    context=context,
    source_page=636
)




# Display the structured output
print("Extracted Specification:")
print(result.model_dump())

# Display it as formatted JSON
print("\nJSON Output:")
print(result.model_dump_json(indent=4))
