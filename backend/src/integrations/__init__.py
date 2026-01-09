"""
Integrations module for AI Productivity Hub
"""
from .llm_providers import LLMFactory, LLMProvider, OpenAIClient, GeminiClient
from .google_calendar import GoogleCalendarClient
from .email_service import EmailService, email_service

__all__ = [
    'LLMFactory',
    'LLMProvider',
    'OpenAIClient',
    'GeminiClient',
    'GoogleCalendarClient',
    'EmailService',
    'email_service'
]