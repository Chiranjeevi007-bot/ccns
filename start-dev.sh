#!/bin/bash
# CCNS - Development Startup Script (Unix/Mac/Linux)

echo "🚀 Starting CCNS Development Environment..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file. Please configure it with your settings."
    echo ""
fi

# Backend setup
echo "${BLUE}📦 Setting up Django backend...${NC}"
python manage.py makemigrations
python manage.py migrate
echo "${GREEN}✅ Database migrations complete${NC}"
echo ""

# Check if frontend dependencies are installed
if [ ! -d "frontend/node_modules" ]; then
    echo "${BLUE}📦 Installing frontend dependencies...${NC}"
    cd frontend
    npm install
    cd ..
    echo "${GREEN}✅ Frontend dependencies installed${NC}"
    echo ""
fi

# Start both servers
echo "${BLUE}🌐 Starting servers...${NC}"
echo ""
echo "Backend will run on: http://localhost:8000"
echo "Frontend will run on: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Run Django backend in background
python manage.py runserver &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 2

# Run React frontend
cd frontend
npm start &
FRONTEND_PID=$!

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
