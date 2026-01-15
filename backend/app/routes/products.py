from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.product import ProductCreate, ProductResponse
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """
    Create a new product with initial stock.
    
    - **name**: Product name (required)
    - **description**: Product description (optional)
    - **price**: Product price (must be positive)
    - **stock_quantity**: Initial stock quantity (must be non-negative)
    """
    try:
        created_product = ProductService.create_product(db, product)
        return created_product
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating product: {str(e)}")


@router.get("/", response_model=List[ProductResponse])
def list_products(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    db: Session = Depends(get_db)
) -> List[ProductResponse]:
    """
    Get a list of products with pagination.

    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (default: 100, max: 1000)
    """
    products = ProductService.get_products(db, skip=skip, limit=limit)
    return products


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """
    Get a specific product by ID.

    - **product_id**: The ID of the product to retrieve
    """
    product = ProductService.get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found")
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product: ProductCreate,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """
    Update an existing product.

    - **product_id**: The ID of the product to update
    - **name**: New product name
    - **description**: New product description
    - **price**: New product price
    - **stock_quantity**: New stock quantity
    """
    updated_product = ProductService.update_product(db, product_id, product)
    return updated_product


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> dict:
    """
    Delete a product.

    Note: Cannot delete products that have been ordered.

    - **product_id**: The ID of the product to delete
    """
    result = ProductService.delete_product(db, product_id)
    return result

