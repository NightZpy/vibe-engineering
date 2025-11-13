#!/bin/bash

# Setup script for Book Translation System
# This script sets up the complete development environment

set -e  # Exit on error

echo "========================================"
echo "Book Translation System - Setup"
echo "========================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo -e "\n${YELLOW}1. Checking Python version...${NC}"
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found Python $python_version"

if [[ $(echo "$python_version 3.11" | awk '{print ($1 >= $2)}') -eq 1 ]]; then
    echo -e "   ${GREEN}✓ Python version is 3.11 or higher${NC}"
else
    echo -e "   ${RED}✗ Python 3.11+ is required${NC}"
    exit 1
fi

# Check Docker
echo -e "\n${YELLOW}2. Checking Docker...${NC}"
if command -v docker &> /dev/null; then
    docker_version=$(docker --version | awk '{print $3}' | sed 's/,//')
    echo "   Found Docker $docker_version"
    echo -e "   ${GREEN}✓ Docker is installed${NC}"
else
    echo -e "   ${RED}✗ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Create virtual environment
echo -e "\n${YELLOW}3. Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "   ${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "   ${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo -e "\n${YELLOW}4. Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "   ${GREEN}✓ Virtual environment activated${NC}"

# Install dependencies
echo -e "\n${YELLOW}5. Installing Python dependencies...${NC}"
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt
echo -e "   ${GREEN}✓ Dependencies installed${NC}"

# Create .env file if it doesn't exist
echo -e "\n${YELLOW}6. Setting up environment variables...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "   ${GREEN}✓ .env file created from .env.example${NC}"
    echo -e "   ${YELLOW}⚠ Please edit .env with your API keys${NC}"
else
    echo -e "   ${GREEN}✓ .env file already exists${NC}"
fi

# Start Docker services
echo -e "\n${YELLOW}7. Starting Docker services (PostgreSQL + Redis)...${NC}"
cd infrastructure
docker-compose up -d
echo "   Waiting for services to start..."
sleep 5

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo -e "   ${GREEN}✓ Docker services started${NC}"
else
    echo -e "   ${RED}✗ Failed to start Docker services${NC}"
    exit 1
fi
cd ..

# Wait for PostgreSQL to be ready
echo -e "\n${YELLOW}8. Waiting for PostgreSQL to be ready...${NC}"
for i in {1..30}; do
    if docker exec book_translator_db pg_isready -U book_translator > /dev/null 2>&1; then
        echo -e "   ${GREEN}✓ PostgreSQL is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "   ${RED}✗ PostgreSQL failed to start${NC}"
        exit 1
    fi
    sleep 1
done

# Run database migrations
echo -e "\n${YELLOW}9. Running database migrations...${NC}"
alembic upgrade head
echo -e "   ${GREEN}✓ Database migrations completed${NC}"

# Test connections
echo -e "\n${YELLOW}10. Testing connections...${NC}"

# Test PostgreSQL
if python3 -c "from libs.database import db_connection; db_connection.health_check()" 2>/dev/null; then
    echo -e "   ${GREEN}✓ PostgreSQL connection successful${NC}"
else
    echo -e "   ${RED}✗ PostgreSQL connection failed${NC}"
fi

# Test Redis
if python3 -c "from libs.queue import redis_connection; redis_connection.health_check()" 2>/dev/null; then
    echo -e "   ${GREEN}✓ Redis connection successful${NC}"
else
    echo -e "   ${RED}✗ Redis connection failed${NC}"
fi

echo -e "\n${GREEN}========================================"
echo "Setup completed successfully!"
echo "========================================${NC}"

echo -e "\n${YELLOW}Next steps:${NC}"
echo "1. Edit .env file with your API keys (ANTHROPIC_API_KEY or OPENAI_API_KEY)"
echo "2. Start a worker:"
echo "   source venv/bin/activate"
echo "   python -m libs.queue.worker"
echo ""
echo "3. Run tests:"
echo "   python scripts/test_db.py"
echo "   python scripts/test_queue.py"
echo ""
echo "For more information, see README.md"
