#!/bin/bash

echo "OpenAPI Demo Platform Status"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "[ERROR] Docker is not running"
    exit 1
fi

# Check container status
echo "Container Status:"
docker-compose ps

echo ""
echo "Service Health:"

check_service() {
    local name=$1
    local port=$2
    
    if curl -sf "http://localhost:${port}/health" > /dev/null 2>&1; then
        echo "  [OK] ${name} (port ${port}): Healthy"
    else
        echo "  [FAIL] ${name} (port ${port}): Not responding"
    fi
}

check_service "Products API" 8001
check_service "Users API" 8002
check_service "Orders API" 8003
check_service "API Gateway" 8000

# Check web UI
echo ""
if curl -sf "http://localhost:3000" > /dev/null 2>&1; then
    echo "  [OK] Web UI (port 3000): Accessible"
else
    echo "  [FAIL] Web UI (port 3000): Not accessible"
fi

echo ""

