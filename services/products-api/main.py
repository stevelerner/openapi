from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI(
    title="Products API",
    description="A comprehensive API for managing product catalog with categories, pricing, and inventory",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique product identifier")
    name: str = Field(..., description="Product name", example="Wireless Headphones")
    description: str = Field(..., description="Product description", example="High-quality wireless headphones with noise cancellation")
    price: float = Field(..., gt=0, description="Product price", example=99.99)
    category: str = Field(..., description="Product category", example="Electronics")
    stock: int = Field(..., ge=0, description="Available stock quantity", example=50)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Creation timestamp")

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=1000)
    price: float = Field(..., gt=0)
    category: str = Field(..., min_length=1, max_length=100)
    stock: int = Field(..., ge=0)

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1, max_length=1000)
    price: Optional[float] = Field(None, gt=0)
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    stock: Optional[int] = Field(None, ge=0)

# In-memory database
products_db = {
    "1": Product(
        id="1",
        name="Wireless Headphones",
        description="Premium wireless headphones with active noise cancellation",
        price=199.99,
        category="Electronics",
        stock=45
    ),
    "2": Product(
        id="2",
        name="Smart Watch",
        description="Fitness tracker with heart rate monitor and GPS",
        price=299.99,
        category="Electronics",
        stock=30
    ),
    "3": Product(
        id="3",
        name="Laptop Stand",
        description="Ergonomic aluminum laptop stand",
        price=49.99,
        category="Accessories",
        stock=100
    ),
    "4": Product(
        id="4",
        name="USB-C Hub",
        description="7-in-1 USB-C hub with HDMI and ethernet",
        price=69.99,
        category="Accessories",
        stock=75
    ),
}

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Products API",
        "version": "1.0.0",
        "description": "Product catalog management API",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }

@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "products-api"}

@app.get("/products", response_model=List[Product], tags=["Products"])
async def list_products(
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
):
    """
    Get all products with optional filters
    
    - **category**: Filter by product category
    - **min_price**: Minimum price filter
    - **max_price**: Maximum price filter
    """
    products = list(products_db.values())
    
    if category:
        products = [p for p in products if p.category.lower() == category.lower()]
    if min_price is not None:
        products = [p for p in products if p.price >= min_price]
    if max_price is not None:
        products = [p for p in products if p.price <= max_price]
    
    return products

@app.get("/products/{product_id}", response_model=Product, tags=["Products"])
async def get_product(product_id: str):
    """Get a specific product by ID"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    return products_db[product_id]

@app.post("/products", response_model=Product, status_code=201, tags=["Products"])
async def create_product(product: ProductCreate):
    """Create a new product"""
    new_product = Product(**product.dict())
    products_db[new_product.id] = new_product
    return new_product

@app.put("/products/{product_id}", response_model=Product, tags=["Products"])
async def update_product(product_id: str, product: ProductUpdate):
    """Update an existing product"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    existing_product = products_db[product_id]
    update_data = product.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(existing_product, field, value)
    
    return existing_product

@app.delete("/products/{product_id}", status_code=204, tags=["Products"])
async def delete_product(product_id: str):
    """Delete a product"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    del products_db[product_id]
    return None

@app.get("/categories", response_model=List[str], tags=["Products"])
async def list_categories():
    """Get all unique product categories"""
    categories = set(p.category for p in products_db.values())
    return sorted(list(categories))

@app.get("/products/category/{category}", response_model=List[Product], tags=["Products"])
async def get_products_by_category(category: str):
    """Get all products in a specific category"""
    products = [p for p in products_db.values() if p.category.lower() == category.lower()]
    if not products:
        raise HTTPException(status_code=404, detail="No products found in this category")
    return products

