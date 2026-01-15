# Logistics Microservice

A production-ready microservice for managing products and orders with inventory tracking, built with Python (FastAPI), PostgreSQL, and React.

## Features

### Backend (Python/FastAPI)

- **RESTful API** with endpoints for products and orders
- **Database Models** using SQLAlchemy ORM with proper relationships
- **Alembic Migrations** for database schema management
- **Transactional Order Processing** with SELECT FOR UPDATE to prevent race conditions
- **Pydantic Schemas** for request/response validation
- **Type Hints** throughout the codebase
- **Proper Error Handling** with appropriate HTTP status codes
- **Separation of Concerns** (Routes → Services → Models)

### Frontend (React)

- **Product Dashboard** with real-time stock display
- **Order Dashboard** with status tracking and color-coded badges
- **Create Orders** with multiple items
- **Ship Orders** (Pending → Shipped)
- **Cancel Orders** with automatic stock restoration

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 18+ (for frontend development)

## Quick Start

### Run with Docker

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd "Inventory MS"
   ```

2. **Start the application**

   ```bash
   docker-compose up --build
   ```

3. **Access the services**
   - API: <http://localhost:8000>
   - API Documentation: <http://localhost:8000/docs>
   - Frontend: <http://localhost:3000> (if running separately)

   The database migrations will run automatically on startup.

4. **Seed the database with test data**

   ```bash
   docker-compose exec api python seed_database.py
   ```

   This creates:
   - 10 sample products (Laptops, Monitors, Accessories, etc.)
   - 6 sample orders with various statuses (Pending, Shipped, Delivered, Cancelled)
   - Demonstrates stock reduction, order relationships, and status workflows

## API Endpoints

### Products

| Method | Endpoint         | Description                                |
|--------|------------------|--------------------------------------------|
| POST   | `/products/`     | Create a new product with initial stock    |
| GET    | `/products/`     | List all products (with pagination)        |

### Orders

| Method | Endpoint                     | Description                                           |
|--------|------------------------------|-------------------------------------------------------|
| POST   | `/orders/`                   | Create a new order (checks stock, reduces inventory)  |
| GET    | `/orders/{order_id}`         | Get order details with items                          |
| PATCH  | `/orders/{order_id}/status`  | Update order status                                   |

## Running Tests

### Backend Tests (pytest)

```bash
# Using Docker
docker-compose exec api pytest

# Or locally
cd backend
pip install -r requirements.txt
pytest
```

The test suite includes:

- Successful order creation with stock reduction
- Insufficient stock error handling
- Product not found error handling
- Order retrieval
- Order status updates
- Invalid status transition validation

## Database Schema

### Products Table

- `id` (Primary Key)
- `name` (String, indexed)
- `description` (Text, nullable)
- `price` (Float)
- `stock_quantity` (Integer)

### Orders Table

- `id` (Primary Key)
- `status` (String: Pending, Shipped, Delivered, Cancelled)
- `created_at` (DateTime)

### OrderItems Table

- `id` (Primary Key)
- `order_id` (Foreign Key → orders.id, CASCADE)
- `product_id` (Foreign Key → products.id)
- `quantity_ordered` (Integer)
- `price_at_order` (Float) - Maintains historical pricing

## Architecture & Design Decisions

### 1. Separation of Concerns

The application follows a clean layered architecture:

- **Routes** (`app/routes/`): Handle HTTP requests/responses, parameter validation
- **Services** (`app/services/`): Business logic, database operations, transaction management
- **Models** (`app/models/`): SQLAlchemy ORM models defining database schema
- **Schemas** (`app/schemas/`): Pydantic validation schemas for request/response

### 2. Concurrency Control - SELECT FOR UPDATE

**Decision**: Used PostgreSQL's `SELECT FOR UPDATE` row-level locking in order creation.

**Implementation**:

```python
product = db.query(Product).filter(
    Product.id == item.product_id
).with_for_update().first()
```

**Why**: Prevents race conditions when multiple users order the same product simultaneously. Without this, two concurrent orders could both read `stock_quantity=10`, both pass validation, and both reduce stock, resulting in negative inventory.

**Trade-off**: Slightly reduced throughput under high concurrency, but ensures data integrity. For this inventory system, correctness is more important than maximum speed.

**Alternative Considered**: Optimistic locking with version numbers - rejected because it would require retry logic and could frustrate users with "order failed, try again" messages.

### 3. Transactional Integrity

**Decision**: All order operations wrapped in database transactions with explicit rollback on errors.

**Why**: Ensures atomicity - either the entire order succeeds (all items added, all stock reduced) or nothing happens. Prevents partial orders or inconsistent stock levels.

**Implementation**: Using SQLAlchemy's session management with try-except-rollback pattern.

### 4. Historical Price Tracking

**Decision**: Store `price_at_order` in `OrderItem` table instead of referencing current product price.

**Why**: Product prices change over time. Orders must reflect the price at the time of purchase for accurate financial records and customer transparency.

**Trade-off**: Slight data duplication, but essential for business requirements.

### 5. Foreign Key Relationships with Cascade

**Decision**:

- `OrderItem.order_id` → `CASCADE DELETE` (when order deleted, items deleted)
- `OrderItem.product_id` → `NO CASCADE` (cannot delete products that have been ordered)

**Why**: Maintains referential integrity while preserving historical order data. Products are part of business records and shouldn't be deletable if ordered.

### 6. Status Transition Validation

**Decision**: Implemented business rules for order status changes:

- Cannot ship/deliver a cancelled order
- Cannot modify a delivered order
- Cancelling an order restores stock

**Why**: Enforces business logic at the service layer, preventing invalid state transitions that could cause operational issues.

### 7. Error Handling Strategy

- **400 Bad Request**: Insufficient stock, invalid data, business rule violations
- **404 Not Found**: Product/order doesn't exist
- **422 Unprocessable Entity**: Pydantic validation failures (automatic)
- **500 Internal Server Error**: Unexpected errors (with rollback)

**Why**: Standard HTTP status codes make the API predictable and easy to integrate with.

### 8. Pagination Implementation

**Decision**: Query parameter-based pagination (`skip` and `limit`) instead of cursor-based.

**Why**: Simpler to implement and sufficient for the current scale. Cursor-based pagination would be better for very large datasets but adds complexity.

**Trade-off**: Offset-based pagination can be slower on large datasets and has consistency issues if data changes between requests. Acceptable for this use case.

## Trade-offs Due to Time Constraints

### What Was Implemented

- Core CRUD operations for products and orders
- Transactional stock management with race condition prevention
- Comprehensive validation and error handling
- Full test suite with pytest
- Clean architecture with separation of concerns
- Database migrations with Alembic
- Bonus: React frontend with full functionality
- Bonus: Pagination support

### What Would Be Added With More Time

1. **Authentication & Authorization**
   - Currently no auth - any user can create/modify orders
   - Would add JWT-based authentication
   - Role-based access control (admin vs customer)

2. **Advanced Pagination**
   - Cursor-based pagination for better performance
   - Return metadata (total count, page info, next/prev links)
   - Filtering and sorting options

3. **Comprehensive Logging**
   - Structured logging with correlation IDs
   - Log all order state changes for audit trail
   - Performance monitoring and slow query detection

4. **Caching Layer**
   - Redis for frequently accessed product data
   - Cache invalidation strategy
   - Would significantly improve read performance

5. **Order Listing Endpoint**
   - GET /orders/ with filtering (by status, date range, customer)
   - Currently only GET /orders/{id} exists
   - Would add pagination and search

6. **Inventory Alerts**
   - Notifications when stock falls below threshold
   - Automatic reorder suggestions
   - Low stock warnings in UI

7. **Soft Deletes**
   - Archive instead of hard delete
   - Maintain complete audit trail
   - Ability to restore deleted records

8. **API Versioning**
   - Support multiple API versions (/v1/, /v2/)
   - Graceful deprecation strategy
   - Backward compatibility

9. **Enhanced Testing**
   - Integration tests with real database
   - Load testing for concurrency scenarios
   - End-to-end tests for critical flows

10. **Monitoring & Observability**
    - Prometheus metrics
    - Health check endpoints
    - Distributed tracing
    - Error tracking (Sentry)

### Concurrency Handling Decision

**Chosen Approach**: Database-level pessimistic locking (SELECT FOR UPDATE)

**Why This Approach**:

- Guarantees correctness - impossible to oversell inventory
- Simple to implement and reason about
- Supported natively by PostgreSQL
- No application-level retry logic needed

**Alternative Approaches Considered**:

1. **Optimistic Locking (Version Numbers)**
   - Requires retry logic in application
   - Poor user experience under high contention
   - Better throughput in low-contention scenarios

2. **Application-Level Locking (Redis)**
   - Adds external dependency
   - More complex failure scenarios
   - Could work across multiple databases

3. **Queue-Based Processing**
   - Significantly more complex architecture
   - Eventual consistency issues
   - Best for very high throughput

**Conclusion**: For an inventory management system where correctness is paramount and order volume is moderate, pessimistic locking is the right choice. The slight performance trade-off is acceptable for the guarantee of data integrity.

## Local Development

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env

# Run migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```
