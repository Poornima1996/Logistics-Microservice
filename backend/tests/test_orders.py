import pytest
from fastapi.testclient import TestClient


def test_create_order_success(client: TestClient):
    """Test successful order creation with sufficient stock."""
    # First, create a product with stock
    product_data = {
        "name": "Test Product",
        "description": "A test product",
        "price": 29.99,
        "stock_quantity": 100
    }
    product_response = client.post("/products/", json=product_data)
    assert product_response.status_code == 201
    product_id = product_response.json()["id"]
    
    # Create an order
    order_data = {
        "items": [
            {"product_id": product_id, "quantity": 5}
        ]
    }
    order_response = client.post("/orders/", json=order_data)
    
    # Assertions
    assert order_response.status_code == 201
    order_json = order_response.json()
    assert order_json["status"] == "Pending"
    assert len(order_json["items"]) == 1
    assert order_json["items"][0]["product_id"] == product_id
    assert order_json["items"][0]["quantity_ordered"] == 5
    assert order_json["items"][0]["price_at_order"] == 29.99
    
    # Verify stock was reduced
    products_response = client.get("/products/")
    products = products_response.json()
    assert products[0]["stock_quantity"] == 95  # 100 - 5


def test_create_order_insufficient_stock(client: TestClient):
    """Test order creation fails with insufficient stock."""
    # Create a product with limited stock
    product_data = {
        "name": "Limited Product",
        "description": "A product with limited stock",
        "price": 49.99,
        "stock_quantity": 3
    }
    product_response = client.post("/products/", json=product_data)
    assert product_response.status_code == 201
    product_id = product_response.json()["id"]
    
    # Try to order more than available
    order_data = {
        "items": [
            {"product_id": product_id, "quantity": 10}
        ]
    }
    order_response = client.post("/orders/", json=order_data)
    
    # Assertions
    assert order_response.status_code == 400
    assert "Insufficient stock" in order_response.json()["detail"]
    
    # Verify stock was NOT reduced
    products_response = client.get("/products/")
    products = products_response.json()
    assert products[0]["stock_quantity"] == 3  # Stock unchanged


def test_create_order_product_not_found(client: TestClient):
    """Test order creation fails when product doesn't exist."""
    order_data = {
        "items": [
            {"product_id": 9999, "quantity": 1}
        ]
    }
    order_response = client.post("/orders/", json=order_data)
    
    # Assertions
    assert order_response.status_code == 404
    assert "not found" in order_response.json()["detail"]


def test_get_order_by_id(client: TestClient):
    """Test retrieving an order by ID."""
    # Create a product
    product_data = {
        "name": "Test Product",
        "price": 19.99,
        "stock_quantity": 50
    }
    product_response = client.post("/products/", json=product_data)
    product_id = product_response.json()["id"]
    
    # Create an order
    order_data = {
        "items": [
            {"product_id": product_id, "quantity": 2}
        ]
    }
    order_response = client.post("/orders/", json=order_data)
    order_id = order_response.json()["id"]
    
    # Get the order
    get_response = client.get(f"/orders/{order_id}")
    
    # Assertions
    assert get_response.status_code == 200
    order_json = get_response.json()
    assert order_json["id"] == order_id
    assert order_json["status"] == "Pending"
    assert len(order_json["items"]) == 1


def test_update_order_status(client: TestClient):
    """Test updating order status."""
    # Create a product and order
    product_data = {"name": "Product", "price": 10.0, "stock_quantity": 10}
    product_response = client.post("/products/", json=product_data)
    product_id = product_response.json()["id"]
    
    order_data = {"items": [{"product_id": product_id, "quantity": 1}]}
    order_response = client.post("/orders/", json=order_data)
    order_id = order_response.json()["id"]
    
    # Update status to Shipped
    status_update = {"status": "Shipped"}
    update_response = client.patch(f"/orders/{order_id}/status", json=status_update)
    
    # Assertions
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "Shipped"


def test_update_order_status_invalid_transition(client: TestClient):
    """Test that invalid status transitions are rejected."""
    # Create a product and order
    product_data = {"name": "Product", "price": 10.0, "stock_quantity": 10}
    product_response = client.post("/products/", json=product_data)
    product_id = product_response.json()["id"]
    
    order_data = {"items": [{"product_id": product_id, "quantity": 1}]}
    order_response = client.post("/orders/", json=order_data)
    order_id = order_response.json()["id"]
    
    # Cancel the order
    client.patch(f"/orders/{order_id}/status", json={"status": "Cancelled"})
    
    # Try to ship a cancelled order (should fail)
    update_response = client.patch(f"/orders/{order_id}/status", json={"status": "Shipped"})

    # Assertions
    assert update_response.status_code == 400
    assert "Cannot change status" in update_response.json()["detail"]


def test_list_orders(client: TestClient):
    """Test listing all orders."""
    # Create a product
    product_data = {
        "name": "List Test Product",
        "description": "Product for list test",
        "price": 19.99,
        "stock_quantity": 50
    }
    product_response = client.post("/products/", json=product_data)
    product_id = product_response.json()["id"]

    # Create multiple orders
    for _ in range(3):
        order_data = {
            "items": [{"product_id": product_id, "quantity": 1}]
        }
        client.post("/orders/", json=order_data)

    # List all orders
    list_response = client.get("/orders/")

    # Assertions
    assert list_response.status_code == 200
    orders = list_response.json()
    assert isinstance(orders, list)
    assert len(orders) >= 3  # At least the 3 we just created

    # Check order structure
    for order in orders:
        assert "id" in order
        assert "status" in order
        assert "created_at" in order
        assert "items" in order
