# OpenAPI Demo - Quick Reference Card

## Quick Start

```bash
./start.sh          # Start all services
./stop.sh           # Stop all services
./status.sh         # Check service status
./test-apis.sh      # Run API tests
./cleanup.sh        # Complete cleanup (removes everything)
```

## Access URLs

| Service | URL | Description |
|---------|-----|-------------|
| Web UI | http://localhost:3000 | Interactive web interface |
| API Gateway | http://localhost:8000 | Central API gateway |
| Products API | http://localhost:8001 | Product catalog |
| Users API | http://localhost:8002 | User management |
| Orders API | http://localhost:8003 | Order processing |

## Documentation URLs

| Service | Swagger UI | OpenAPI Spec |
|---------|-----------|--------------|
| API Gateway | http://localhost:8000/docs | http://localhost:8000/openapi.json |
| Products API | http://localhost:8001/docs | http://localhost:8001/openapi.json |
| Users API | http://localhost:8002/docs | http://localhost:8002/openapi.json |
| Orders API | http://localhost:8003/docs | http://localhost:8003/openapi.json |

## Quick API Tests

### Products API
```bash
# List all products
curl http://localhost:8001/products

# Get product by ID
curl http://localhost:8001/products/1

# Filter by category
curl "http://localhost:8001/products?category=Electronics"

# Create new product
curl -X POST http://localhost:8001/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Product","description":"Test","price":99.99,"category":"Test","stock":10}'
```

### Users API
```bash
# List all users
curl http://localhost:8002/users

# Get user by ID
curl http://localhost:8002/users/1

# Login
curl -X POST http://localhost:8002/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"demo123"}'
```

### Orders API
```bash
# List all orders
curl http://localhost:8003/orders

# Get order by ID
curl http://localhost:8003/orders/1

# Get order statistics
curl http://localhost:8003/orders/stats/summary

# Update order status
curl -X PATCH http://localhost:8003/orders/1/status \
  -H "Content-Type: application/json" \
  -d '{"status":"shipped"}'
```

### API Gateway
```bash
# Get complete catalog
curl http://localhost:8000/catalog

# List all services
curl http://localhost:8000/services

# Check service health
curl http://localhost:8000/services/products/health

# Get platform stats
curl http://localhost:8000/stats

# Get combined OpenAPI spec
curl http://localhost:8000/openapi/combined
```

## Docker Commands

```bash
# View all containers
docker-compose ps

# View logs (all services)
docker-compose logs -f

# View logs (specific service)
docker-compose logs -f products-api

# Restart a service
docker-compose restart products-api

# Rebuild a service
docker-compose up -d --build products-api

# Stop and remove everything
docker-compose down

# Stop and remove with volumes
docker-compose down -v
```

## Health Check Endpoints

All services have health check endpoints:

```bash
curl http://localhost:8000/health  # Gateway
curl http://localhost:8001/health  # Products
curl http://localhost:8002/health  # Users
curl http://localhost:8003/health  # Orders
```

## Sample Data

### Products
- ID 1: Wireless Headphones ($199.99)
- ID 2: Smart Watch ($299.99)
- ID 3: Laptop Stand ($49.99)
- ID 4: USB-C Hub ($69.99)

### Users
- ID 1: alice@example.com (admin)
- ID 2: bob@example.com (user)
- ID 3: charlie@example.com (user)

### Orders
- ID 1: Order by User 1 (Shipped)
- ID 2: Order by User 2 (Processing)

## Troubleshooting

### Services won't start
```bash
# Check Docker is running
docker info

# Check if ports are in use
lsof -i :8000
lsof -i :8001
lsof -i :8002
lsof -i :8003
lsof -i :3000

# Clean restart
docker-compose down -v
./start.sh
```

### Service is unhealthy
```bash
# Check logs
docker-compose logs <service-name>

# Restart service
docker-compose restart <service-name>
```

### Reset everything
```bash
# Complete cleanup (interactive, asks before removing images)
./cleanup.sh

# Then start fresh
./start.sh
```

## Web UI Features

1. **API Catalog Tab**
   - View all services
   - Check health status
   - Access documentation

2. **API Testing Tab**
   - Select service and endpoint
   - Send test requests
   - View responses

3. **Documentation Tab**
   - Complete API docs
   - OpenAPI specs
   - Endpoint lists

4. **Statistics Tab**
   - Service metrics
   - Health monitor
   - Platform stats

## Getting Started Path

1. `./start.sh` - Start platform
2. Open http://localhost:3000 - Web UI
3. Browse API Catalog
4. Test endpoints interactively
5. Open http://localhost:8001/docs - Swagger UI
6. Explore interactive documentation
7. Execute API calls from Swagger UI
8. Run `./test-apis.sh` - Automated tests
9. Access http://localhost:8000/catalog - Gateway catalog
10. Review architecture in README

## Key Features

- 4 microservices (3 domain + gateway)
- OpenAPI 3.0 specifications
- Interactive Swagger UI
- Custom web interface
- Docker containerization
- Health monitoring
- Service discovery
- REST principles
- CORS enabled
- Input validation
- Comprehensive docs

## Technology Stack

- **Backend**: FastAPI 0.109.0
- **Frontend**: Vanilla JS/CSS/HTML
- **Web Server**: Nginx Alpine
- **Container**: Docker Compose
- **API Spec**: OpenAPI 3.0
- **Validation**: Pydantic 2.5.3
- **Python**: 3.11

---

**Tip**: Always run `./status.sh` to verify all services are healthy before demo!

