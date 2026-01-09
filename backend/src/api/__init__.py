"""
API module for AI Productivity Hub
"""
from .routes import router
from .middleware import (
    RateLimitMiddleware,
    LoggingMiddleware,
    AuthenticationMiddleware,
    CORSMiddleware,
    WebSocketAuthMiddleware,
    get_current_user,
    get_current_active_user,
    get_current_admin_user
)

__all__ = [
    'router',
    'RateLimitMiddleware',
    'LoggingMiddleware',
    'AuthenticationMiddleware',
    'CORSMiddleware',
    'WebSocketAuthMiddleware',
    'get_current_user',
    'get_current_active_user',
    'get_current_admin_user'
]