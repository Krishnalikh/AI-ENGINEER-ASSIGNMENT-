#!/bin/bash

echo "🚀 OCR Form Processing Service Deployment"
echo "=========================================="

if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Please configure your .env file before continuing"
    exit 1
fi

echo "📦 Building Docker image..."
docker-compose build

if [ $? -eq 0 ]; then
    echo "✅ Build successful!"
    echo ""
    echo "🏃 Starting services..."
    docker-compose up -d

    if [ $? -eq 0 ]; then
        echo "✅ Services started successfully!"
        echo ""
        echo "📊 Service Status:"
        docker-compose ps
        echo ""
        echo "🌐 API available at: http://localhost:8000"
        echo "📚 API docs available at: http://localhost:8000/docs"
        echo ""
        echo "📝 View logs: docker-compose logs -f"
        echo "🛑 Stop services: docker-compose down"
    else
        echo "❌ Failed to start services"
        exit 1
    fi
else
    echo "❌ Build failed"
    exit 1
fi
