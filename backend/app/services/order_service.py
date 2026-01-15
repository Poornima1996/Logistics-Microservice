from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, Dict, Any
from fastapi import HTTPException
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.schemas.order import OrderCreate, OrderStatusUpdate
from datetime import datetime


class OrderService:
    """Service layer for order operations."""
    
    @staticmethod
    def create_order(db: Session, order_data: OrderCreate) -> Order:
        """
        Create a new order with transactional stock management.
        Uses SELECT FOR UPDATE to prevent race conditions.
        """
        try:
            # Create the order
            order = Order(status="Pending")
            db.add(order)
            db.flush()  # Get order ID without committing
            
            # Process each item in the order
            for item in order_data.items:
                # Lock the product row for update to prevent race conditions
                product = db.query(Product).filter(
                    Product.id == item.product_id
                ).with_for_update().first()
                
                if not product:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Product with ID {item.product_id} not found"
                    )
                
                # Check if sufficient stock is available
                if product.stock_quantity < item.quantity:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Insufficient stock for product '{product.name}'. "
                               f"Available: {product.stock_quantity}, Requested: {item.quantity}"
                    )
                
                # Reduce stock
                product.stock_quantity -= item.quantity
                
                # Create order item with price at time of order
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity_ordered=item.quantity,
                    price_at_order=product.price
                )
                db.add(order_item)
            
            # Commit the transaction
            db.commit()
            db.refresh(order)
            return order
            
        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Error creating order: {str(e)}")
    
    @staticmethod
    def list_orders(db: Session, skip: int = 0, limit: int = 100) -> list[Order]:
        """List all orders with pagination, ordered by creation date (newest first)."""
        return db.query(Order).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_order_by_id(db: Session, order_id: int) -> Optional[Order]:
        """Get an order by ID with its items."""
        return db.query(Order).filter(Order.id == order_id).first()

    @staticmethod
    def update_order_status(
        db: Session, 
        order_id: int, 
        status_update: OrderStatusUpdate
    ) -> Order:
        """
        Update order status with validation.
        Validates status transitions (e.g., cannot ship a cancelled order).
        """
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found")
        
        # Validate status transitions
        invalid_transitions = {
            "Cancelled": ["Shipped", "Delivered"],
            "Delivered": ["Pending", "Shipped"],
        }
        
        if order.status in invalid_transitions:
            if status_update.status in invalid_transitions[order.status]:
                raise HTTPException(
                    status_code=400,
                    detail=f"Cannot change status from '{order.status}' to '{status_update.status}'"
                )

        # Update status
        order.status = status_update.status
        order.updated_at = datetime.utcnow()

        # Set timestamp based on new status
        if status_update.status == "Shipped":
            order.shipped_at = datetime.utcnow()
        elif status_update.status == "Delivered":
            order.delivered_at = datetime.utcnow()
        elif status_update.status == "Cancelled":
            # Restore stock when order is cancelled
            for item in order.items:
                product = db.query(Product).filter(Product.id == item.product_id).first()
                if product:
                    product.stock_quantity += item.quantity_ordered

        db.commit()
        db.refresh(order)
        return order

    @staticmethod
    def delete_order(db: Session, order_id: int) -> dict:
        """
        Delete an order and restore stock.
        Only allows deletion of Pending or Cancelled orders.
        """
        order = db.query(Order).filter(Order.id == order_id).first()

        if not order:
            raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found")

        # Only allow deletion of Pending or Cancelled orders
        if order.status not in ["Pending", "Cancelled"]:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot delete order with status '{order.status}'. Only Pending or Cancelled orders can be deleted."
            )

        # Restore stock if order is Pending (Cancelled orders already have stock restored)
        if order.status == "Pending":
            for item in order.items:
                product = db.query(Product).filter(Product.id == item.product_id).first()
                if product:
                    product.stock_quantity += item.quantity_ordered

        db.delete(order)
        db.commit()
        return {"message": f"Order {order_id} deleted successfully"}

