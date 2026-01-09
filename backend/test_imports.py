# backend/test_imports.py
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("Testing imports from src directory...")
print(f"Python path: {sys.path}")

try:
    print("\n1. Testing core imports...")
    from core.config import settings
    print(f"   ✅ Config loaded: {settings.PROJECT_NAME}")
    
    from core.database import connect_to_mongo
    print("   ✅ Database module imported")
    
    from core.models import User
    print("   ✅ Models imported")
    
except ImportError as e:
    print(f"   ❌ Import failed: {e}")

try:
    print("\n2. Testing agent imports...")
    from agents.base_agent import BaseAgent
    print("   ✅ BaseAgent imported")
    
    from agents.orchestrator import OrchestratorAgent
    print("   ✅ OrchestratorAgent imported")
    
except ImportError as e:
    print(f"   ❌ Import failed: {e}")

try:
    print("\n3. Testing integration imports...")
    from integrations.llm_providers import LLMFactory
    print("   ✅ LLMFactory imported")
    
except ImportError as e:
    print(f"   ❌ Import failed: {e}")

print("\n" + "="*50)
print("Import test completed!")