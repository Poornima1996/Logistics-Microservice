from pydantic import BaseModel, Field
from typing import Optional


class ProductCreate(BaseModel):
    """Schema for creating a new product."""
    
    name: str = Field(..., min_length=1, max_length=255, description="Product name")
    description: Optional[str] = Field(None, description="Product description")
    price: float = Field(..., gt=0, description="Product price (must be positive)")
    stock_quantity: int = Field(..., ge=0, description="Initial stock quantity (must be non-negative)")


class ProductResponse(BaseModel):
    """Schema for product response."""
    
    id: int
    name: str
    description: Optional[str]
    price: float
    stock_quantity: int
    
    class Config:
        from_attributes = True

