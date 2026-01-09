"""
Core module for AI Productivity Hub
"""
from .config import settings, LLMProvider
from .database import connect_to_mongo, close_mongo_connection, get_database
from .models import User, Meeting, Task, ChatSession, ChatMessage

__all__ = [
    'settings',
    'LLMProvider',
    'connect_to_mongo',
    'close_mongo_connection',
    'get_database',
    'User',
    'Meeting',
    'Task',
    'ChatSession',
    'ChatMessage'
]