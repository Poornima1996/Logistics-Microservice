import pytest
from fastapi.testclient import TestClient


def test_create_product(client: TestClient):
    """Test creating a new product."""
    product_data = {
        "name": "Test Product",
        "description": "A test product",
        "price": 29.99,
        "stock_quantity": 100
    }
    response = client.post("/products/", json=product_data)
    
    assert response.status_code == 201
    product = response.json()
    assert product["name"] == "Test Product"
    assert product["price"] == 29.99
    assert product["stock_quantity"] == 100


def test_list_products(client: TestClient):
    """Test listing all products."""
    # Create a few products
    for i in range(3):
        client.post("/products/", json={
            "name": f"Product {i}",
            "description": f"Description {i}",
            "price": 10.0 + i,
            "stock_quantity": 50 + i
        })
    
    response = client.get("/products/")
    
    assert response.status_code == 200
    products = response.json()
    assert isinstance(products, list)
    assert len(products) >= 3


def test_get_product_by_id(client: TestClient):
    """Test getting a specific product by ID."""
    # Create a product
    create_response = client.post("/products/", json={
        "name": "Specific Product",
        "description": "For ID test",
        "price": 49.99,
        "stock_quantity": 25
    })
    product_id = create_response.json()["id"]
    
    # Get the product
    response = client.get(f"/products/{product_id}")
    
    assert response.status_code == 200
    product = response.json()
    assert product["id"] == product_id
    assert product["name"] == "Specific Product"


def test_get_product_not_found(client: TestClient):
    """Test getting a non-existent product."""
    response = client.get("/products/99999")
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_product(client: TestClient):
    """Test updating a product."""
    # Create a product
    create_response = client.post("/products/", json={
        "name": "Original Name",
        "description": "Original Description",
        "price": 19.99,
        "stock_quantity": 10
    })
    product_id = create_response.json()["id"]
    
    # Update the product
    update_data = {
        "name": "Updated Name",
        "description": "Updated Description",
        "price": 29.99,
        "stock_quantity": 20
    }
    response = client.put(f"/products/{product_id}", json=update_data)
    
    assert response.status_code == 200
    product = response.json()
    assert product["name"] == "Updated Name"
    assert product["price"] == 29.99
    assert product["stock_quantity"] == 20


def test_update_product_not_found(client: TestClient):
    """Test updating a non-existent product."""
    update_data = {
        "name": "Test",
        "description": "Test",
        "price": 10.0,
        "stock_quantity": 5
    }
    response = client.put("/products/99999", json=update_data)
    
    assert response.status_code == 404


def test_delete_product_success(client: TestClient):
    """Test deleting a product that has not been ordered."""
    # Create a product
    create_response = client.post("/products/", json={
        "name": "Product to Delete",
        "description": "Will be deleted",
        "price": 15.99,
        "stock_quantity": 5
    })
    product_id = create_response.json()["id"]
    
    # Delete the product
    response = client.delete(f"/products/{product_id}")
    
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]
    
    # Verify it's deleted
    get_response = client.get(f"/products/{product_id}")
    assert get_response.status_code == 404


def test_delete_product_with_orders(client: TestClient):
    """Test that products with orders cannot be deleted."""
    # Create a product
    product_response = client.post("/products/", json={
        "name": "Ordered Product",
        "description": "Has orders",
        "price": 25.99,
        "stock_quantity": 100
    })
    product_id = product_response.json()["id"]
    
    # Create an order with this product
    client.post("/orders/", json={
        "items": [{"product_id": product_id, "quantity": 1}]
    })
    
    # Try to delete the product (should fail)
    response = client.delete(f"/products/{product_id}")
    
    assert response.status_code == 400
    assert "Cannot delete product" in response.json()["detail"]


def test_delete_product_not_found(client: TestClient):
    """Test deleting a non-existent product."""
    response = client.delete("/products/99999")
    
    assert response.status_code == 404

