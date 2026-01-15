from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.order import OrderCreate, OrderResponse, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/", response_model=List[OrderResponse])
def list_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> List[OrderResponse]:
    """
    List all orders with pagination.

    **skip**: Number of orders to skip (default: 0)
    **limit**: Maximum number of orders to return (default: 100)
    """
    orders = OrderService.list_orders(db, skip=skip, limit=limit)
    return orders


@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db)
) -> OrderResponse:
    """
    Create a new order.
    
    This endpoint:
    - Checks stock availability for all products
    - Reduces stock transactionally
    - Uses SELECT FOR UPDATE to prevent race conditions
    - Returns 400 if insufficient stock
    - Returns 404 if product not found
    
    **items**: List of products with quantities to order
    """
    created_order = OrderService.create_order(db, order)
    return created_order


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
) -> OrderResponse:
    """
    Get order details by ID.
    
    Returns the order with all its items including:
    - Product IDs
    - Quantities ordered
    - Prices at time of order
    """
    order = OrderService.get_order_by_id(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found")
    return order


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db)
) -> OrderResponse:
    """
    Update order status.

    Validates status transitions:
    - Cannot ship or deliver a cancelled order
    - Cannot change status of a delivered order

    **Allowed statuses**: Pending, Shipped, Delivered, Cancelled
    """
    updated_order = OrderService.update_order_status(db, order_id, status_update)
    return updated_order


@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db)
) -> dict:
    """
    Delete an order.

    - Only Pending or Cancelled orders can be deleted
    - Stock is automatically restored for Pending orders
    - Returns 400 if order is Shipped or Delivered

    **order_id**: The ID of the order to delete
    """
    result = OrderService.delete_order(db, order_id)
    return result

