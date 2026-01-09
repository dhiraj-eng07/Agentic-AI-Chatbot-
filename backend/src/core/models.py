"""
MongoDB models for AI Productivity Hub
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from pydantic import Field, EmailStr, BaseModel, ConfigDict
from bson import ObjectId

from .database import PyObjectId

# Enums
class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"

class MeetingStatus(str, Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

class LLMProvider(str, Enum):
    OPENAI = "openai"
    GEMINI = "gemini"

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

# Base Model
class MongoDBBaseModel(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str},
        populate_by_name=True,
        from_attributes=True
    )

# User Model
class User(MongoDBBaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    email: EmailStr
    hashed_password: str
    full_name: Optional[str] = None
    role: UserRole = Field(default=UserRole.USER)
    is_active: bool = Field(default=True)
    
    # Optional fields
    phone_number: Optional[str] = None
    avatar_url: Optional[str] = None
    timezone: str = Field(default="UTC")
    preferences: Dict[str, Any] = Field(default_factory=dict)
    
    # Google OAuth
    google_id: Optional[str] = None
    google_access_token: Optional[str] = None
    google_refresh_token: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "full_name": "John Doe",
                "role": "user",
                "is_active": True
            }
        }

# Meeting Model
class Meeting(MongoDBBaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    title: str
    description: Optional[str] = None
    date_time: datetime
    duration: int = Field(default=60)  # in minutes
    location: Optional[str] = None
    status: MeetingStatus = Field(default=MeetingStatus.SCHEDULED)
    
    # Participants
    participants: List[EmailStr] = Field(default_factory=list)
    organizer_id: PyObjectId
    
    # Summarization fields
    transcript: Optional[str] = None
    summary: Optional[str] = None
    key_points: List[str] = Field(default_factory=list)
    action_items: List[Dict[str, Any]] = Field(default_factory=list)
    decisions_made: List[str] = Field(default_factory=list)
    
    # External integrations
    calendar_event_id: Optional[str] = None
    meeting_link: Optional[str] = None
    recording_url: Optional[str] = None
    
    # Metadata
    tags: List[str] = Field(default_factory=list)
    notes: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Team Meeting",
                "description": "Weekly team sync",
                "date_time": "2024-01-15T10:00:00",
                "duration": 60,
                "status": "scheduled"
            }
        }

# Task Model
class Task(MongoDBBaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    title: str
    description: Optional[str] = None
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    
    # Dates
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    reminder_date: Optional[datetime] = None
    
    # Relationships
    assigned_to: PyObjectId
    meeting_id: Optional[PyObjectId] = None
    
    # Metadata
    tags: List[str] = Field(default_factory=list)
    estimated_hours: Optional[float] = None
    actual_hours: Optional[float] = None
    dependencies: List[PyObjectId] = Field(default_factory=list)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Complete report",
                "description": "Finish quarterly report",
                "priority": "high",
                "status": "pending"
            }
        }

# Chat Session Model
class ChatSession(MongoDBBaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    user_id: PyObjectId
    title: str = Field(default="New Chat Session")
    llm_provider: LLMProvider = Field(default=LLMProvider.OPENAI)
    
    # Context and settings
    context: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool = Field(default=True)
    
    # Agent preferences
    preferred_agents: List[str] = Field(default_factory=list)
    temperature: float = Field(default=0.7, ge=0.0, le=1.0)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Productivity Chat",
                "llm_provider": "openai",
                "is_active": True
            }
        }

# Chat Message Model
class ChatMessage(MongoDBBaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    session_id: PyObjectId
    role: MessageRole
    content: str
    
    # Metadata
    tokens_used: Optional[int] = None
    model_used: Optional[str] = None
    agent_used: Optional[str] = None
    
    # Response metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "role": "user",
                "content": "Hello, can you help me schedule a meeting?"
            }
        }