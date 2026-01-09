#!/usr/bin/env python3
"""
Setup script for AI Productivity Hub backend
"""
import os
import sys
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_python_version():
    """Check Python version"""
    required_version = (3, 9)
    current_version = sys.version_info[:2]
    
    if current_version < required_version:
        logger.error(f"Python {required_version[0]}.{required_version[1]} or higher is required")
        logger.error(f"Current version: {current_version[0]}.{current_version[1]}")
        return False
    
    logger.info(f"Python version OK: {current_version[0]}.{current_version[1]}")
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        "src",
        "src/core",
        "src/agents",
        "src/integrations",
        "src/api",
        "src/utils",
        "src/tests",
        "logs",
        "data",
        "templates/email"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")
    
    return True

def create_env_file():
    """Create .env file from template"""
    env_template = """# Database
DATABASE_URL=postgresql://username:password@localhost:5432/ai_productivity_hub
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# LLM Providers
OPENAI_API_KEY=your-openai-api-key-here
GEMINI_API_KEY=your-gemini-api-key-here
DEFAULT_LLM_PROVIDER=openai
OPENAI_MODEL=gpt-4
GEMINI_MODEL=gemini-pro

# Google Calendar (Optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/google/callback

# Email (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]

# Application
PROJECT_NAME=AI Productivity Hub
VERSION=1.0.0
API_V1_STR=/api/v1
"""
    
    env_file = ".env"
    if not os.path.exists(env_file):
        with open(env_file, "w") as f:
            f.write(env_template)
        logger.info(f"Created {env_file} file")
        logger.info("Please update the .env file with your actual configuration")
    else:
        logger.info(f"{env_file} already exists")
    
    return True

def install_requirements():
    """Install Python requirements"""
    requirements_file = "requirements.txt"
    
    if not os.path.exists(requirements_file):
        logger.error(f"{requirements_file} not found")
        return False
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
        logger.info("Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install requirements: {e}")
        return False

def create_database():
    """Initialize database"""
    try:
        # This would normally run database migrations
        # For now, just create the tables
        from src.core.database import engine, Base
        from src.core.models import User, Meeting, Task, ChatSession, ChatMessage
        
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to create database: {e}")
        return False

def run_tests():
    """Run tests"""
    try:
        subprocess.check_call([sys.executable, "-m", "pytest", "src/tests/"])
        logger.info("Tests passed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Tests failed: {e}")
        return False

def main():
    """Main setup function"""
    logger.info("Setting up AI Productivity Hub backend...")
    
    # Change to backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    steps = [
        ("Checking Python version", check_python_version),
        ("Creating directories", create_directories),
        ("Creating environment file", create_env_file),
        ("Installing requirements", install_requirements),
        ("Initializing database", create_database),
        ("Running tests", run_tests)
    ]
    
    all_passed = True
    for step_name, step_func in steps:
        logger.info(f"\n{'='*50}")
        logger.info(f"Step: {step_name}")
        logger.info(f"{'='*50}")
        
        if not step_func():
            logger.error(f"Failed: {step_name}")
            all_passed = False
            # Don't break, continue to show all errors
        else:
            logger.info(f"Success: {step_name}")
    
    if all_passed:
        logger.info("\n" + "="*50)
        logger.info("Setup completed successfully!")
        logger.info("="*50)
        logger.info("\nTo start the backend server:")
        logger.info("1. cd backend")
        logger.info("2. uvicorn src.main:app --reload")
        logger.info("\nTo start the frontend server:")
        logger.info("1. cd frontend")
        logger.info("2. npm install")
        logger.info("3. npm start")
    else:
        logger.error("\n" + "="*50)
        logger.error("Setup failed!")
        logger.error("="*50)
        sys.exit(1)

if __name__ == "__main__":
    main()