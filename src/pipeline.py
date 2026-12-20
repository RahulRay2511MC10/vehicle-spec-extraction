
from src.retrieval.hybrid_search import hybrid_search
from src.extraction.extractor import extract_specification
from src.validation.validation_pipeline import validate_specification


def query_vehicle_manual(
    query,
    top_k=10,
    axle_configuration=None
):
    """
    Complete vehicle specification extraction pipeline.

    Steps:
    1. Retrieve relevant manual chunks.
    2. Prepare context with source-page information.
    3. Extract structured specifications using the LLM.
    4. Validate using rule-based checks.
    5. Validate using an LLM judge.
    6. Combine validation results and return the specification.
    """

    # STEP 1: Retrieve relevant chunks.
    results = hybrid_search(
        query=query,
        top_k=top_k,
        axle_configuration=axle_configuration
    )

    # DEBUG: Inspect retrieved chunks.
    print("\n===== RETRIEVAL DEBUG =====")
    print("Query:", query)
    print("Number of retrieved chunks:", len(results))

    for index, result in enumerate(results, start=1):
        print(f"\n--- Retrieved Chunk {index} ---")
        print("Page:", result["page"])
        print("Text:")
        print(result["text"][:1000])

    if not results:
        raise ValueError(
            "No relevant information found in the manual."
        )

    # STEP 2: Prepare context with source-page information.
    context = ""

    for result in results:
        context += (
            f"\n[SOURCE PAGE: {result['page']}]\n"
            f"{result['text']}\n"
        )

    # STEP 3: Extract structured specification.
    prediction = extract_specification(
        query=query,
        context=context
    )

    print("\n===== EXTRACTION RESULT =====")
    print(prediction.model_dump())

    # STEP 4: Run rule-based validation and LLM judge.
    validation = validate_specification(
        query=query,
        context=context,
        specification=prediction
    )

    print("\n===== FINAL VALIDATION =====")
    print("Status:", validation["final_status"])

    print("\n===== RULE-BASED VALIDATION =====")
    print(validation["rule_based_validation"])

    print("\n===== LLM JUDGE VALIDATION =====")
    print(validation["llm_judge_validation"])

    # STEP 5: Clear extracted values only if both validators reject them.
    if validation["final_status"] == "rejected":

        if prediction.specification_type == "torque":
            prediction = prediction.model_copy(update={
                "torque_value": None,
                "torque_unit": None,
                "equivalent_value": None,
                "equivalent_unit": None,
                "source_page": None
            })

        elif prediction.specification_type == "fluid_capacity":
            prediction = prediction.model_copy(update={
                "fluid_name": None,
                "capacity_value": None,
                "capacity_unit": None,
                "capacity_equivalent_value": None,
                "capacity_equivalent_unit": None,
                "source_page": None
            })

        elif prediction.specification_type == "part_number":
            prediction = prediction.model_copy(update={
                "part_number": None,
                "source_page": None
            })

    # STEP 6: Return the structured specification.
    return {
    "specification": prediction.model_dump(),
    "validation": validation,

    # Preserve the retrieved manual text for displaying evidence in the UI.
    "source_evidence": [
        {
            "page": result["page"],
            "text": result["text"]
        }
        for result in results
    ]
}
