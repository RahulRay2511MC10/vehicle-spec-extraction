
from pydantic import BaseModel, Field
from typing import Literal


class VehicleSpecification(BaseModel):

    # Identifies which type of specification was requested.
    specification_type: Literal[
        "torque",
        "fluid_capacity",
        "part_number"
    ]

    # Common information.
    component: str = Field(
        description="Vehicle component or item name"
    )
    brake_type: str | None = Field(
    default=None,
    description="Brake configuration, such as Front disc brake or Rear disc brake"
     )

    vehicle: str = Field(
        description="Vehicle make, model and year"
    )

    # Torque specification fields.
    torque_value: float | None = None
    torque_unit: str | None = None
    equivalent_value: float | None = None
    equivalent_unit: str | None = None

    # Fluid capacity fields.
    fluid_name: str | None = None
    capacity_value: float | None = None
    capacity_unit: str | None = None
    capacity_equivalent_value: float | None = None
    capacity_equivalent_unit: str | None = None

    # Part number field.
    part_number: str | None = None

    # Source information.
    source_page: int | None = None
