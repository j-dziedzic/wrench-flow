from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator

from app.models import OrderStatus


ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)
]
Phone = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[0-9]{9}$")
]
IssueDescription = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=10, max_length=1000)
]

class RepairOrderCreate(BaseModel):
    customer_name: ShortText
    customer_phone: Phone
    bike: ShortText
    issue_description: IssueDescription

class RepairOrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str
    customer_phone: str
    bike: str
    issue_description: str
    status: OrderStatus
    created_at: datetime
    updated_at: datetime

class RepairOrderUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_name: ShortText | None = None
    customer_phone: Phone | None = None
    bike: ShortText | None = None
    issue_description: IssueDescription | None = None

    @field_validator("*")
    @classmethod
    def reject_null(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Field cannot be null")
        return value

class RepairOrderStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: OrderStatus