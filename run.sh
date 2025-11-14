#!/bin/bash

echo "🌊 Starting Aqua-Sentinel AI System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Build and start all services
echo "📦 Building containers..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

echo "⏳ Waiting for services to initialize..."
sleep 10

# Check service health
echo "🔍 Checking service health..."
if curl -s http://localhost:8000/docs > /dev/null; then
    echo "✅ Backend API is running"
else
    echo "❌ Backend API failed to start"
fi

if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ Dashboard is running"
else
    echo "❌ Dashboard failed to start"
fi

echo ""
echo "🎉 Aqua-Sentinel is ready!"
echo ""
echo "📊 Dashboard: http://localhost:3000"
echo "🔧 API Docs: http://localhost:8000/docs"
echo ""
echo "🧪 To simulate a crisis:"
echo "curl -X POST http://localhost:8000/simulation/inject-spill"
echo ""
echo "📋 View logs: docker-compose logs -f"
echo "🛑 Stop system: docker-compose down"
