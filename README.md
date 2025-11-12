# OpenAPI Demo Platform

A comprehensive reference implementation of OpenAPI best practices featuring multiple microservices, API catalog, interactive documentation, and live testing capabilities. Demonstrates modern API development with FastAPI, Docker, and microservices architecture.

![Platform Status](https://img.shields.io/badge/status-ready-brightgreen)
![Docker](https://img.shields.io/badge/docker-required-blue)
![FastAPI](https://img.shields.io/badge/fastapi-0.109.0-green)
![OpenAPI](https://img.shields.io/badge/openapi-3.0-orange)

## Overview

This project demonstrates:
- **Multiple RESTful APIs** built with FastAPI
- **OpenAPI 3.0 Specifications** for all services
- **API Gateway & Catalog** for unified service discovery
- **Interactive Documentation** using Swagger UI
- **Modern Web UI** for API browsing and testing
- **Microservices Architecture** with Docker
- **Health Checks & Monitoring** across all services

## Architecture

The platform consists of 5 containerized services:

```
┌─────────────────────────────────────────────────┐
│              Web UI (Port 3000)                 │
│        React-style vanilla JS interface         │
└────────────┬────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────┐
│          API Gateway (Port 8000)                │
│     Service Discovery & Catalog                 │
└────────┬──────────┬──────────┬──────────────────┘
         │          │          │
    ┌────▼───┐ ┌───▼────┐ ┌──▼──────┐
    │Products│ │ Users  │ │ Orders  │
    │  API   │ │  API   │ │   API   │
    │ :8001  │ │ :8002  │ │  :8003  │
    └────────┘ └────────┘ └─────────┘
```

### Services

#### 1. Products API (Port 8001)
- Product catalog management
- Categories and inventory tracking
- Filtering and search capabilities
- Full CRUD operations

#### 2. Users API (Port 8002)
- User account management
- Authentication endpoints
- Role-based access control
- Email validation

#### 3. Orders API (Port 8003)
- Order processing and tracking
- Status updates (pending → confirmed → shipped → delivered)
- Payment status management
- Order statistics and analytics

#### 4. API Gateway (Port 8000)
- Centralized service catalog
- Health monitoring for all services
- Combined OpenAPI specification
- Service discovery

#### 5. Web UI (Port 3000)
- Interactive API catalog browser
- Live API testing interface
- Complete documentation viewer
- Real-time service health monitoring

## Quick Start

### Prerequisites

- **Docker Desktop for Mac** (running)
- **curl** (for testing scripts)
- **jq** (optional, for pretty JSON output)

### Start the Platform

```bash
# Make scripts executable
chmod +x *.sh

# Start all services
./start.sh

# Stop services
./stop.sh

# Clean up everything (containers, volumes, images)
./cleanup.sh
```

The script will:
1. Check Docker is running
2. Build all containers
3. Start services
4. Verify health of all APIs
5. Display access URLs

### Access the Demo

Once started, access:

- **Web UI**: http://localhost:3000
- **API Gateway**: http://localhost:8000/docs
- **Products API**: http://localhost:8001/docs
- **Users API**: http://localhost:8002/docs
- **Orders API**: http://localhost:8003/docs

### Test the APIs

```bash
# Run automated API tests
./test-apis.sh

# Check service status
./status.sh

# View logs
docker-compose logs -f

# Stop all services
./stop.sh
```

## API Features

### Products API Examples

```bash
# List all products
curl http://localhost:8001/products

# Get specific product
curl http://localhost:8001/products/1

# Filter by category
curl "http://localhost:8001/products?category=Electronics"

# Create product
curl -X POST http://localhost:8001/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Product",
    "description": "Product description",
    "price": 99.99,
    "category": "Electronics",
    "stock": 100
  }'
```

### Users API Examples

```bash
# List all users
curl http://localhost:8002/users

# Get user by ID
curl http://localhost:8002/users/1

# Login
curl -X POST http://localhost:8002/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "password": "demo123"
  }'
```

### Orders API Examples

```bash
# List all orders
curl http://localhost:8003/orders

# Get order details
curl http://localhost:8003/orders/1

# Get order statistics
curl http://localhost:8003/orders/stats/summary

# Update order status
curl -X PATCH http://localhost:8003/orders/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "shipped"}'
```

### API Gateway Examples

```bash
# Get complete API catalog
curl http://localhost:8000/catalog

# Check service health
curl http://localhost:8000/services/products/health

# Get combined OpenAPI spec
curl http://localhost:8000/openapi/combined
```

## Web UI Features

### 1. API Catalog Tab
- Browse all available APIs
- View service health status
- Quick links to documentation
- Service descriptions and versions

### 2. API Testing Tab
- Select any API and endpoint
- View endpoint details
- Send live requests
- See formatted responses

### 3. Documentation Tab
- Links to all Swagger UI docs
- OpenAPI specification downloads
- Endpoint summaries
- Implementation details

### 4. Statistics Tab
- Real-time service metrics
- Health monitoring dashboard
- Service status overview
- System statistics

## Documentation

- **[README.md](README.md)** - This file, overview and quick start
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Detailed architecture and design patterns
- **[IMPLEMENTATION-GUIDE.md](IMPLEMENTATION-GUIDE.md)** - Step-by-step implementation guide
- **[QUICK-REFERENCE.md](QUICK-REFERENCE.md)** - Quick command reference

## Development

### Project Structure

```
openapi/
├── docker-compose.yml          # Main orchestration
├── start.sh                    # Startup script
├── stop.sh                     # Shutdown script
├── status.sh                   # Status checker
├── test-apis.sh               # API testing script
├── services/
│   ├── products-api/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── main.py
│   ├── users-api/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── main.py
│   ├── orders-api/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── main.py
│   └── api-gateway/
│       ├── Dockerfile
│       ├── requirements.txt
│       └── main.py
└── web-ui/
    ├── Dockerfile
    ├── nginx.conf
    ├── index.html
    ├── styles.css
    └── app.js
```

### Technology Stack

- **Backend**: FastAPI (Python 3.11)
- **API Spec**: OpenAPI 3.0
- **Frontend**: Vanilla JavaScript, CSS3, HTML5
- **Web Server**: Nginx (Alpine)
- **Container**: Docker & Docker Compose
- **Validation**: Pydantic v2

### Customization

#### Add a New API

1. Create service directory in `services/`
2. Add Dockerfile and requirements.txt
3. Implement FastAPI application
4. Update `docker-compose.yml`
5. Add to API Gateway's `SERVICES` registry

#### Modify Existing APIs

Edit the respective `main.py` file:
- Add new endpoints
- Update models
- Change business logic
- OpenAPI docs auto-update

## Key Concepts Demonstrated

This implementation showcases:

1. **API Design**
   - RESTful principles
   - Resource modeling
   - HTTP methods usage
   - Status code handling

2. **OpenAPI/Swagger**
   - Complete API documentation
   - Interactive testing
   - Schema definitions
   - Automatic spec generation

3. **Microservices Architecture**
   - Service separation
   - Inter-service communication
   - Service discovery
   - Health checks

4. **Containerization**
   - Multi-container orchestration
   - Docker networking
   - Health checks
   - Resource management

5. **Best Practices**
   - CORS handling
   - Input validation
   - Error handling
   - API gateway pattern

## OpenAPI Specification Highlights

Each API includes:
- **Detailed descriptions** for all endpoints
- **Request/response models** with examples
- **Parameter validation** with constraints
- **Error responses** documentation
- **Tag-based organization** of endpoints
- **Security schemes** (where applicable)

## Testing

### Manual Testing
Use the Web UI at http://localhost:3000 for interactive testing.

### Automated Testing
```bash
./test-apis.sh
```

### Using cURL
```bash
# Test each service
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8000/health
```

### Using Swagger UI
Each API has interactive documentation:
- Navigate to service's `/docs` endpoint
- Click "Try it out" on any endpoint
- Fill in parameters
- Execute and see results

## Troubleshooting

### Services won't start
```bash
# Check Docker is running
docker info

# Check port availability
lsof -i :8000
lsof -i :8001
lsof -i :8002
lsof -i :8003
lsof -i :3000

# View logs
docker-compose logs
```

### Service unhealthy
```bash
# Check specific service logs
docker-compose logs products-api
docker-compose logs users-api
docker-compose logs orders-api

# Restart services
docker-compose restart
```

### Clean restart
```bash
# Complete cleanup (removes containers, volumes, and optionally images)
./cleanup.sh

# Rebuild and start
./start.sh
```

## License

This is a reference implementation project for educational and technical learning purposes.

## About

This project serves as a technical reference implementation demonstrating:
- RESTful API design principles
- OpenAPI/Swagger documentation
- Microservices architecture patterns
- Docker containerization
- Modern web development

## Use Cases

- Learning OpenAPI and FastAPI development
- Reference architecture for microservices projects
- API design pattern examples
- Docker Compose orchestration examples
- Interactive API documentation implementation

---

**Note**: This is a reference implementation with in-memory databases. Data does not persist between restarts.

