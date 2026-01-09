import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
import json
from datetime import datetime, timedelta

from integrations.llm_providers import LLMFactory, LLMProvider, OpenAIClient, GeminiClient
from integrations.google_calendar import GoogleCalendarClient
from integrations.email_service import EmailService
from core.config import settings

@pytest.fixture
def mock_openai_response():
    """Mock OpenAI response"""
    return {
        "choices": [{
            "message": {
                "content": "Test response from OpenAI"
            }
        }]
    }

@pytest.fixture
def mock_gemini_response():
    """Mock Gemini response"""
    return MagicMock(text="Test response from Gemini")

class TestLLMProviders:
    @pytest.mark.asyncio
    async def test_openai_client_initialization(self):
        """Test OpenAI client initialization"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            client = OpenAIClient()
            assert client.client is not None
    
    @pytest.mark.asyncio
    async def test_gemini_client_initialization(self):
        """Test Gemini client initialization"""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}):
            with patch('google.generativeai.configure'):
                with patch('google.generativeai.GenerativeModel'):
                    client = GeminiClient()
                    assert client.model is not None
    
    @pytest.mark.asyncio
    async def test_llm_factory_openai(self):
        """Test LLM factory for OpenAI"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            client = LLMFactory.get_client(LLMProvider.OPENAI)
            assert isinstance(client, OpenAIClient)
    
    @pytest.mark.asyncio
    async def test_llm_factory_gemini(self):
        """Test LLM factory for Gemini"""
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-key'}):
            with patch('google.generativeai.configure'):
                with patch('google.generativeai.GenerativeModel'):
                    client = LLMFactory.get_client(LLMProvider.GEMINI)
                    assert isinstance(client, GeminiClient)
    
    @pytest.mark.asyncio
    async def test_openai_chat_completion(self):
        """Test OpenAI chat completion"""
        client = OpenAIClient()
        client.client = AsyncMock()
        
        # Mock response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock(message=MagicMock(content="Test response"))]
        client.client.chat.completions.create = AsyncMock(return_value=mock_response)
        
        messages = [{"role": "user", "content": "Hello"}]
        response = await client.generate_chat_completion(messages)
        
        assert response == "Test response"
        client.client.chat.completions.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_openai_structured_output(self):
        """Test OpenAI structured output"""
        client = OpenAIClient()
        
        # Mock chat completion
        client.generate_chat_completion = AsyncMock(return_value='{"name": "Test", "value": 123}')
        
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "value": {"type": "integer"}
            }
        }
        
        result = await client.generate_structured_output("Test prompt", schema)
        
        assert result["name"] == "Test"
        assert result["value"] == 123
    
    @pytest.mark.asyncio
    async def test_gemini_chat_completion(self):
        """Test Gemini chat completion"""
        client = GeminiClient()
        client.model = MagicMock()
        
        # Mock chat
        mock_chat = MagicMock()
        mock_chat.send_message_async = AsyncMock(return_value=MagicMock(text="Gemini response"))
        client.model.start_chat = MagicMock(return_value=mock_chat)
        
        messages = [{"role": "user", "content": "Hello Gemini"}]
        response = await client.generate_chat_completion(messages)
        
        assert response == "Gemini response"
        client.model.start_chat.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_gemini_structured_output(self):
        """Test Gemini structured output"""
        client = GeminiClient()
        
        # Mock chat completion with JSON response
        client.generate_chat_completion = AsyncMock(
            return_value='{"status": "success", "data": {"id": 1}}'
        )
        
        schema = {
            "type": "object",
            "properties": {
                "status": {"type": "string"},
                "data": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"}
                    }
                }
            }
        }
        
        result = await client.generate_structured_output("Test", schema)
        
        assert result["status"] == "success"
        assert result["data"]["id"] == 1

class TestGoogleCalendarIntegration:
    @pytest.fixture
    def calendar_client(self):
        """Create Google Calendar client with mocks"""
        with patch('google.oauth2.credentials.Credentials'):
            with patch('googleapiclient.discovery.build'):
                client = GoogleCalendarClient()
                client.credentials = MagicMock()
                client.service = MagicMock()
                return client
    
    @pytest.mark.asyncio
    async def test_create_event(self, calendar_client):
        """Test calendar event creation"""
        # Mock API response
        mock_execute = MagicMock(return_value={
            "id": "event123",
            "summary": "Test Event",
            "start": {"dateTime": "2024-01-15T10:00:00"},
            "end": {"dateTime": "2024-01-15T11:00:00"},
            "hangoutLink": "https://meet.google.com/abc-defg-hij"
        })
        
        calendar_client.service.events.return_value.insert.return_value.execute = mock_execute
        
        event_data = {
            "title": "Test Event",
            "date_time": "2024-01-15T10:00:00",
            "duration": 60,
            "participants": ["test@example.com"],
            "description": "Test meeting"
        }
        
        result = await calendar_client.create_event(event_data, "user123")
        
        assert result["id"] == "event123"
        assert result["hangoutLink"] is not None
        calendar_client.service.events.return_value.insert.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_upcoming_events(self, calendar_client):
        """Test retrieval of upcoming events"""
        # Mock API response
        mock_events = {
            "items": [
                {
                    "id": "event1",
                    "summary": "Meeting 1",
                    "start": {"dateTime": "2024-01-15T10:00:00"},
                    "end": {"dateTime": "2024-01-15T11:00:00"}
                },
                {
                    "id": "event2",
                    "summary": "Meeting 2",
                    "start": {"dateTime": "2024-01-16T14:00:00"},
                    "end": {"dateTime": "2024-01-16T15:00:00"}
                }
            ]
        }
        
        mock_execute = MagicMock(return_value=mock_events)
        calendar_client.service.events.return_value.list.return_value.execute = mock_execute
        
        result = await calendar_client.get_upcoming_events("user123", max_results=10)
        
        assert len(result) == 2
        assert result[0]["summary"] == "Meeting 1"
        calendar_client.service.events.return_value.list.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_event(self, calendar_client):
        """Test event update"""
        # Mock API response
        mock_execute = MagicMock(return_value={
            "id": "event123",
            "summary": "Updated Event",
            "start": {"dateTime": "2024-01-15T11:00:00"}
        })
        
        calendar_client.service.events.return_value.update.return_value.execute = mock_execute
        
        result = await calendar_client.update_event(
            "event123",
            {"summary": "Updated Event"},
            "user123"
        )
        
        assert result["summary"] == "Updated Event"
        calendar_client.service.events.return_value.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_delete_event(self, calendar_client):
        """Test event deletion"""
        mock_execute = MagicMock()
        calendar_client.service.events.return_value.delete.return_value.execute = mock_execute
        
        result = await calendar_client.delete_event("event123", "user123")
        
        assert result is True
        calendar_client.service.events.return_value.delete.assert_called_once()

class TestEmailService:
    @pytest.fixture
    def email_service(self):
        """Create email service with mocks"""
        with patch('smtplib.SMTP'):
            service = EmailService()
            service.smtp_server = MagicMock()
            return service
    
    @pytest.mark.asyncio
    async def test_send_email(self, email_service):
        """Test email sending"""
        email_service.smtp_server.sendmail = MagicMock()
        
        result = await email_service.send_email(
            to="recipient@example.com",
            subject="Test Subject",
            body="Test Body",
            html_body="<p>Test Body</p>"
        )
        
        assert result is True
        email_service.smtp_server.sendmail.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_send_meeting_invite(self, email_service):
        """Test meeting invitation email"""
        email_service.send_email = AsyncMock(return_value=True)
        
        meeting_data = {
            "title": "Team Meeting",
            "date_time": datetime.utcnow() + timedelta(days=1),
            "duration": 60,
            "location": "Conference Room A",
            "description": "Weekly sync"
        }
        
        result = await email_service.send_meeting_invite(
            to=["team@example.com"],
            meeting_data=meeting_data,
            organizer="organizer@example.com"
        )
        
        assert result is True
        email_service.send_email.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_send_task_reminder(self, email_service):
        """Test task reminder email"""
        email_service.send_email = AsyncMock(return_value=True)
        
        task_data = {
            "title": "Complete Report",
            "due_date": datetime.utcnow() + timedelta(days=1),
            "priority": "high",
            "description": "Quarterly report completion"
        }
        
        result = await email_service.send_task_reminder(
            to="user@example.com",
            task_data=task_data
        )
        
        assert result is True
        email_service.send_email.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_send_notification(self, email_service):
        """Test notification email"""
        email_service.send_email = AsyncMock(return_value=True)
        
        result = await email_service.send_notification(
            to="user@example.com",
            notification_type="task_assigned",
            message="You have been assigned a new task",
            data={"task_id": "123", "task_title": "New Task"}
        )
        
        assert result is True
        email_service.send_email.assert_called_once()

@pytest.mark.asyncio
async def test_integration_error_handling():
    """Test error handling in integrations"""
    
    # Test OpenAI error handling
    with patch('openai.OpenAI') as mock_openai:
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")
        
        client = OpenAIClient()
        client.client = mock_openai.return_value
        
        with pytest.raises(Exception, match="API Error"):
            await client.generate_chat_completion([{"role": "user", "content": "Test"}])
    
    # Test Google Calendar error handling
    with patch('google.oauth2.credentials.Credentials'):
        with patch('googleapiclient.discovery.build') as mock_build:
            mock_service = MagicMock()
            mock_service.events.return_value.insert.return_value.execute.side_effect = Exception("Calendar Error")
            mock_build.return_value = mock_service
            
            client = GoogleCalendarClient()
            client.service = mock_service
            
            with pytest.raises(Exception, match="Calendar Error"):
                await client.create_event({"title": "Test"}, "user123")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])