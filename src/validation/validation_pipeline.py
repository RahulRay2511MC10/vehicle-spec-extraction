
from src.validation.torque_validator import validate_torque
from src.validation.fluid_validator import validate_fluid_capacity
from src.validation.part_number_validator import validate_part_number

from src.validation.llm_judge import judge_extraction


def validate_specification(query, context, specification):

    # Step 1: Select the correct rule-based validator.
    # The validator depends on the type of specification extracted.

    if specification.specification_type == "torque":

        rule_result = validate_torque(
            specification,
            context
        )

    elif specification.specification_type == "fluid_capacity":

        rule_result = validate_fluid_capacity(
            specification,
            context
        )

    elif specification.specification_type == "part_number":

        rule_result = validate_part_number(
            specification,
            context
        )

    else:

        return {
            "final_status": "rejected",
            "rule_based_validation": {
                "is_valid": False,
                "message": "Unsupported specification type."
            },
            "llm_judge_validation": None
        }

    # Step 2: Evaluate the extracted specification
    # using the LLM judge.
    judge_result = judge_extraction(
        query,
        context,
        specification
    )

    # Step 3: Combine rule-based and LLM validation.
    if (
        rule_result["is_valid"]
        and judge_result.is_factually_correct
    ):
        final_status = "accepted"

    elif (
        not rule_result["is_valid"]
        and not judge_result.is_factually_correct
    ):
        final_status = "rejected"

    else:
        final_status = "needs_review"

    # Step 4: Return all validation details.
    return {
        "final_status": final_status,
        "rule_based_validation": rule_result,
        "llm_judge_validation": judge_result.model_dump()
    }
