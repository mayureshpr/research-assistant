#!/bin/bash

# Research Assistant Setup Script
# This script sets up both backend and frontend components

set -e

echo "🚀 Setting up Personal Research Assistant..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js 18+ from https://nodejs.org/"
        exit 1
    fi
    
    NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_VERSION" -lt 18 ]; then
        print_error "Node.js version 18+ required. Current version: $(node --version)"
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.9+ from https://python.org/"
        exit 1
    fi
    
    # Check Poetry
    if ! command -v poetry &> /dev/null; then
        print_error "Poetry is not installed. Please install Poetry from https://python-poetry.org/"
        exit 1
    fi
    
    print_status "All prerequisites satisfied ✓"
}

# Setup backend
setup_backend() {
    print_status "Setting up backend..."
    
    cd backend
    
    # Install Python dependencies
    print_status "Installing Python dependencies with Poetry..."
    poetry install
    
    # Create .env file if it doesn't exist
    if [ ! -f ".env" ]; then
        print_status "Creating .env file from template..."
        cp .env.example .env
        print_warning "Please edit backend/.env and add your OpenAI API key!"
    fi
    
    # Create directories
    mkdir -p uploads vector_store
    
    cd ..
    print_status "Backend setup complete ✓"
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    
    cd frontend
    
    # Install Node.js dependencies
    print_status "Installing Node.js dependencies with npm..."
    npm install
    
    cd ..
    print_status "Frontend setup complete ✓"
}

# Main setup function
main() {
    echo
    echo "📚 Personal Research Assistant Setup"
    echo "===================================="
    echo
    
    check_prerequisites
    echo
    
    setup_backend
    echo
    
    setup_frontend
    echo
    
    print_status "Setup complete! 🎉"
    echo
    echo "Next steps:"
    echo "1. Add your OpenAI API key to backend/.env"
    echo "2. Start the backend: cd backend && poetry run uvicorn app.main:app --reload"
    echo "3. Start the frontend: cd frontend && npm run dev"
    echo "4. Open http://localhost:3000 in your browser"
    echo
    print_warning "Don't forget to configure your OpenAI API key in backend/.env!"
}

# Run main function
main "$@"