#!/usr/bin/env python3
"""
Run the AI Productivity Hub application
"""
import sys
import os

# Add src directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')

sys.path.insert(0, src_dir)
sys.path.insert(0, current_dir)

print(f"Starting AI Productivity Hub...")
print(f"Working directory: {current_dir}")
print(f"Python path: {sys.path}")

# Import and run the app
from src.main import app
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[src_dir]
    )