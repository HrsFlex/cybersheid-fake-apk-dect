#!/bin/bash

# Guardian Droid Setup Script
# Fake Banking APK Detection System

echo "🚀 Setting up Guardian Droid - Fake Banking APK Detection System"
echo "================================================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Create necessary directories
echo "📁 Creating project directories..."
mkdir -p uploads
mkdir -p ml_models
mkdir -p logs

# Copy environment file
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp env.example .env
    echo "✅ Environment file created. Please review and update .env if needed."
else
    echo "✅ Environment file already exists"
fi

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service health
echo "🔍 Checking service health..."
docker-compose ps

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📊 Services are running on:"
echo "   • Dashboard: http://localhost:3000"
echo "   • API Gateway: http://localhost:8000"
echo "   • MinIO Console: http://localhost:9001"
echo "   • Kibana: http://localhost:5601"
echo ""
echo "📋 Next steps:"
echo "   1. Open http://localhost:3000 in your browser"
echo "   2. Upload an APK file for analysis"
echo "   3. Monitor the analysis results in real-time"
echo ""
echo "🛠️  Useful commands:"
echo "   • View logs: docker-compose logs -f"
echo "   • Stop services: docker-compose down"
echo "   • Restart services: docker-compose restart"
echo ""
echo "📚 For more information, see the README.md file"

