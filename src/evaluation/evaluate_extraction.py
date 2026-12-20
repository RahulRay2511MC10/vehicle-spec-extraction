
import json
from collections import defaultdict

from src.retrieval.hybrid_search import hybrid_search
from src.retrieval.reranker import rerank_documents
from src.extraction.extractor import extract_specification
from src.validation.validation_pipeline import validate_specification


# --------------------------------------------------
# 1. Load ground truth
# --------------------------------------------------

with open(
    "data/evaluation/ground_truth.json",
    "r",
    encoding="utf-8"
) as file:
    ground_truth = json.load(file)


# --------------------------------------------------
# 2. Helper functions
# --------------------------------------------------

def normalize_text(value):
    """Normalize text before comparison."""
    if value is None:
        return ""

    return " ".join(
        str(value).lower().strip().split()
    )


def value_matches(actual, expected):
    """Compare numerical values safely."""
    if actual is None or expected is None:
        return actual == expected

    try:
        return abs(float(actual) - float(expected)) < 1e-6
    except (TypeError, ValueError):
        return False


def component_matches(actual, expected):
    """
    Allow harmless descriptive differences.

    Example:
    'Rear axle lubricant' matches 'Rear axle'.
    """
    actual_words = set(normalize_text(actual).split())
    expected_words = set(normalize_text(expected).split())

    return bool(expected_words) and expected_words.issubset(
        actual_words
    )


def text_matches(actual, expected):
    """Compare normalized text values."""
    return normalize_text(actual) == normalize_text(expected)


def source_page_matches(predicted_page, example):
    """Accept any manually verified supporting page."""
    valid_pages = example.get(
        "valid_source_pages",
        [example["source_page"]]
    )

    return predicted_page in valid_pages


def infer_axle_configuration(query):
    """Infer axle configuration when specified in the query."""
    query = query.lower()

    if "8.8-inch" in query:
        return "Ford 8.8-Inch Ring Gear"

    if "9.75-inch" in query:
        return "Ford 9.75-Inch Ring Gear"

    return None


# --------------------------------------------------
# 3. Specification-specific comparisons
# --------------------------------------------------

def evaluate_torque(predicted, example):

    checks = {
        "torque_value": value_matches(
            predicted["torque_value"],
            example["torque_value"]
        ),

        "torque_unit": text_matches(
            predicted["torque_unit"],
            example["torque_unit"]
        ),

        "equivalent_value": value_matches(
            predicted["equivalent_value"],
            example["equivalent_value"]
        ),

        "equivalent_unit": text_matches(
            predicted["equivalent_unit"],
            example["equivalent_unit"]
        ),

        "component": component_matches(
            predicted["component"],
            example["component"]
        ),

        "vehicle": text_matches(
            predicted["vehicle"],
            example["vehicle"]
        ),

        "source_page": source_page_matches(
            predicted["source_page"],
            example
        )
    }

    return checks


def evaluate_fluid_capacity(predicted, example):

    checks = {
        "fluid_name": text_matches(
            predicted["fluid_name"],
            example["fluid_type"]
        ),

        "capacity_value": value_matches(
            predicted["capacity_value"],
            example["capacity_value"]
        ),

        "capacity_unit": text_matches(
            predicted["capacity_unit"],
            example["capacity_unit"]
        ),

        "component": component_matches(
            predicted["component"],
            example["component"]
        ),

        "vehicle": text_matches(
            predicted["vehicle"],
            example["vehicle"]
        ),

        "source_page": source_page_matches(
            predicted["source_page"],
            example
        )
    }

    # Compare equivalent capacity only when ground truth
    # explicitly contains those fields.
    if "capacity_equivalent_value" in example:
        checks["capacity_equivalent_value"] = value_matches(
            predicted["capacity_equivalent_value"],
            example["capacity_equivalent_value"]
        )

    if "capacity_equivalent_unit" in example:
        checks["capacity_equivalent_unit"] = text_matches(
            predicted["capacity_equivalent_unit"],
            example["capacity_equivalent_unit"]
        )

    return checks


def evaluate_part_number(predicted, example):

    checks = {
        "part_number": text_matches(
            predicted["part_number"],
            example["part_number"]
        ),

        "component": component_matches(
            predicted["component"],
            example["component"]
        ),

        "vehicle": text_matches(
            predicted["vehicle"],
            example["vehicle"]
        ),

        "source_page": source_page_matches(
            predicted["source_page"],
            example
        )
    }

    return checks


# --------------------------------------------------
# 4. Initialize evaluation counters
# --------------------------------------------------

metrics = {
    "torque": defaultdict(int),
    "fluid_capacity": defaultdict(int),
    "part_number": defaultdict(int)
}

type_totals = defaultdict(int)
status_counts = defaultdict(int)

results = []

skipped_unavailable = 0
skipped_unknown = 0


# --------------------------------------------------
# 5. Evaluate all answerable examples
# --------------------------------------------------

for example in ground_truth:

    # Skip questions whose answers are unavailable.
    if not example.get("answer_available", False):
        skipped_unavailable += 1
        continue

    # Identify specification type from ground truth.
    if example.get("torque_value") is not None:
        specification_type = "torque"

    elif example.get("capacity_value") is not None:
        specification_type = "fluid_capacity"

    elif example.get("part_number") is not None:
        specification_type = "part_number"

    else:
        skipped_unknown += 1
        continue

    type_totals[specification_type] += 1

    # Support both question and query fields.
    query = example.get("query") or example.get("question")

    if not query:
        raise ValueError(
            f"Missing query/question for record {example['id']}"
        )

    print("\n" + "=" * 70)
    print("ID:", example["id"])
    print("TYPE:", specification_type)
    print("QUESTION:", query)

    # Infer configuration for axle-related questions.
    axle_configuration = infer_axle_configuration(query)

    # STEP 1: Retrieve candidate chunks.
    candidates = hybrid_search(
        query,
        top_k=30,
        axle_configuration=axle_configuration
    )

    # STEP 2: Rerank candidates.
    retrieved_chunks = rerank_documents(
        query,
        candidates,
        top_k=5
    )

    if not retrieved_chunks:
        raise ValueError(
            f"No chunks retrieved for record {example['id']}"
        )

    # STEP 3: Prepare source-labelled context.
    context = "\n\n".join(
        f"[SOURCE PAGE: {chunk['page']}]\n{chunk['text']}"
        for chunk in retrieved_chunks
    )

    # STEP 4: Extract structured specification.
    prediction = extract_specification(
        query=query,
        context=context
    )

    predicted = prediction.model_dump()

    # STEP 5: Run both validation mechanisms.
    validation = validate_specification(
        query,
        context,
        prediction
    )

    # STEP 6: Evaluate fields according to specification type.
    if specification_type == "torque":
        checks = evaluate_torque(predicted, example)

    elif specification_type == "fluid_capacity":
        checks = evaluate_fluid_capacity(predicted, example)

    else:
        checks = evaluate_part_number(predicted, example)

    # Exact match requires every applicable field to be correct.
    exact_match = all(checks.values())
    checks["exact_match"] = exact_match

    # Update per-type metrics.
    for name, correct in checks.items():
        if correct:
            metrics[specification_type][name] += 1

    # Track validation status.
    status = validation["final_status"]
    status_counts[status] += 1

    # Store individual evaluation result.
    result_record = {
        "id": example["id"],
        "specification_type": specification_type,
        "question": query,
        "expected": example,
        "predicted": predicted,
        "field_checks": checks,
        "exact_match": exact_match,
        "validation_status": status,
        "rule_based_validation": validation[
            "rule_based_validation"
        ],
        "llm_judge_validation": validation[
            "llm_judge_validation"
        ]
    }

    results.append(result_record)

    print("EXPECTED:", {
        key: example.get(key)
        for key in [
            "component",
            "torque_value",
            "capacity_value",
            "fluid_type",
            "part_number",
            "source_page"
        ]
        if key in example
    })

    print("PREDICTED:", predicted)
    print("FIELD CHECKS:", checks)
    print("EXACT MATCH:", exact_match)
    print("VALIDATION:", status)


# --------------------------------------------------
# 6. Display per-type evaluation summary
# --------------------------------------------------

print("\n" + "=" * 70)
print("UNIFIED EXTRACTION EVALUATION")
print("=" * 70)

for specification_type in [
    "torque",
    "fluid_capacity",
    "part_number"
]:

    total = type_totals[specification_type]

    print(f"\n===== {specification_type.upper()} =====")
    print("Total evaluated:", total)

    for name, correct_count in metrics[specification_type].items():

        accuracy = (
            correct_count / total * 100
            if total else 0
        )

        print(
            f"{name.replace('_', ' ').title()} Accuracy: "
            f"{accuracy:.2f}% ({correct_count}/{total})"
        )


# --------------------------------------------------
# 7. Overall exact-match accuracy
# --------------------------------------------------

total_evaluated = len(results)

total_exact_matches = sum(
    1 for result in results
    if result["exact_match"]
)

overall_accuracy = (
    total_exact_matches / total_evaluated * 100
    if total_evaluated else 0
)

print("\n===== OVERALL PERFORMANCE =====")
print("Total evaluated:", total_evaluated)
print(
    f"Overall Exact Match Accuracy: "
    f"{overall_accuracy:.2f}% "
    f"({total_exact_matches}/{total_evaluated})"
)


# --------------------------------------------------
# 8. Validation status summary
# --------------------------------------------------

print("\n===== VALIDATION STATUS =====")

for status in ["accepted", "rejected", "needs_review"]:
    print(f"{status}: {status_counts[status]}")


# --------------------------------------------------
# 9. Save detailed results and summary
# --------------------------------------------------

summary = {
    "total_ground_truth_records": len(ground_truth),
    "total_evaluated": total_evaluated,
    "skipped_unavailable": skipped_unavailable,
    "skipped_unknown": skipped_unknown,
    "overall_exact_match_accuracy": overall_accuracy,
    "type_totals": dict(type_totals),
    "metrics": {
        spec_type: dict(type_metrics)
        for spec_type, type_metrics in metrics.items()
    },
    "validation_status_counts": dict(status_counts)
}

output = {
    "summary": summary,
    "results": results
}

output_path = "data/evaluation/extraction_results.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(output, file, indent=4)

print("\nDetailed evaluation saved to:", output_path)
