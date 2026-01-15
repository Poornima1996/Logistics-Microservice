import { useState, useEffect } from 'react'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

function App() {
  const [products, setProducts] = useState([])
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showProductForm, setShowProductForm] = useState(false)
  const [showOrderForm, setShowOrderForm] = useState(false)
  const [newProduct, setNewProduct] = useState({
    name: '',
    description: '',
    price: '',
    stock_quantity: ''
  })
  const [newOrder, setNewOrder] = useState({
    items: [{ product_id: '', quantity: '' }]
  })

  // Fetch products
  const fetchProducts = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/products`)
      setProducts(response.data)
    } catch (err) {
      setError('Failed to fetch products')
      console.error(err)
    }
  }

  // Fetch orders
  const fetchOrders = async () => {
    try {
      // Fetch all orders from the list endpoint
      const response = await axios.get(`${API_BASE_URL}/orders/`)
      setOrders(response.data)
    } catch (err) {
      // If no orders exist, just show empty
      setOrders([])
      console.log('No orders found')
    }
  }

  // Create a new product
  const handleCreateProduct = async (e) => {
    e.preventDefault()
    try {
      // Check if product with same name already exists
      const existingProduct = products.find(
        p => p.name.toLowerCase().trim() === newProduct.name.toLowerCase().trim()
      );

      if (existingProduct) {
        // Product exists - UPDATE it
        const newStockQuantity = parseInt(newProduct.stock_quantity);
        const updatedStock = existingProduct.stock_quantity + newStockQuantity;

        const confirmUpdate = window.confirm(
          `Product "${existingProduct.name}" already exists!\n\n` +
          `Current values:\n` +
          `- Description: ${existingProduct.description}\n` +
          `- Price: $${existingProduct.price}\n` +
          `- Stock: ${existingProduct.stock_quantity}\n\n` +
          `New values:\n` +
          `- Description: ${newProduct.description}\n` +
          `- Price: $${newProduct.price}\n` +
          `- Stock to ADD: +${newStockQuantity}\n` +
          `- New Total Stock: ${updatedStock}\n\n` +
          `Do you want to UPDATE the existing product?`
        );

        if (!confirmUpdate) {
          return;
        }

        // Update existing product with ADDED stock
        const response = await axios.put(`${API_BASE_URL}/products/${existingProduct.id}`, {
          name: newProduct.name,
          description: newProduct.description,
          price: parseFloat(newProduct.price),
          stock_quantity: updatedStock
        });

        alert(`✅ Product "${response.data.name}" UPDATED successfully!\n\n` +
              `Updated values:\n` +
              `- Description: ${response.data.description}\n` +
              `- Price: $${response.data.price}\n` +
              `- Previous Stock: ${existingProduct.stock_quantity}\n` +
              `- Added Stock: +${newStockQuantity}\n` +
              `- New Total Stock: ${response.data.stock_quantity}`);
      } else {
        // Product doesn't exist - CREATE new
        const response = await axios.post(`${API_BASE_URL}/products/`, {
          name: newProduct.name,
          description: newProduct.description,
          price: parseFloat(newProduct.price),
          stock_quantity: parseInt(newProduct.stock_quantity)
        });

        alert(`✅ NEW Product "${response.data.name}" created successfully!\n\n` +
              `Details:\n` +
              `- Description: ${response.data.description}\n` +
              `- Price: $${response.data.price}\n` +
              `- Stock: ${response.data.stock_quantity}`);
      }

      setNewProduct({ name: '', description: '', price: '', stock_quantity: '' })
      setShowProductForm(false)
      fetchProducts()
    } catch (err) {
      alert(`❌ Failed to save product: ${err.response?.data?.detail || err.message}`)
    }
  }

  // Delete a product
  const handleDeleteProduct = async (productId, productName) => {
    if (!window.confirm(`Are you sure you want to delete "${productName}"?`)) {
      return
    }

    try {
      await axios.delete(`${API_BASE_URL}/products/${productId}`)
      alert(`Product "${productName}" deleted successfully!`)
      fetchProducts()
    } catch (err) {
      alert(`Failed to delete product: ${err.response?.data?.detail || err.message}`)
    }
  }

  // Create a new order
  const handleCreateOrder = async (e) => {
    e.preventDefault()
    try {
      const orderData = {
        items: newOrder.items.map(item => ({
          product_id: parseInt(item.product_id),
          quantity: parseInt(item.quantity)
        }))
      }
      const response = await axios.post(`${API_BASE_URL}/orders/`, orderData)
      alert(`Order #${response.data.id} created successfully!`)
      setNewOrder({ items: [{ product_id: '', quantity: '' }] })
      setShowOrderForm(false)
      fetchOrders()
      fetchProducts() // Refresh to show updated stock
    } catch (err) {
      alert(`Failed to create order: ${err.response?.data?.detail || err.message}`)
    }
  }

  // Ship an order
  const handleShipOrder = async (orderId) => {
    try {
      await axios.patch(`${API_BASE_URL}/orders/${orderId}/status`, {
        status: 'Shipped'
      })
      // Refresh orders after shipping
      fetchOrders()
      alert('Order shipped successfully!')
    } catch (err) {
      alert(`Failed to ship order: ${err.response?.data?.detail || err.message}`)
    }
  }

  // Mark order as delivered
  const handleDeliverOrder = async (orderId) => {
    try {
      await axios.patch(`${API_BASE_URL}/orders/${orderId}/status`, {
        status: 'Delivered'
      })
      // Refresh orders after delivery
      fetchOrders()
      alert('Order marked as delivered successfully!')
    } catch (err) {
      alert(`Failed to mark order as delivered: ${err.response?.data?.detail || err.message}`)
    }
  }

  // Cancel order
  const handleCancelOrder = async (orderId) => {
    if (!window.confirm('Are you sure you want to cancel this order?')) {
      return
    }

    try {
      await axios.patch(`${API_BASE_URL}/orders/${orderId}/status`, {
        status: 'Cancelled'
      })
      // Refresh orders after cancelling
      fetchOrders()
      fetchProducts() // Refresh to show restored stock
      alert('Order cancelled successfully! Stock has been restored.')
    } catch (err) {
      alert(`Failed to cancel order: ${err.response?.data?.detail || err.message}`)
    }
  }

  // Add order item
  const addOrderItem = () => {
    setNewOrder({
      ...newOrder,
      items: [...newOrder.items, { product_id: '', quantity: '' }]
    })
  }

  // Update order item
  const updateOrderItem = (index, field, value) => {
    const updatedItems = [...newOrder.items]
    updatedItems[index][field] = value
    setNewOrder({ ...newOrder, items: updatedItems })
  }

  useEffect(() => {
    const loadData = async () => {
      setLoading(true)
      await Promise.all([fetchProducts(), fetchOrders()])
      setLoading(false)
    }
    loadData()
  }, [])

  if (loading) {
    return <div className="loading">Loading...</div>
  }

  return (
    <div className="container">
      <h1>Logistics Microservice Dashboard</h1>

      {error && <div className="error">{error}</div>}

      <section>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
          <h2 style={{ margin: 0 }}>Product List</h2>
          <button onClick={() => setShowProductForm(!showProductForm)}>
            {showProductForm ? 'Cancel' : '+ Add New Product'}
          </button>
        </div>

        {showProductForm && (
          <form onSubmit={handleCreateProduct} style={{
            background: 'white',
            padding: '20px',
            marginBottom: '20px',
            borderRadius: '4px',
            boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
          }}>
            <h3>Create New Product</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px' }}>
              <div>
                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>Name *</label>
                <input
                  type="text"
                  required
                  value={newProduct.name}
                  onChange={(e) => setNewProduct({ ...newProduct, name: e.target.value })}
                  style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                />
              </div>
              <div>
                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>Price *</label>
                <input
                  type="number"
                  step="0.01"
                  required
                  value={newProduct.price}
                  onChange={(e) => setNewProduct({ ...newProduct, price: e.target.value })}
                  style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                />
              </div>
              <div>
                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>Description</label>
                <input
                  type="text"
                  value={newProduct.description}
                  onChange={(e) => setNewProduct({ ...newProduct, description: e.target.value })}
                  style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                />
              </div>
              <div>
                <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>Stock Quantity *</label>
                <input
                  type="number"
                  required
                  value={newProduct.stock_quantity}
                  onChange={(e) => setNewProduct({ ...newProduct, stock_quantity: e.target.value })}
                  style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                />
              </div>
            </div>
            <button type="submit" style={{ marginTop: '15px' }}>Create Product</button>
          </form>
        )}

        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Description</th>
              <th>Price</th>
              <th>Stock Quantity</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {products.length === 0 ? (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center' }}>
                  No products available
                </td>
              </tr>
            ) : (
              products.map((product) => (
                <tr key={product.id}>
                  <td>{product.id}</td>
                  <td>{product.name}</td>
                  <td>{product.description || 'N/A'}</td>
                  <td>${product.price.toFixed(2)}</td>
                  <td>
                    <span style={{
                      color: product.stock_quantity === 0 ? '#dc3545' : product.stock_quantity < 10 ? '#ffc107' : '#28a745',
                      fontWeight: 'bold'
                    }}>
                      {product.stock_quantity}
                    </span>
                  </td>
                  <td>
                    <button
                      onClick={() => handleDeleteProduct(product.id, product.name)}
                      style={{
                        backgroundColor: '#dc3545',
                        color: 'white',
                        padding: '6px 12px',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: 'pointer'
                      }}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </section>

      <section>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
          <h2 style={{ margin: 0 }}>Order Dashboard</h2>
          <button onClick={() => setShowOrderForm(!showOrderForm)}>
            {showOrderForm ? 'Cancel' : '+ Create New Order'}
          </button>
        </div>

        {showOrderForm && (
          <form onSubmit={handleCreateOrder} style={{
            background: 'white',
            padding: '20px',
            marginBottom: '20px',
            borderRadius: '4px',
            boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
          }}>
            <h3>Create New Order</h3>
            {newOrder.items.map((item, index) => (
              <div key={index} style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '15px', marginBottom: '15px' }}>
                <div>
                  <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>Product ID *</label>
                  <input
                    type="number"
                    required
                    value={item.product_id}
                    onChange={(e) => updateOrderItem(index, 'product_id', e.target.value)}
                    style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                    placeholder="Enter product ID"
                  />
                </div>
                <div>
                  <label style={{ display: 'block', marginBottom: '5px', fontWeight: 'bold' }}>Quantity *</label>
                  <input
                    type="number"
                    required
                    min="1"
                    value={item.quantity}
                    onChange={(e) => updateOrderItem(index, 'quantity', e.target.value)}
                    style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                    placeholder="Quantity"
                  />
                </div>
              </div>
            ))}
            <div style={{ display: 'flex', gap: '10px' }}>
              <button type="button" onClick={addOrderItem} style={{ background: '#2196F3' }}>
                + Add Another Item
              </button>
              <button type="submit">Create Order</button>
            </div>
          </form>
        )}

        <table>
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Status</th>
              <th>Created At</th>
              <th>Items</th>
              <th>Count</th>
              <th>Amount</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {orders.length === 0 ? (
              <tr>
                <td colSpan="7" style={{ textAlign: 'center' }}>
                  No orders available
                </td>
              </tr>
            ) : (
              orders.map((order) => {
                // Helper function to get product name by ID
                const getProductName = (productId) => {
                  const product = products.find(p => p.id === productId);
                  return product ? product.name : `Product #${productId}`;
                };

                // Calculate total amount for the order
                const totalAmount = order.items.reduce((sum, item) => {
                  return sum + (item.quantity_ordered * item.price_at_order);
                }, 0);

                return (
                  <tr key={order.id}>
                    <td>{order.id}</td>
                    <td>
                      <span className={`status-badge status-${order.status.toLowerCase()}`}>
                        {order.status}
                      </span>
                    </td>
                    <td>{new Date(order.created_at).toLocaleString()}</td>
                    <td>
                      <div style={{ fontSize: '0.9em' }}>
                        {order.items.map((item, idx) => (
                          <div key={idx} style={{ marginBottom: '4px' }}>
                            <strong>{getProductName(item.product_id)}</strong>: {item.quantity_ordered}
                          </div>
                        ))}
                      </div>
                    </td>
                    <td>
                      <div style={{ fontWeight: 'bold', textAlign: 'center' }}>
                        {order.items.length} item(s)
                      </div>
                    </td>
                    <td>
                      <div style={{ fontWeight: 'bold', textAlign: 'right' }}>
                        ${totalAmount.toFixed(2)}
                      </div>
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', justifyContent: 'flex-start' }}>
                        <button
                          onClick={() => handleShipOrder(order.id)}
                          disabled={order.status !== 'Pending'}
                          style={{
                            backgroundColor: order.status !== 'Pending' ? '#ccc' : '#28a745',
                            color: 'white',
                            cursor: order.status !== 'Pending' ? 'not-allowed' : 'pointer',
                            padding: '8px 12px'
                          }}
                        >
                          Ship Order
                        </button>
                        <button
                          onClick={() => handleCancelOrder(order.id)}
                          disabled={order.status === 'Delivered' || order.status === 'Cancelled'}
                          style={{
                            backgroundColor: order.status === 'Delivered' || order.status === 'Cancelled' ? '#ccc' : '#ffc107',
                            color: order.status === 'Delivered' || order.status === 'Cancelled' ? 'white' : '#000',
                            cursor: order.status === 'Delivered' || order.status === 'Cancelled' ? 'not-allowed' : 'pointer',
                            padding: '8px 12px'
                          }}
                        >
                          Cancel
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </section>
    </div>
  )
}

export default App

