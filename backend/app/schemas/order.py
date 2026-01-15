from pydantic import BaseModel, Field, field_validator
from typing import List
from datetime import datetime


class OrderItemCreate(BaseModel):
    """Schema for creating an order item."""
    
    product_id: int = Field(..., gt=0, description="Product ID")
    quantity: int = Field(..., gt=0, description="Quantity to order (must be positive)")


class OrderCreate(BaseModel):
    """Schema for creating a new order."""
    
    items: List[OrderItemCreate] = Field(..., min_length=1, description="List of items to order")
    
    @field_validator('items')
    @classmethod
    def validate_items(cls, v):
        if not v:
            raise ValueError("Order must contain at least one item")
        return v


class ProductInfo(BaseModel):
    """Basic product information for order items."""

    id: int
    name: str
    description: str | None = None

    class Config:
        from_attributes = True


class OrderItemResponse(BaseModel):
    """Schema for order item response."""

    id: int
    product_id: int
    quantity_ordered: int
    price_at_order: float
    product: ProductInfo | None = None  # Include product details

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    """Schema for order response."""

    id: int
    status: str
    created_at: datetime
    updated_at: datetime | None = None
    shipped_at: datetime | None = None
    delivered_at: datetime | None = None
    items: List[OrderItemResponse]

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    """Schema for updating order status."""
    
    status: str = Field(..., description="New order status")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        allowed_statuses = ["Pending", "Shipped", "Delivered", "Cancelled"]
        if v not in allowed_statuses:
            raise ValueError(f"Status must be one of: {', '.join(allowed_statuses)}")
        return v

