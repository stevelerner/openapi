# Implementation Guide

## Getting Started

This guide walks through the implementation details of the OpenAPI Demo Platform.

## Prerequisites

- Docker Desktop for Mac (4.0+)
- Basic understanding of Python and FastAPI
- Familiarity with REST APIs
- Command line proficiency

## Project Structure

```
openapi/
├── docker-compose.yml          # Service orchestration
├── services/                   # Microservices
│   ├── products-api/
│   │   ├── main.py            # Products API implementation
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── users-api/
│   │   ├── main.py            # Users API implementation
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── orders-api/
│   │   ├── main.py            # Orders API implementation
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── api-gateway/
│       ├── main.py            # Gateway implementation
│       ├── Dockerfile
│       └── requirements.txt
├── web-ui/                    # Frontend
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   ├── nginx.conf
│   └── Dockerfile
├── start.sh                   # Startup script
├── stop.sh                    # Shutdown script
├── status.sh                  # Status check script
├── test-apis.sh              # Test script
└── cleanup.sh                 # Cleanup script
```

## Building a Service

### Step 1: Create Service Structure

```bash
mkdir -p services/my-api
cd services/my-api
```

### Step 2: Create requirements.txt

```txt
fastapi==0.109.0
uvicorn==0.27.0
pydantic==2.5.3
```

### Step 3: Create Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Step 4: Implement API (main.py)

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid

app = FastAPI(
    title="My API",
    description="API description",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define models
class Item(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(..., description="Item name")
    value: float = Field(..., gt=0, description="Item value")

# In-memory storage
items_db = {}

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    return {
        "service": "My API",
        "version": "1.0.0",
        "docs": "/docs"
    }

# Health check
@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "service": "my-api"}

# CRUD endpoints
@app.get("/items", response_model=List[Item], tags=["Items"])
async def list_items():
    """Get all items"""
    return list(items_db.values())

@app.get("/items/{item_id}", response_model=Item, tags=["Items"])
async def get_item(item_id: str):
    """Get specific item"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]

@app.post("/items", response_model=Item, status_code=201, tags=["Items"])
async def create_item(item: Item):
    """Create new item"""
    items_db[item.id] = item
    return item

@app.put("/items/{item_id}", response_model=Item, tags=["Items"])
async def update_item(item_id: str, item: Item):
    """Update existing item"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    items_db[item_id] = item
    return item

@app.delete("/items/{item_id}", status_code=204, tags=["Items"])
async def delete_item(item_id: str):
    """Delete item"""
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
    return None
```

### Step 5: Add to docker-compose.yml

```yaml
  my-api:
    build:
      context: ./services/my-api
    container_name: my-api
    ports:
      - "8004:8000"
    environment:
      - SERVICE_NAME=My API
      - SERVICE_VERSION=1.0.0
    networks:
      - api-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 10s
      timeout: 5s
      retries: 5
```

### Step 6: Register in API Gateway

Edit `services/api-gateway/main.py`:

```python
SERVICES = {
    # ... existing services ...
    "my-api": {
        "name": "My API",
        "description": "My custom API",
        "url": os.getenv("MY_API_URL", "http://my-api:8000"),
        "openapi_url": "/openapi.json",
        "docs_url": "/docs",
        "version": "1.0.0",
        "status": "unknown"
    }
}
```

Update environment in docker-compose.yml:

```yaml
  api-gateway:
    # ...
    environment:
      - MY_API_URL=http://my-api:8000
```

## FastAPI Key Concepts

### Pydantic Models

Pydantic provides automatic validation:

```python
from pydantic import BaseModel, Field, validator

class Product(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    price: float = Field(..., gt=0, le=1000000)
    stock: int = Field(..., ge=0)
    
    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v
```

### Path Parameters

```python
@app.get("/items/{item_id}")
async def get_item(item_id: str):
    # item_id automatically extracted from URL
    pass
```

### Query Parameters

```python
@app.get("/items")
async def list_items(
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    limit: int = 10
):
    # category, min_price, limit from query string
    pass
```

### Request Body

```python
@app.post("/items")
async def create_item(item: Item):
    # item automatically parsed and validated from JSON body
    pass
```

### Response Models

```python
@app.get("/items", response_model=List[Item])
async def list_items():
    # Return type automatically serialized to JSON
    return items_list
```

### Exception Handling

```python
from fastapi import HTTPException

@app.get("/items/{item_id}")
async def get_item(item_id: str):
    if item_id not in db:
        raise HTTPException(
            status_code=404,
            detail="Item not found"
        )
    return db[item_id]
```

### Dependency Injection

```python
from fastapi import Depends

def get_current_user(token: str):
    # Validate token, return user
    return user

@app.get("/profile")
async def get_profile(user = Depends(get_current_user)):
    # user automatically injected
    return user
```

## OpenAPI Customization

### Endpoint Documentation

```python
@app.get(
    "/products",
    summary="List products",
    description="Get all products with optional filtering",
    response_description="List of products",
    tags=["Products"]
)
async def list_products():
    """
    Retrieve products from catalog.
    
    - **category**: Filter by category
    - **min_price**: Minimum price threshold
    """
    pass
```

### Custom Responses

```python
from fastapi import Response
from fastapi.responses import JSONResponse

@app.get("/items/{item_id}")
async def get_item(item_id: str):
    if item_id not in db:
        return JSONResponse(
            status_code=404,
            content={"error": "Not found"}
        )
    return db[item_id]
```

### Response Models with Status Codes

```python
@app.post(
    "/items",
    response_model=Item,
    status_code=201,
    responses={
        201: {"description": "Item created successfully"},
        400: {"description": "Invalid input"},
        409: {"description": "Item already exists"}
    }
)
async def create_item(item: Item):
    pass
```

## Docker Compose Tips

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f products-api

# Last 100 lines
docker-compose logs --tail=100 products-api
```

### Restart Services

```bash
# Restart one service
docker-compose restart products-api

# Restart all
docker-compose restart
```

### Rebuild Service

```bash
# Rebuild and restart one service
docker-compose up -d --build products-api

# Rebuild all
docker-compose up -d --build
```

### Execute Commands in Container

```bash
# Open shell
docker-compose exec products-api /bin/bash

# Run command
docker-compose exec products-api python -c "print('hello')"
```

### Scale Services

```bash
# Not configured in current setup, but possible:
docker-compose up -d --scale products-api=3
```

## Testing

### Manual Testing with Swagger UI

1. Navigate to http://localhost:8001/docs
2. Click on an endpoint
3. Click "Try it out"
4. Fill in parameters
5. Click "Execute"
6. View response

### Automated Testing with curl

```bash
# GET request
curl http://localhost:8001/products

# POST request
curl -X POST http://localhost:8001/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","description":"Test","price":99.99,"category":"Test","stock":10}'

# PUT request
curl -X PUT http://localhost:8001/products/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Updated","description":"Updated","price":199.99,"category":"Test","stock":20}'

# DELETE request
curl -X DELETE http://localhost:8001/products/1
```

### Testing with httpie

```bash
# Install httpie
pip install httpie

# GET
http localhost:8001/products

# POST
http POST localhost:8001/products name="Test" description="Test" price:=99.99 category="Test" stock:=10
```

### Python Testing

```python
import requests

# Test endpoint
response = requests.get("http://localhost:8001/products")
assert response.status_code == 200
data = response.json()
assert isinstance(data, list)
```

## Performance Optimization

### Async Operations

```python
import httpx

@app.get("/combined")
async def get_combined_data():
    async with httpx.AsyncClient() as client:
        # Run requests in parallel
        products_task = client.get("http://products-api:8000/products")
        users_task = client.get("http://users-api:8000/users")
        
        products_response = await products_task
        users_response = await users_task
        
    return {
        "products": products_response.json(),
        "users": users_response.json()
    }
```

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_expensive_data(key: str):
    # Expensive computation
    return result

@app.get("/data/{key}")
async def get_data(key: str):
    return get_expensive_data(key)
```

### Background Tasks

```python
from fastapi import BackgroundTasks

def send_email(email: str, message: str):
    # Send email asynchronously
    pass

@app.post("/register")
async def register(email: str, background_tasks: BackgroundTasks):
    # Add task to background
    background_tasks.add_task(send_email, email, "Welcome!")
    return {"message": "User registered"}
```

## Debugging

### Enable Debug Mode

Edit service's main.py:

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True, log_level="debug")
```

### Add Logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@app.get("/items")
async def list_items():
    logger.debug("Listing items")
    items = list(items_db.values())
    logger.info(f"Found {len(items)} items")
    return items
```

### Print Debugging

```python
@app.post("/items")
async def create_item(item: Item):
    print(f"Creating item: {item}")
    print(f"Current DB size: {len(items_db)}")
    items_db[item.id] = item
    return item
```

## Common Patterns

### Pagination

```python
@app.get("/items")
async def list_items(skip: int = 0, limit: int = 10):
    items = list(items_db.values())
    return items[skip : skip + limit]
```

### Filtering

```python
@app.get("/products")
async def list_products(
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
):
    products = list(products_db.values())
    
    if category:
        products = [p for p in products if p.category == category]
    if min_price:
        products = [p for p in products if p.price >= min_price]
    if max_price:
        products = [p for p in products if p.price <= max_price]
    
    return products
```

### Sorting

```python
@app.get("/products")
async def list_products(sort_by: Optional[str] = "name"):
    products = list(products_db.values())
    
    if sort_by == "price":
        products.sort(key=lambda x: x.price)
    elif sort_by == "name":
        products.sort(key=lambda x: x.name)
    
    return products
```

## Best Practices

1. **Use Type Hints**: Enable better IDE support and documentation
2. **Validate Input**: Use Pydantic models for all inputs
3. **Document Endpoints**: Add descriptions and examples
4. **Handle Errors**: Return appropriate status codes
5. **Use Tags**: Organize endpoints in Swagger UI
6. **Enable CORS**: For web client access
7. **Health Checks**: Always include health endpoints
8. **Logging**: Add logging for debugging
9. **Testing**: Write tests for critical paths
10. **Security**: Validate and sanitize all inputs

## Next Steps

1. Review ARCHITECTURE.md for system design details
2. Explore existing services in `services/` directory
3. Try modifying an endpoint
4. Add a new endpoint to existing service
5. Create a new service
6. Implement database persistence
7. Add authentication
8. Implement service-to-service communication

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [OpenAPI Specification](https://spec.openapis.org/oas/v3.0.0)
- [Docker Compose Documentation](https://docs.docker.com/compose/)

