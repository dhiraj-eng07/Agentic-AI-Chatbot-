#!/bin/bash
set -e

echo "Setting up AI Productivity Hub Backend..."

# Create directory structure
mkdir -p src/{core,agents,integrations,api,utils,tests}

# Create __init__.py files
touch src/__init__.py
touch src/core/__init__.py
touch src/agents/__init__.py
touch src/integrations/__init__.py
touch src/api/__init__.py
touch src/utils/__init__.py
touch src/tests/__init__.py

# Create minimal .env file if it doesn't exist
if [ ! -f .env ]; then
    cat > .env << EOF
# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=ai_productivity_hub

# Security
SECRET_KEY=your-secret-key-change-this-in-production

# LLM Providers (optional)
# OPENAI_API_KEY=your-key-here
# GEMINI_API_KEY=your-key-here

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000"]
EOF
    echo "Created .env file"
fi

# Check Python
echo "Python version:"
python --version

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run import test
echo "Testing imports..."
python test_imports.py

echo ""
echo "✅ Setup completed!"
echo "To start the server:"
echo "  python run.py"
echo "or"
echo "  uvicorn src.main:app --reload --host 0.0.0.0 --port 8000"