#!/bin/bash

echo "Starting OpenAPI Demo Platform..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker Desktop and try again."
    exit 1
fi

echo "[OK] Docker is running"
echo ""

# Build and start all services
echo "Building and starting services..."
docker-compose up --build -d

# Wait for services to be healthy
echo ""
echo "Waiting for services to be healthy..."
sleep 10

# Check service health
echo ""
echo "Checking service health..."

check_service() {
    local name=$1
    local port=$2
    
    if curl -sf "http://localhost:${port}/health" > /dev/null; then
        echo "  [OK] ${name} is healthy on port ${port}"
        return 0
    else
        echo "  [FAIL] ${name} is not responding on port ${port}"
        return 1
    fi
}

all_healthy=true

check_service "Products API" 8001 || all_healthy=false
check_service "Users API" 8002 || all_healthy=false
check_service "Orders API" 8003 || all_healthy=false
check_service "API Gateway" 8000 || all_healthy=false

echo ""

if [ "$all_healthy" = true ]; then
    echo "[SUCCESS] All services are healthy!"
    echo ""
    echo "Access the demo:"
    echo "   - Web UI:        http://localhost:3000"
    echo "   - API Gateway:   http://localhost:8000"
    echo "   - Products API:  http://localhost:8001/docs"
    echo "   - Users API:     http://localhost:8002/docs"
    echo "   - Orders API:    http://localhost:8003/docs"
    echo ""
    echo "To view logs: docker-compose logs -f"
    echo "To stop:      ./stop.sh"
else
    echo "[WARNING] Some services are not healthy yet. They may still be starting up."
    echo "          Run './status.sh' to check again, or 'docker-compose logs' to see what's happening."
fi

echo ""

