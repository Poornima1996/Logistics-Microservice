"""
Database seeding script to populate the database with test data.
Run this script to reset and populate the database with sample products and orders.
"""
import sys
import os

# Add the parent directory to the path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.config import settings
from datetime import datetime, timedelta

# Create engine and session
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def reset_database():
    """Drop all tables and recreate them."""
    print("🗑️  Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    print("✅ Tables dropped successfully!")
    
    print("📦 Creating all tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully!")


def seed_products(db):
    """Seed the database with sample products."""
    print("\n📦 Seeding products...")
    
    products = [
        Product(
            name="Laptop - Dell XPS 15",
            description="High-performance laptop with 16GB RAM and 512GB SSD",
            price=1299.99,
            stock_quantity=25
        ),
        Product(
            name="Wireless Mouse",
            description="Ergonomic wireless mouse with USB receiver",
            price=29.99,
            stock_quantity=150
        ),
        Product(
            name="Mechanical Keyboard",
            description="RGB mechanical keyboard with Cherry MX switches",
            price=89.99,
            stock_quantity=75
        ),
        Product(
            name="USB-C Hub",
            description="7-in-1 USB-C hub with HDMI, USB 3.0, and SD card reader",
            price=49.99,
            stock_quantity=100
        ),
        Product(
            name="Monitor - 27 inch 4K",
            description="27-inch 4K UHD monitor with HDR support",
            price=399.99,
            stock_quantity=40
        ),
        Product(
            name="Webcam HD 1080p",
            description="Full HD webcam with built-in microphone",
            price=79.99,
            stock_quantity=60
        ),
        Product(
            name="Laptop Stand",
            description="Adjustable aluminum laptop stand",
            price=39.99,
            stock_quantity=80
        ),
        Product(
            name="External SSD 1TB",
            description="Portable external SSD with USB 3.1 Gen 2",
            price=129.99,
            stock_quantity=50
        ),
        Product(
            name="Noise Cancelling Headphones",
            description="Over-ear wireless headphones with active noise cancellation",
            price=249.99,
            stock_quantity=35
        ),
        Product(
            name="Desk Lamp LED",
            description="Adjustable LED desk lamp with touch control",
            price=34.99,
            stock_quantity=90
        ),
    ]
    
    db.add_all(products)
    db.commit()
    print(f"✅ Added {len(products)} products!")
    return products


def seed_orders(db, products):
    """Seed the database with sample orders."""
    print("\n📋 Seeding orders...")
    
    orders_data = [
        # Order 1: Pending - Multiple items
        {
            "status": "Pending",
            "created_at": datetime.utcnow() - timedelta(hours=2),
            "items": [
                {"product": products[0], "quantity": 2, "price": products[0].price},  # Laptop
                {"product": products[1], "quantity": 3, "price": products[1].price},  # Mouse
            ]
        },
        # Order 2: Shipped - Single item
        {
            "status": "Shipped",
            "created_at": datetime.utcnow() - timedelta(days=1),
            "shipped_at": datetime.utcnow() - timedelta(hours=12),
            "items": [
                {"product": products[4], "quantity": 1, "price": products[4].price},  # Monitor
            ]
        },
        # Order 3: Delivered - Multiple items
        {
            "status": "Delivered",
            "created_at": datetime.utcnow() - timedelta(days=5),
            "shipped_at": datetime.utcnow() - timedelta(days=4),
            "delivered_at": datetime.utcnow() - timedelta(days=2),
            "items": [
                {"product": products[2], "quantity": 1, "price": products[2].price},  # Keyboard
                {"product": products[3], "quantity": 2, "price": products[3].price},  # USB-C Hub
            ]
        },
        # Order 4: Cancelled - Single item
        {
            "status": "Cancelled",
            "created_at": datetime.utcnow() - timedelta(days=3),
            "items": [
                {"product": products[5], "quantity": 2, "price": products[5].price},  # Webcam
            ]
        },
        # Order 5: Pending - Large order
        {
            "status": "Pending",
            "created_at": datetime.utcnow() - timedelta(hours=5),
            "items": [
                {"product": products[6], "quantity": 5, "price": products[6].price},  # Laptop Stand
                {"product": products[9], "quantity": 3, "price": products[9].price},  # Desk Lamp
            ]
        },
        # Order 6: Shipped - Multiple items
        {
            "status": "Shipped",
            "created_at": datetime.utcnow() - timedelta(days=2),
            "shipped_at": datetime.utcnow() - timedelta(days=1),
            "items": [
                {"product": products[7], "quantity": 1, "price": products[7].price},  # External SSD
                {"product": products[8], "quantity": 1, "price": products[8].price},  # Headphones
            ]
        },
    ]

    # Create orders and reduce stock
    for order_data in orders_data:
        order = Order(
            status=order_data["status"],
            created_at=order_data["created_at"],
            shipped_at=order_data.get("shipped_at"),
            delivered_at=order_data.get("delivered_at")
        )
        db.add(order)
        db.flush()  # Get order ID

        # Add order items and reduce stock
        for item_data in order_data["items"]:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data["product"].id,
                quantity_ordered=item_data["quantity"],
                price_at_order=item_data["price"]
            )
            db.add(order_item)

            # Reduce stock for non-cancelled orders
            if order_data["status"] != "Cancelled":
                item_data["product"].stock_quantity -= item_data["quantity"]

    db.commit()
    print(f"✅ Added {len(orders_data)} orders!")


def main():
    """Main function to reset and seed the database."""
    print("=" * 60)
    print("🌱 DATABASE RESET AND SEED SCRIPT")
    print("=" * 60)

    # Reset database
    reset_database()

    # Create session
    db = SessionLocal()

    try:
        # Seed data
        products = seed_products(db)
        seed_orders(db, products)

        print("\n" + "=" * 60)
        print("✅ DATABASE SEEDED SUCCESSFULLY!")
        print("=" * 60)
        print("\n📊 Summary:")
        print(f"   • Products: {db.query(Product).count()}")
        print(f"   • Orders: {db.query(Order).count()}")
        print(f"   • Order Items: {db.query(OrderItem).count()}")
        print("\n🚀 You can now start using the application!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

