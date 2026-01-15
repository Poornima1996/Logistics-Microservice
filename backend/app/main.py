from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import products, orders

app = FastAPI(
    title="Logistics Microservice API",
    description="A microservice for managing products and orders with inventory tracking",
    version="1.0.0"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(products.router)
app.include_router(orders.router)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Logistics Microservice API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

