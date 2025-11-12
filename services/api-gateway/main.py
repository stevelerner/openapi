from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import httpx
import os
from datetime import datetime

app = FastAPI(
    title="API Gateway & Catalog",
    description="Central API Gateway providing unified access to all microservices with comprehensive API catalog",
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

# Service registry
SERVICES = {
    "products": {
        "name": "Products API",
        "description": "Product catalog management API",
        "url": os.getenv("PRODUCTS_API_URL", "http://products-api:8000"),
        "openapi_url": "/openapi.json",
        "docs_url": "/docs",
        "version": "1.0.0",
        "status": "unknown"
    },
    "users": {
        "name": "Users API",
        "description": "User management and authentication API",
        "url": os.getenv("USERS_API_URL", "http://users-api:8000"),
        "openapi_url": "/openapi.json",
        "docs_url": "/docs",
        "version": "1.0.0",
        "status": "unknown"
    },
    "orders": {
        "name": "Orders API",
        "description": "Order management and tracking API",
        "url": os.getenv("ORDERS_API_URL", "http://orders-api:8000"),
        "openapi_url": "/openapi.json",
        "docs_url": "/docs",
        "version": "1.0.0",
        "status": "unknown"
    }
}

class ServiceInfo(BaseModel):
    id: str
    name: str
    description: str
    version: str
    status: str
    docs_url: str
    openapi_url: str
    base_url: str

class APICatalog(BaseModel):
    gateway_version: str
    total_services: int
    services: List[ServiceInfo]
    last_updated: str

async def check_service_health(service_id: str, service_config: dict) -> str:
    """Check if a service is healthy"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{service_config['url']}/health")
            if response.status_code == 200:
                return "healthy"
            return "unhealthy"
    except:
        return "unavailable"

async def get_service_openapi(service_url: str) -> dict:
    """Fetch OpenAPI spec from a service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{service_url}/openapi.json")
            if response.status_code == 200:
                return response.json()
            return None
    except:
        return None

@app.get("/", tags=["Root"])
async def root():
    """API Gateway root endpoint"""
    return {
        "service": "API Gateway & Catalog",
        "version": "1.0.0",
        "description": "Central gateway for all microservices",
        "endpoints": {
            "catalog": "/catalog",
            "services": "/services",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health", tags=["Health"])
async def health():
    """Gateway health check"""
    return {
        "status": "healthy",
        "service": "api-gateway",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/catalog", response_model=APICatalog, tags=["Catalog"])
async def get_catalog():
    """
    Get comprehensive API catalog with all available services
    
    This endpoint provides a complete overview of all microservices,
    their status, and links to their documentation.
    """
    services_info = []
    
    for service_id, config in SERVICES.items():
        status = await check_service_health(service_id, config)
        
        # Determine the base URL based on environment
        # For external access, use localhost with mapped ports
        port_map = {"products": 8001, "users": 8002, "orders": 8003}
        external_url = f"http://localhost:{port_map[service_id]}"
        
        services_info.append(ServiceInfo(
            id=service_id,
            name=config["name"],
            description=config["description"],
            version=config["version"],
            status=status,
            docs_url=f"{external_url}/docs",
            openapi_url=f"{external_url}/openapi.json",
            base_url=external_url
        ))
    
    return APICatalog(
        gateway_version="1.0.0",
        total_services=len(services_info),
        services=services_info,
        last_updated=datetime.now().isoformat()
    )

@app.get("/services", tags=["Catalog"])
async def list_services():
    """List all available services"""
    services_list = []
    for service_id, config in SERVICES.items():
        status = await check_service_health(service_id, config)
        services_list.append({
            "id": service_id,
            "name": config["name"],
            "status": status,
            "url": config["url"]
        })
    return services_list

@app.get("/services/{service_id}/health", tags=["Catalog"])
async def get_service_health(service_id: str):
    """Check health of a specific service"""
    if service_id not in SERVICES:
        raise HTTPException(status_code=404, detail="Service not found")
    
    config = SERVICES[service_id]
    status = await check_service_health(service_id, config)
    
    return {
        "service": service_id,
        "name": config["name"],
        "status": status,
        "url": config["url"]
    }

@app.get("/services/{service_id}/openapi", tags=["Catalog"])
async def get_service_openapi_spec(service_id: str):
    """Get OpenAPI specification for a specific service"""
    if service_id not in SERVICES:
        raise HTTPException(status_code=404, detail="Service not found")
    
    config = SERVICES[service_id]
    spec = await get_service_openapi(config["url"])
    
    if spec is None:
        raise HTTPException(status_code=503, detail="Unable to fetch OpenAPI spec from service")
    
    return spec

@app.get("/openapi/combined", tags=["Catalog"])
async def get_combined_openapi():
    """
    Get a combined OpenAPI specification for all services
    
    This merges all service specs into a single unified specification.
    """
    combined_spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Combined API Catalog",
            "description": "Unified OpenAPI specification for all microservices",
            "version": "1.0.0"
        },
        "servers": [
            {"url": "http://localhost:8001", "description": "Products API"},
            {"url": "http://localhost:8002", "description": "Users API"},
            {"url": "http://localhost:8003", "description": "Orders API"}
        ],
        "paths": {},
        "components": {
            "schemas": {}
        }
    }
    
    for service_id, config in SERVICES.items():
        spec = await get_service_openapi(config["url"])
        if spec and "paths" in spec:
            # Add paths with service prefix
            for path, path_item in spec["paths"].items():
                prefixed_path = f"/{service_id}{path}"
                combined_spec["paths"][prefixed_path] = path_item
            
            # Add schemas
            if "components" in spec and "schemas" in spec["components"]:
                for schema_name, schema_def in spec["components"]["schemas"].items():
                    prefixed_name = f"{service_id}_{schema_name}"
                    combined_spec["components"]["schemas"][prefixed_name] = schema_def
    
    return combined_spec

# Proxy endpoints for demonstration
@app.get("/proxy/{service_id}/{path:path}", tags=["Proxy"])
async def proxy_get_request(service_id: str, path: str):
    """Proxy GET requests to backend services"""
    if service_id not in SERVICES:
        raise HTTPException(status_code=404, detail="Service not found")
    
    service_url = SERVICES[service_id]["url"]
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{service_url}/{path}")
            return JSONResponse(content=response.json(), status_code=response.status_code)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unavailable: {str(e)}")

@app.get("/stats", tags=["Statistics"])
async def get_gateway_stats():
    """Get gateway statistics"""
    healthy_count = 0
    unhealthy_count = 0
    
    for service_id, config in SERVICES.items():
        status = await check_service_health(service_id, config)
        if status == "healthy":
            healthy_count += 1
        else:
            unhealthy_count += 1
    
    return {
        "total_services": len(SERVICES),
        "healthy_services": healthy_count,
        "unhealthy_services": unhealthy_count,
        "gateway_uptime": "active",
        "timestamp": datetime.now().isoformat()
    }

