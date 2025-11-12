# Architecture Guide

## Overview

This OpenAPI platform demonstrates a microservices architecture with multiple REST APIs, a central API gateway, and an interactive web interface. All services are containerized and orchestrated using Docker Compose.

## System Architecture

```
┌─────────────────────────────────────────────────┐
│              Web UI (Port 3000)                 │
│        Nginx + Vanilla JS Interface             │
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

## Components

### 1. Domain APIs

#### Products API (Port 8001)
**Purpose**: Product catalog management

**Responsibilities**:
- Product CRUD operations
- Category management
- Inventory tracking
- Price management

**Endpoints**:
- `GET /products` - List products with filtering
- `GET /products/{id}` - Get product details
- `POST /products` - Create product
- `PUT /products/{id}` - Update product
- `DELETE /products/{id}` - Delete product
- `GET /categories` - List categories

**Data Model**:
```python
Product:
  - id: string (UUID)
  - name: string
  - description: string
  - price: float
  - category: string
  - stock: integer
  - created_at: timestamp
```

#### Users API (Port 8002)
**Purpose**: User management and authentication

**Responsibilities**:
- User account management
- Authentication
- Role-based access
- Profile management

**Endpoints**:
- `GET /users` - List users
- `GET /users/{id}` - Get user details
- `POST /users` - Create user
- `PUT /users/{id}` - Update user
- `DELETE /users/{id}` - Delete user
- `POST /auth/login` - Authenticate
- `GET /roles` - List roles

**Data Model**:
```python
User:
  - id: string (UUID)
  - email: EmailStr
  - username: string
  - full_name: string
  - role: string
  - is_active: boolean
  - created_at: timestamp
```

#### Orders API (Port 8003)
**Purpose**: Order processing and tracking

**Responsibilities**:
- Order creation and management
- Status tracking
- Payment processing
- Order statistics

**Endpoints**:
- `GET /orders` - List orders
- `GET /orders/{id}` - Get order details
- `POST /orders` - Create order
- `PATCH /orders/{id}/status` - Update status
- `PATCH /orders/{id}/payment` - Update payment
- `GET /orders/stats/summary` - Statistics

**Data Model**:
```python
Order:
  - id: string (UUID)
  - user_id: string
  - items: List[OrderItem]
  - subtotal: float
  - tax: float
  - shipping: float
  - total: float
  - status: OrderStatus enum
  - payment_status: PaymentStatus enum
  - created_at: timestamp
```

### 2. API Gateway (Port 8000)

**Purpose**: Service discovery and unified API access

**Responsibilities**:
- Service registry
- Health monitoring
- API catalog aggregation
- OpenAPI spec combination
- Request proxying

**Endpoints**:
- `GET /catalog` - Complete service catalog
- `GET /services` - List all services
- `GET /services/{id}/health` - Service health check
- `GET /services/{id}/openapi` - Service OpenAPI spec
- `GET /openapi/combined` - Combined OpenAPI spec
- `GET /stats` - Platform statistics

**Features**:
- Automatic health checking
- Service status monitoring
- Dynamic service discovery
- Combined OpenAPI documentation

### 3. Web UI (Port 3000)

**Purpose**: Interactive web interface

**Technology Stack**:
- Nginx (web server)
- Vanilla JavaScript
- CSS3
- HTML5

**Features**:
- API Catalog browser
- Interactive API testing
- Documentation viewer
- Real-time health monitoring

**Pages**:
1. **API Catalog** - Browse all services
2. **API Testing** - Test endpoints with live responses
3. **Documentation** - Links to Swagger UI for each service
4. **Statistics** - Platform metrics and health

## Communication Patterns

### Service-to-Service Communication
- Services are isolated and don't communicate directly
- Future enhancement: Add service mesh or direct API calls

### Client-to-Service Communication
- Web UI → API Gateway → Domain APIs
- Direct access to individual APIs via exposed ports
- RESTful HTTP/JSON communication

### Health Monitoring
- Each service exposes `/health` endpoint
- Gateway polls services periodically
- Health status displayed in catalog

## Data Flow Examples

### Example 1: List Products
```
Client → GET /products → Products API
                       ← JSON Response
```

### Example 2: Get API Catalog
```
Client → GET /catalog → API Gateway
                       → Check health of all services
                       → Aggregate service info
                       ← JSON catalog
```

### Example 3: Create Order
```
Client → POST /orders → Orders API
                      → Validate request (Pydantic)
                      → Calculate totals
                      → Store in memory
                      ← Created order JSON
```

## Design Patterns

### 1. API Gateway Pattern
- Single entry point for API discovery
- Service aggregation
- Health check aggregation

### 2. Microservices Pattern
- Domain-driven service boundaries
- Independent deployment
- Separate data stores (in-memory)

### 3. Repository Pattern
- In-memory data storage
- Easy to swap for database
- Simple CRUD operations

### 4. Model-View-Controller (MVC)
- Models: Pydantic schemas
- Views: JSON responses
- Controllers: FastAPI route handlers

## Technology Stack

### Backend
- **Framework**: FastAPI 0.109.0
- **Language**: Python 3.11
- **Validation**: Pydantic 2.5.3
- **ASGI Server**: Uvicorn 0.27.0
- **HTTP Client**: httpx 0.26.0

### Frontend
- **Server**: Nginx (Alpine)
- **Client**: Vanilla JavaScript (ES6+)
- **Styling**: CSS3

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Networking**: Bridge network

## Security Considerations

### Current Implementation
- CORS enabled for development
- Basic input validation
- No authentication on most endpoints

### Production Recommendations
1. **Authentication**: OAuth2 with JWT tokens
2. **Authorization**: Role-based access control
3. **Rate Limiting**: Per-client request limits
4. **API Keys**: For service-to-service auth
5. **HTTPS**: TLS encryption
6. **Input Sanitization**: Enhanced validation
7. **CORS**: Restrict to specific origins

## Scalability Considerations

### Current Limitations
- In-memory data storage
- Single instance per service
- No load balancing

### Scaling Strategies

#### Horizontal Scaling
- Deploy multiple instances per service
- Add load balancer (Nginx/HAProxy)
- Use container orchestration (Kubernetes)

#### Database Layer
- Replace in-memory with PostgreSQL/MongoDB
- Implement connection pooling
- Add read replicas for read-heavy services

#### Caching
- Add Redis for frequently accessed data
- Implement cache invalidation strategies
- Cache at gateway level

#### Message Queues
- Add RabbitMQ/Kafka for async operations
- Implement event-driven architecture
- Decouple service dependencies

## Monitoring & Observability

### Current Implementation
- Health check endpoints
- Basic service status monitoring
- Docker logs

### Recommended Additions
1. **Logging**: Structured logging with ELK stack
2. **Metrics**: Prometheus + Grafana
3. **Tracing**: Jaeger for distributed tracing
4. **Alerting**: Alert on service failures
5. **APM**: Application performance monitoring

## Testing Strategy

### Current Tests
- Automated API endpoint tests
- Health check verification
- Manual testing via Swagger UI

### Recommended Test Coverage
1. **Unit Tests**: Test individual functions
2. **Integration Tests**: Test service interactions
3. **Contract Tests**: Validate OpenAPI specs
4. **Load Tests**: Performance testing
5. **E2E Tests**: Full workflow testing

## Development Workflow

### Local Development
1. Make code changes in service directory
2. Service auto-reloads in container
3. Test via Swagger UI or Web UI
4. Check logs: `docker-compose logs -f`

### Adding New Endpoints
1. Add route handler in `main.py`
2. Define Pydantic models
3. Add docstrings
4. Test via Swagger UI
5. OpenAPI spec auto-updates

### Adding New Service
1. Create service directory
2. Add Dockerfile and requirements.txt
3. Implement FastAPI application
4. Update `docker-compose.yml`
5. Register in API Gateway

## Configuration

### Environment Variables
Each service can accept:
- `SERVICE_NAME`: Service name
- `SERVICE_VERSION`: Service version
- Custom config as needed

### Port Mapping
- 8000: API Gateway
- 8001: Products API
- 8002: Users API
- 8003: Orders API
- 3000: Web UI

### Network Configuration
- All services on `api-network` bridge
- Services accessible by container name
- Ports exposed to host for external access

## Future Enhancements

### Short Term
- Database persistence layer
- Authentication and authorization
- Enhanced error handling
- Request/response logging

### Medium Term
- Service mesh (Istio)
- Distributed tracing
- Advanced monitoring
- CI/CD pipeline
- Automated testing

### Long Term
- Kubernetes deployment
- Multi-region support
- Auto-scaling
- Advanced caching strategies
- GraphQL gateway option

## Troubleshooting

### Common Issues

**Services won't start**
- Check Docker is running
- Verify ports are available
- Check logs: `docker-compose logs`

**Service unhealthy**
- Check service logs
- Verify dependencies
- Restart: `docker-compose restart <service>`

**Network issues**
- Verify bridge network exists
- Check service names in code
- Ensure services are on same network

**Performance issues**
- Check resource allocation
- Review Docker Desktop settings
- Monitor container resource usage

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAPI Specification](https://swagger.io/specification/)
- [Docker Compose Reference](https://docs.docker.com/compose/)
- [REST API Best Practices](https://restfulapi.net/)
- [Microservices Patterns](https://microservices.io/patterns/)

