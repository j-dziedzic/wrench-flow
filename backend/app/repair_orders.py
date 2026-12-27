from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RepairOrder
from app.schemas import RepairOrderCreate, RepairOrderRead

router = APIRouter(prefix="/repair-orders", tags=["Repair orders"])

DbSession = Annotated[Session, Depends(get_db)]
OrderId = Annotated[int, Path(ge=1, le=2_147_483_647)]


@router.post("", response_model=RepairOrderRead, status_code=status.HTTP_201_CREATED)
def create_repair_order(data: RepairOrderCreate, db: DbSession) -> RepairOrder:
    order = RepairOrder(**data.model_dump())
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

@router.get("", response_model=list[RepairOrderRead])
def list_repair_orders(db: DbSession) -> Sequence[RepairOrder]:
    query = select(RepairOrder).order_by(RepairOrder.id.desc())
    return db.scalars(query).all()

@router.get("/{order_id}", response_model=RepairOrderRead)
def get_repair_order(order_id: OrderId, db: DbSession) -> RepairOrder:
    order = db.get(RepairOrder, order_id)
    if order is None:
       raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Repair order not found")
    return order