"""
Custom exceptions for AI Productivity Hub
"""

class AIProductivityHubError(Exception):
    """Base exception for AI Productivity Hub"""
    def __init__(self, message: str, code: str = None, status_code: int = 400):
        self.message = message
        self.code = code or "GENERAL_ERROR"
        self.status_code = status_code
        super().__init__(self.message)

class AuthenticationError(AIProductHubError):
    """Authentication related errors"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "AUTH_ERROR", 401)

class AuthorizationError(AIProductHubError):
    """Authorization related errors"""
    def __init__(self, message: str = "Not authorized"):
        super().__init__(message, "AUTHZ_ERROR", 403)

class ValidationError(AIProductHubError):
    """Validation related errors"""
    def __init__(self, message: str = "Validation failed", errors: dict = None):
        self.errors = errors or {}
        super().__init__(message, "VALIDATION_ERROR", 422)

class NotFoundError(AIProductHubError):
    """Resource not found errors"""
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, "NOT_FOUND", 404)

class DatabaseError(AIProductHubError):
    """Database related errors"""
    def __init__(self, message: str = "Database error"):
        super().__init__(message, "DATABASE_ERROR", 500)

class LLMError(AIProductHubError):
    """LLM related errors"""
    def __init__(self, message: str = "LLM service error", provider: str = None):
        self.provider = provider
        super().__init__(message, "LLM_ERROR", 503)

class ExternalServiceError(AIProductHubError):
    """External service errors"""
    def __init__(self, message: str = "External service error", service: str = None):
        self.service = service
        super().__init__(message, "EXTERNAL_SERVICE_ERROR", 502)

class RateLimitError(AIProductHubError):
    """Rate limiting errors"""
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, "RATE_LIMIT_ERROR", 429)

class ConfigurationError(AIProductHubError):
    """Configuration errors"""
    def __init__(self, message: str = "Configuration error"):
        super().__init__(message, "CONFIG_ERROR", 500)

class BusinessRuleError(AIProductHubError):
    """Business rule violations"""
    def __init__(self, message: str = "Business rule violation"):
        super().__init__(message, "BUSINESS_RULE_ERROR", 409)

class FileUploadError(AIProductHubError):
    """File upload errors"""
    def __init__(self, message: str = "File upload failed"):
        super().__init__(message, "FILE_UPLOAD_ERROR", 400)

class WebSocketError(AIProductHubError):
    """WebSocket related errors"""
    def __init__(self, message: str = "WebSocket error"):
        super().__init__(message, "WEBSOCKET_ERROR", 500)

class AgentExecutionError(AIProductHubError):
    """Agent execution errors"""
    def __init__(self, message: str = "Agent execution failed", agent: str = None):
        self.agent = agent
        super().__init__(message, "AGENT_EXECUTION_ERROR", 500)

# Database specific exceptions
class DuplicateEntryError(DatabaseError):
    def __init__(self, message: str = "Duplicate entry"):
        super().__init__(message)

class ConstraintViolationError(DatabaseError):
    def __init__(self, message: str = "Constraint violation"):
        super().__init__(message)

# LLM specific exceptions
class LLMTimeoutError(LLMError):
    def __init__(self, message: str = "LLM request timeout"):
        super().__init__(message)

class LLMQuotaExceededError(LLMError):
    def __init__(self, message: str = "LLM quota exceeded"):
        super().__init__(message)

class LLMContentFilterError(LLMError):
    def __init__(self, message: str = "Content filtered by LLM"):
        super().__init__(message)

# External service specific exceptions
class CalendarServiceError(ExternalServiceError):
    def __init__(self, message: str = "Calendar service error"):
        super().__init__(message, "calendar")

class EmailServiceError(ExternalServiceError):
    def __init__(self, message: str = "Email service error"):
        super().__init__(message, "email")

class NotificationServiceError(ExternalServiceError):
    def __init__(self, message: str = "Notification service error"):
        super().__init__(message, "notification")

# Agent specific exceptions
class AgentNotFoundError(AgentExecutionError):
    def __init__(self, message: str = "Agent not found"):
        super().__init__(message)

class AgentConfigurationError(AgentExecutionError):
    def __init__(self, message: str = "Agent configuration error"):
        super().__init__(message)

def handle_exception(error: Exception):
    """
    Convert any exception to appropriate HTTP response
    """
    from fastapi import HTTPException
    
    if isinstance(error, AIProductHubError):
        raise HTTPException(
            status_code=error.status_code,
            detail={
                "message": error.message,
                "code": error.code,
                "errors": getattr(error, 'errors', None)
            }
        )
    elif isinstance(error, HTTPException):
        raise error
    else:
        # Log unexpected errors
        import logging
        logger = logging.getLogger(__name__)
        logger.exception("Unhandled exception")
        
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Internal server error",
                "code": "INTERNAL_ERROR"
            }
        )