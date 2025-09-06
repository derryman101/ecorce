from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uuid
import os

app = FastAPI(title="Product Service", version="1.0.0")

class Product(BaseModel):
    id: Optional[str] = None
    name: str
    price: float
    description: str
    category: str

class ProductResponse(BaseModel):
    id: str
    name: str
    price: float
    description: str
    category: str

# Mock database - in real app this would connect to PostgreSQL
products_db = [
    Product(id="1", name="Gaming Laptop", price=1299.99, description="High-performance gaming laptop", category="Electronics"),
    Product(id="2", name="Wireless Mouse", price=49.99, description="Ergonomic wireless mouse", category="Electronics"),
    Product(id="3", name="Coffee Mug", price=15.99, description="Ceramic coffee mug", category="Home")
]

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "service": "product-service",
        "database": "connected" if os.getenv("DB_HOST") else "mock"
    }

@app.get("/ready")
async def ready_check():
    return {"status": "ready"}

@app.get("/api/products", response_model=List[ProductResponse])
async def get_products():
    return [ProductResponse(**product.dict()) for product in products_db]

@app.get("/api/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str):
    product = next((p for p in products_db if p.id == product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse(**product.dict())

@app.post("/api/products", response_model=ProductResponse)
async def create_product(product: Product):
    new_product = product.copy()
    new_product.id = str(uuid.uuid4())
    products_db.append(new_product)
    return ProductResponse(**new_product.dict())

@app.get("/api/products/category/{category}", response_model=List[ProductResponse])
async def get_products_by_category(category: str):
    filtered_products = [p for p in products_db if p.category.lower() == category.lower()]
    return [ProductResponse(**product.dict()) for product in filtered_products]

@app.get("/metrics")
async def metrics():
    return "# HELP products_total Total number of products\n# TYPE products_total gauge\nproducts_total " + str(len(products_db))
