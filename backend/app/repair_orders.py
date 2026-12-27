from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import OrderStatus, RepairOrder
from app.schemas import (
    RepairOrderCreate,
    RepairOrderRead,
    RepairOrderStatusUpdate,
    RepairOrderUpdate,
)

router = APIRouter(prefix="/repair-orders", tags=["Repair orders"])

DbSession = Annotated[Session, Depends(get_db)]
OrderId = Annotated[int, Path(ge=1, le=2_147_483_647)]
CLOSED_STATUSES = {OrderStatus.PICKED_UP, OrderStatus.CANCELLED}
CANCELLABLE_STATUSES = {OrderStatus.RECEIVED, OrderStatus.IN_PROGRESS}
NEXT_STATUS = {
    OrderStatus.RECEIVED: OrderStatus.IN_PROGRESS,
    OrderStatus.IN_PROGRESS: OrderStatus.READY,
    OrderStatus.READY: OrderStatus.PICKED_UP,
}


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

@router.patch("/{order_id}", response_model=RepairOrderRead)
def update_repair_order(order_id: OrderId, data: RepairOrderUpdate, db: DbSession) -> RepairOrder:
    order = get_repair_order(order_id, db)
    if order.status in CLOSED_STATUSES:
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="Closed repair order cannot be edited"
        )
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(order, field, value)
    db.commit()
    db.refresh(order)
    return order

@router.patch("/{order_id}/status", response_model=RepairOrderRead)
def change_repair_order_status(
    order_id: OrderId, data: RepairOrderStatusUpdate, db: DbSession
) -> RepairOrder:
    order = get_repair_order(order_id, db)
    if NEXT_STATUS.get(order.status) != data.status:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail=f"Cannot change status from {order.status} to {data.status}",
        )
    order.status = data.status
    db.commit()
    db.refresh(order)
    return order

@router.post("/{order_id}/cancel", response_model=RepairOrderRead)
def cancel_repair_order(order_id: OrderId, db: DbSession) -> RepairOrder:
    order = get_repair_order(order_id, db)
    if order.status not in CANCELLABLE_STATUSES:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail=f"Cannot cancel repair order with status {order.status}",
        )
    order.status = OrderStatus.CANCELLED
    db.commit()
    db.refresh(order)
    return order