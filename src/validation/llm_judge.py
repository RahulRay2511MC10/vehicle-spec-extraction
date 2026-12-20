
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from src.validation.judge_schema import ValidationResult

load_dotenv()


# Initialize the judge model
llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0
)

# Force structured output
judge_llm = llm.with_structured_output(
    ValidationResult
)


def judge_extraction(query, context, specification):

    system_prompt = """
    You are an independent factual verification system
    for automotive workshop manual specifications.

    Compare the extracted specification with the supplied
    manual evidence.

    Evaluation rules:

    1. Check whether the component matches the query.
    2. Verify the numerical torque value against the evidence.
    3. Check the torque unit.
    4. Do not accept values based on external knowledge.
    5. Do not assume missing information.
    6. Equivalent units are acceptable only when
       numerically consistent.
    7. If evidence is insufficient, mark the result false.
    8. Explain your decision using the supplied evidence.
    """

    user_prompt = f"""
    USER QUERY:
    {query}

    MANUAL EVIDENCE:
    {context}

    EXTRACTED SPECIFICATION:
    {specification.model_dump_json(indent=2)}

    Evaluate whether the extracted specification
    is factually supported by the manual evidence.
    """

    result = judge_llm.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])

    return result
