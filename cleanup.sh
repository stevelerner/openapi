#!/bin/bash

echo "OpenAPI Demo Platform - Cleanup Script"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running."
    exit 1
fi

echo "This script will remove:"
echo "  - All running containers"
echo "  - All stopped containers"
echo "  - All volumes (data will be lost)"
echo "  - All networks created by docker-compose"
echo ""
echo "Optionally, it can also remove:"
echo "  - Built images (will require rebuild on next start)"
echo ""

# Ask for confirmation
read -p "Continue with cleanup? (y/N): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo ""
echo "Stopping all services..."
docker-compose down

echo ""
echo "Removing containers and volumes..."
docker-compose down -v

echo ""
echo "Removing networks..."
docker network prune -f

echo ""
read -p "Remove built images? This will require rebuild on next start (y/N): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "Removing images..."
    
    # Remove images for this project
    docker images | grep openapi | awk '{print $3}' | xargs -r docker rmi -f 2>/dev/null || true
    docker images | grep products-api | awk '{print $3}' | xargs -r docker rmi -f 2>/dev/null || true
    docker images | grep users-api | awk '{print $3}' | xargs -r docker rmi -f 2>/dev/null || true
    docker images | grep orders-api | awk '{print $3}' | xargs -r docker rmi -f 2>/dev/null || true
    docker images | grep api-gateway | awk '{print $3}' | xargs -r docker rmi -f 2>/dev/null || true
    
    echo "[OK] Images removed"
fi

echo ""
echo "Cleaning up dangling images and build cache..."
docker image prune -f

echo ""
echo "[SUCCESS] Cleanup complete!"
echo ""
echo "Summary:"
echo "  - All containers stopped and removed"
echo "  - All volumes removed (data deleted)"
echo "  - All networks cleaned up"

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "  - All images removed"
    echo ""
    echo "To start fresh: ./start.sh (will rebuild images)"
else
    echo ""
    echo "To start again: ./start.sh"
fi

echo ""

