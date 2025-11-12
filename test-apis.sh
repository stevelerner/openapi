#!/bin/bash

echo "Testing OpenAPI Demo APIs"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

test_endpoint() {
    local name=$1
    local url=$2
    
    echo -e "${BLUE}Testing: ${name}${NC}"
    
    response=$(curl -s -w "\n%{http_code}" "$url")
    status_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')
    
    if [ "$status_code" -eq 200 ]; then
        echo -e "${GREEN}[OK] Success (200)${NC}"
        echo "$body" | jq '.' 2>/dev/null || echo "$body"
    else
        echo -e "${RED}[FAIL] Failed ($status_code)${NC}"
        echo "$body"
    fi
    echo ""
}

echo "=== Products API ==="
test_endpoint "List Products" "http://localhost:8001/products"
test_endpoint "Get Product #1" "http://localhost:8001/products/1"
test_endpoint "List Categories" "http://localhost:8001/categories"

echo "=== Users API ==="
test_endpoint "List Users" "http://localhost:8002/users"
test_endpoint "Get User #1" "http://localhost:8002/users/1"
test_endpoint "List Roles" "http://localhost:8002/roles"

echo "=== Orders API ==="
test_endpoint "List Orders" "http://localhost:8003/orders"
test_endpoint "Get Order #1" "http://localhost:8003/orders/1"
test_endpoint "Order Statistics" "http://localhost:8003/orders/stats/summary"

echo "=== API Gateway ==="
test_endpoint "API Catalog" "http://localhost:8000/catalog"
test_endpoint "Services List" "http://localhost:8000/services"
test_endpoint "Gateway Stats" "http://localhost:8000/stats"

echo "Testing complete!"
echo ""

