import sys
from datetime import datetime, timedelta, UTC
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("Testing Pydantic v2 compatibility...")

try:
    # First test basic imports
    from src.core.models import PyObjectId
    print("✅ PyObjectId imported")
    
    from src.models.user import User
    print("✅ User model imported")
    
    from src.models.meeting import Meeting
    print("✅ Meeting model imported")
    
    print("✅ All models imported successfully")
    
    # Test creating a User model
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "hashed_password": "hashed_password_here"
    }
    
    user = User(**user_data)
    print(f"✅ User model created: {user.email}")
    
    # Test creating a Meeting model
    meeting_data = {
        "title": "Test Meeting",
        "description": "This is a test meeting",
        "date_time": datetime.now(UTC) + timedelta(days=1),
        "duration_minutes": 60,
        "participants": ["test@example.com"],
        "created_by": PyObjectId.validate("507f1f77bcf86cd799439011")
    }
    
    meeting = Meeting(**meeting_data)
    print(f"✅ Meeting model created: {meeting.title}")
    
    print("\n" + "="*50)
    print("✅ ALL TESTS PASSED SUCCESSFULLY!")
    print("="*50)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)