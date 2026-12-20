
from pydantic import BaseModel, Field


class ValidationResult(BaseModel):

    is_factually_correct: bool = Field(
        description="Whether the extracted specification is supported by the evidence"
    )

    component_match: bool = Field(
        description="Whether the component matches the requested component"
    )

    value_match: bool = Field(
        description="Whether the torque value matches the evidence"
    )

    unit_match: bool = Field(
        description="Whether the torque unit is consistent with the evidence"
    )

    reason: str = Field(
        description="Explanation supporting the validation decision"
    )

    confidence: float = Field(
        ge=0,
        le=1,
        description="Confidence score between 0 and 1"
    )
