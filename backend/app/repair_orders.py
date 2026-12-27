from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RepairOrder
from app.schemas import RepairOrderCreate, RepairOrderRead

router = APIRouter(prefix="/repair-orders", tags=["Repair orders"])

DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=RepairOrderRead, status_code=status.HTTP_201_CREATED)
def create_repair_order(data: RepairOrderCreate, db: DbSession) -> RepairOrder:
    order = RepairOrder(**data.model_dump())
    db.add(order)
    db.commit()
    db.refresh(order)
    return order