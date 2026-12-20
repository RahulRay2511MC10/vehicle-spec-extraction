
import json
from pathlib import Path

import streamlit as st

from src.pipeline import query_vehicle_manual


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Vehicle Specification Extractor",
    page_icon="🚗",
    layout="wide"
)

# --------------------------------------------------
# HELPER FUNCTION: LOAD EVALUATION RESULTS
# --------------------------------------------------

def load_evaluation_results():
    """Load the latest saved evaluation results."""
    evaluation_path = Path("data/evaluation/extraction_results.json")

    if not evaluation_path.exists():
        return None

    with open(evaluation_path, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title("Vehicle Specification Extraction System")

st.write(
    "Ask questions about the 2014 Ford F-150 workshop manual "
    "and extract torque specifications, fluid capacities, "
    "and part numbers."
)

st.divider()

# Keep extraction and evaluation in separate tabs.
tab_extract, tab_evaluation = st.tabs(
    ["Specification Extraction", "Evaluation Report"]
)


# ==================================================
# TAB 1: SPECIFICATION EXTRACTION
# ==================================================

with tab_extract:

    # --------------------------------------------------
    # USER QUERY
    # --------------------------------------------------

    query = st.text_input(
        "Enter your question",
        placeholder=(
            "Example: What is the torque for front brake "
            "caliper guide pin bolts?"
        )
    )

    # --------------------------------------------------
    # RUN EXTRACTION PIPELINE
    # --------------------------------------------------

    if st.button("Extract Specification", type="primary"):

        if not query.strip():
            st.warning("Please enter a question first.")

        else:
            try:
                # Show a loading indicator while the pipeline runs.
                with st.spinner(
                    "Retrieving information and extracting specification..."
                ):
                    result = query_vehicle_manual(query)

                specification = result["specification"]
                validation = result["validation"]
                source_evidence = result.get("source_evidence", [])

                st.success("Extraction completed successfully!")

                st.divider()

                # --------------------------------------------------
                # DISPLAY SPECIFICATION
                # --------------------------------------------------

                st.subheader("Extracted Specification")

                st.write(
                    "**Specification Type:**",
                    specification["specification_type"]
                    .replace("_", " ")
                    .title()
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Component:**")
                    st.write(
                        specification.get("component") or "Not available"
                    )

                with col2:
                    st.write("**Vehicle:**")
                    st.write(
                        specification.get("vehicle") or "Not available"
                    )

                spec_type = specification["specification_type"]

                # Display torque-specific fields.
                if spec_type == "torque":

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric(
                            "Torque",
                            (
                                f"{specification['torque_value']} "
                                f"{specification['torque_unit']}"
                                if specification.get("torque_value") is not None
                                else "Not available"
                            )
                        )

                    with col2:
                        st.metric(
                            "Equivalent Torque",
                            (
                                f"{specification['equivalent_value']} "
                                f"{specification['equivalent_unit']}"
                                if specification.get("equivalent_value") is not None
                                else "Not available"
                            )
                        )

                # Display fluid-capacity-specific fields.
                elif spec_type == "fluid_capacity":

                    st.write("**Fluid:**")
                    st.write(
                        specification.get("fluid_name") or "Not available"
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric(
                            "Capacity",
                            (
                                f"{specification['capacity_value']} "
                                f"{specification['capacity_unit']}"
                                if specification.get("capacity_value") is not None
                                else "Not available"
                            )
                        )

                    with col2:
                        st.metric(
                            "Equivalent Capacity",
                            (
                                f"{specification['capacity_equivalent_value']} "
                                f"{specification['capacity_equivalent_unit']}"
                                if specification.get(
                                    "capacity_equivalent_value"
                                ) is not None
                                else "Not available"
                            )
                        )

                # Display part-number-specific fields.
                elif spec_type == "part_number":

                    st.metric(
                        "Part Number",
                        specification.get("part_number") or "Not available"
                    )

                # Display source page.
                st.write(
                    "**Source Page:**",
                    specification.get("source_page") or "Not available"
                )

                st.divider()

                # --------------------------------------------------
                # DISPLAY VALIDATION
                # --------------------------------------------------

                st.subheader("Validation Results")

                status = validation.get("final_status", "unknown")

                if status == "accepted":
                    st.success("Validation Status: ACCEPTED")

                elif status == "rejected":
                    st.error("Validation Status: REJECTED")

                else:
                    st.warning("Validation Status: NEEDS REVIEW")

                with st.expander("Rule-Based Validation"):
                    st.json(
                        validation.get("rule_based_validation", {})
                    )

                with st.expander("LLM Judge Validation"):
                    st.json(
                        validation.get("llm_judge_validation", {})
                    )

                # --------------------------------------------------
                # DISPLAY SOURCE EVIDENCE
                # --------------------------------------------------

                with st.expander("View Retrieved Source Evidence"):

                    if source_evidence:
                        for index, evidence in enumerate(
                            source_evidence, start=1
                        ):
                            st.markdown(
                                f"**Evidence {index} — "
                                f"Manual Page {evidence['page']}**"
                            )

                            st.text(evidence["text"])
                            st.divider()

                    else:
                        st.info("No source evidence available.")

                # Display the complete structured output.
                with st.expander("View Complete JSON Output"):
                    st.json(result)

            except Exception as error:
                st.error(f"An error occurred: {error}")


# ==================================================
# TAB 2: EVALUATION REPORT
# ==================================================

with tab_evaluation:

    st.header("System Evaluation Report")

    st.write(
        "Performance metrics calculated from the saved evaluation "
        "dataset. These results measure the system against manually "
        "prepared ground-truth specifications."
    )

    evaluation_data = load_evaluation_results()

    if evaluation_data is None:

        st.warning(
            "Evaluation results were not found. "
            "Run the evaluation script first:"
        )

        st.code(
            "python -m src.evaluation.evaluate_extraction",
            language="bash"
        )

    else:

        summary = evaluation_data["summary"]
        results = evaluation_data["results"]

        metrics = summary["metrics"]
        type_totals = summary["type_totals"]

        # --------------------------------------------------
        # OVERALL PERFORMANCE
        # --------------------------------------------------

        st.subheader("Overall Performance")

        total_evaluated = summary["total_evaluated"]
        skipped_unavailable = summary.get("skipped_unavailable", 0)

        overall_accuracy = summary["overall_exact_match_accuracy"]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Exact Match Accuracy",
                f"{overall_accuracy:.2f}%"
            )

        with col2:
            st.metric(
                "Evaluated Test Cases",
                total_evaluated
            )

        with col3:
            st.metric(
                "Skipped Unavailable Cases",
                skipped_unavailable
            )

        st.caption(
            "Exact match requires all evaluated specification fields "
            "to match the ground truth."
        )

        st.divider()

        # --------------------------------------------------
        # CATEGORY-WISE ACCURACY
        # --------------------------------------------------

        st.subheader("Category-wise Performance")

        category_rows = []

        for category, total in type_totals.items():

            category_metrics = metrics.get(category, {})

            correct = category_metrics.get("exact_match", 0)

            accuracy = (
                (correct / total) * 100
                if total > 0
                else 0
            )

            category_rows.append({
                "Specification Type": category.replace(
                    "_", " "
                ).title(),
                "Correct Predictions": f"{correct}/{total}",
                "Accuracy": f"{accuracy:.2f}%"
            })

        st.table(category_rows)

        # Show a visual comparison of category accuracy.
        chart_data = {
            row["Specification Type"]: float(
                row["Accuracy"].replace("%", "")
            )
            for row in category_rows
        }

        st.bar_chart(chart_data)

        st.divider()

        # --------------------------------------------------
        # FIELD-LEVEL ACCURACY
        # --------------------------------------------------

        st.subheader("Field-level Performance")

        st.write(
            "This section shows how accurately the system extracts "
            "individual fields, even when the complete prediction "
            "does not match."
        )

        for category, total in type_totals.items():

            category_metrics = metrics.get(category, {})

            with st.expander(
                category.replace("_", " ").title()
            ):

                field_rows = []

                for field, correct_count in category_metrics.items():

                    # Exact match is reported separately above.
                    if field == "exact_match":
                        continue

                    accuracy = (
                        (correct_count / total) * 100
                        if total > 0
                        else 0
                    )

                    field_rows.append({
                        "Field": field.replace("_", " ").title(),
                        "Correct": f"{correct_count}/{total}",
                        "Accuracy": f"{accuracy:.2f}%"
                    })

                if field_rows:
                    st.table(field_rows)
                else:
                    st.info("No field-level metrics available.")

        st.divider()

        # --------------------------------------------------
        # VALIDATION STATUS DISTRIBUTION
        # --------------------------------------------------

        st.subheader("Validation Status Distribution")

        validation_counts = summary.get(
            "validation_status_counts", {}
        )

        status_columns = st.columns(3)

        status_names = ["accepted", "needs_review", "rejected"]

        for column, status_name in zip(
            status_columns, status_names
        ):

            with column:
                st.metric(
                    status_name.replace("_", " ").title(),
                    validation_counts.get(status_name, 0)
                )

        if validation_counts:
            st.bar_chart(validation_counts)

        st.divider()

        # --------------------------------------------------
        # INCORRECT PREDICTIONS
        # --------------------------------------------------

        st.subheader("Incorrect Predictions")

        incorrect_results = [
            item for item in results
            if not item.get("exact_match", False)
        ]

        if incorrect_results:

            st.write(
                f"Found {len(incorrect_results)} predictions "
                "that did not exactly match the ground truth."
            )

            for item in incorrect_results:

                question = item.get(
                    "question",
                    item.get("query", "Question not available")
                )

                with st.expander(
                    f"Test Case {item['id']} — "
                    f"{item['specification_type'].replace('_', ' ').title()}"
                ):

                    st.write("**Question:**")
                    st.write(question)

                    st.write("**Mismatched Fields:**")

                    field_checks = item.get("field_checks", {})

                    mismatched_fields = [
                        field
                        for field, passed in field_checks.items()
                        if not passed
                    ]

                    if mismatched_fields:
                        for field in mismatched_fields:
                            st.write(f"- {field.replace('_', ' ').title()}")
                    else:
                        st.write("Exact-match mismatch.")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**Expected Output:**")
                        st.json(item.get("expected", {}))

                    with col2:
                        st.write("**Predicted Output:**")
                        st.json(item.get("predicted", {}))

        else:
            st.success("All evaluated predictions matched the ground truth.")

        st.divider()

        # --------------------------------------------------
        # EVALUATION LIMITATIONS
        # --------------------------------------------------

        with st.expander("Evaluation Notes and Limitations"):

            st.write(
                "- Evaluation uses a manually prepared ground-truth dataset."
            )

            st.write(
                "- Exact match is strict: a mismatch in any evaluated "
                "field can make the complete prediction incorrect."
            )

            st.write(
                "- Field-level accuracy helps identify which parts "
                "of the extraction pipeline need improvement."
            )

            st.write(
                "- Validation status and exact-match accuracy measure "
                "different things and should be interpreted separately."
            )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.markdown(
    """
    <div style="text-align: center; color: gray; padding: 10px;">
        Made with <span style="color: #ff4b4b;">♥</span> by
        <strong>Rahul</strong>
    </div>
    """,
    unsafe_allow_html=True
)
