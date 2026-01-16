from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi import HTTPException
from app.models.product import Product
from app.models.order import OrderItem
from app.schemas.product import ProductCreate


class ProductService:
    """Service layer for product operations."""

    @staticmethod
    def create_product(db: Session, product_data: ProductCreate) -> Product:
        """Create a new product with initial stock."""
        product = Product(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            stock_quantity=product_data.stock_quantity
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def get_products(db: Session, skip: int = 0, limit: int = 100) -> List[Product]:
        """Get list of products with pagination."""
        return db.query(Product).offset(skip).limit(limit).all()

    @staticmethod
    def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
        """Get a product by ID."""
        return db.query(Product).filter(Product.id == product_id).first()

    @staticmethod
    def update_product(db: Session, product_id: int, product_data: ProductCreate) -> Product:
        """Update an existing product."""
        product = db.query(Product).filter(Product.id == product_id).first()

        if not product:
            raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found")

        # Update fields
        product.name = product_data.name  # type: ignore
        product.description = product_data.description  # type: ignore
        product.price = product_data.price  # type: ignore
        product.stock_quantity = product_data.stock_quantity  # type: ignore

        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def delete_product(db: Session, product_id: int) -> dict:
        """
        Delete a product.
        Prevents deletion if product has been ordered.
        """
        product = db.query(Product).filter(Product.id == product_id).first()

        if not product:
            raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found")

        # Check if product has been ordered
        order_items = db.query(OrderItem).filter(OrderItem.product_id == product_id).first()
        if order_items:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete product that has been ordered. Consider marking it as out of stock instead."
            )

        db.delete(product)
        db.commit()
        return {"message": f"Product {product_id} deleted successfully"}

