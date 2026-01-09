import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta
import json

from agents.orchestrator import OrchestratorAgent
from agents.meeting_summarizer import MeetingSummarizerAgent
from agents.scheduling_agent import SchedulingAgent
from agents.data_retrieval_agent import DataRetrievalAgent
from core.config import LLMProvider
from core.models import Meeting, Task, User
from core.database import SessionLocal

@pytest.fixture
def mock_db_session():
    """Mock database session"""
    session = MagicMock(spec=SessionLocal)
    session.query = MagicMock()
    session.add = MagicMock()
    session.commit = MagicMock()
    session.close = MagicMock()
    return session

@pytest.fixture
def mock_llm():
    """Mock LLM client"""
    llm = AsyncMock()
    llm.generate_chat_completion = AsyncMock()
    llm.generate_structured_output = AsyncMock()
    return llm

@pytest.fixture
def test_user():
    """Test user fixture"""
    return User(
        id="test-user-123",
        email="test@example.com",
        full_name="Test User",
        is_active=True
    )

@pytest.fixture
def test_meeting():
    """Test meeting fixture"""
    return Meeting(
        id="test-meeting-123",
        title="Test Meeting",
        date_time=datetime.utcnow() + timedelta(days=1),
        participants=["user1@example.com", "user2@example.com"],
        owner_id="test-user-123"
    )

class TestOrchestratorAgent:
    @pytest.mark.asyncio
    async def test_intent_detection(self, mock_llm):
        """Test intent detection"""
        agent = OrchestratorAgent()
        agent.llm = mock_llm
        
        # Mock LLM response
        mock_llm.generate_chat_completion.return_value = "summarize_meeting"
        
        intent = await agent._detect_intent("Please summarize my meeting")
        
        assert intent == "summarize_meeting"
        mock_llm.generate_chat_completion.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_agent_selection(self):
        """Test agent selection based on intent"""
        agent = OrchestratorAgent()
        
        # Test meeting summarizer selection
        selected = await agent._select_agent("summarize_meeting", {})
        assert selected.__class__.__name__ == "MeetingSummarizerAgent"
        
        # Test scheduling agent selection
        selected = await agent._select_agent("schedule_meeting", {})
        assert selected.__class__.__name__ == "SchedulingAgent"
        
        # Test fallback to data retrieval
        selected = await agent._select_agent("unknown_intent", {})
        assert selected.__class__.__name__ == "DataRetrievalAgent"
    
    @pytest.mark.asyncio
    async def test_execute_with_valid_intent(self, mock_llm):
        """Test execute method with valid intent"""
        agent = OrchestratorAgent()
        agent.llm = mock_llm
        
        # Mock intent detection
        with patch.object(agent, '_detect_intent', AsyncMock(return_value="get_meetings")):
            # Mock agent execution
            with patch.object(agent.agents["data_retrieval"], 'execute', 
                            AsyncMock(return_value={"success": True, "data": []})):
                
                result = await agent.execute({
                    "message": "Show my meetings",
                    "user_id": "test-user-123"
                })
                
                assert result["success"] is True
                assert result["intent"] == "get_meetings"
                assert result["agent"] == "DataRetrievalAgent"

class TestMeetingSummarizerAgent:
    @pytest.mark.asyncio
    async def test_can_handle(self):
        """Test intent handling capability"""
        agent = MeetingSummarizerAgent()
        
        assert agent.can_handle("summarize_meeting") is True
        assert agent.can_handle("process_transcript") is True
        assert agent.can_handle("unknown_intent") is False
    
    @pytest.mark.asyncio
    async def test_generate_summary(self, mock_llm):
        """Test meeting summary generation"""
        agent = MeetingSummarizerAgent()
        agent.llm = mock_llm
        
        # Mock LLM response
        mock_response = {
            "summary": "Meeting summary",
            "key_points": ["Point 1", "Point 2"],
            "decisions": ["Decision 1"],
            "action_items": [
                {
                    "description": "Task 1",
                    "responsible": "user@example.com",
                    "deadline": "2024-01-15"
                }
            ],
            "next_steps": ["Next step 1"]
        }
        
        mock_llm.generate_structured_output.return_value = mock_response
        
        transcript = "Meeting transcript here..."
        result = await agent._generate_summary(transcript)
        
        assert result["summary"] == "Meeting summary"
        assert len(result["key_points"]) == 2
        assert len(result["action_items"]) == 1
        mock_llm.generate_structured_output.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_extract_structured_data(self, mock_llm):
        """Test structured data extraction"""
        agent = MeetingSummarizerAgent()
        agent.llm = mock_llm
        
        # Mock LLM response
        mock_response = {
            "action_items": [
                {
                    "task": "Complete report",
                    "assignee": "john@example.com",
                    "deadline": "2024-01-20",
                    "priority": "high"
                }
            ],
            "decisions": ["Use new framework"],
            "dates": ["2024-01-20"],
            "people": ["John", "Jane"],
            "topics": ["Project planning", "Budget"]
        }
        
        mock_llm.generate_structured_output.return_value = mock_response
        
        transcript = "Meeting about project planning..."
        result = await agent._extract_structured_data(transcript)
        
        assert len(result["action_items"]) == 1
        assert result["action_items"][0]["task"] == "Complete report"
        assert "decisions" in result
        assert "dates" in result

class TestSchedulingAgent:
    @pytest.mark.asyncio
    async def test_extract_meeting_details(self, mock_llm):
        """Test meeting details extraction from natural language"""
        agent = SchedulingAgent()
        agent.llm = mock_llm
        
        # Mock LLM response
        mock_response = {
            "title": "Team Sync",
            "date_time": "2024-01-15T10:00:00",
            "duration": 60,
            "participants": ["team@example.com"],
            "location": "Conference Room A",
            "description": "Weekly team sync meeting"
        }
        
        mock_llm.generate_structured_output.return_value = mock_response
        
        message = "Schedule a team sync tomorrow at 10 AM in Conference Room A"
        result = await agent._extract_meeting_details(message)
        
        assert result["title"] == "Team Sync"
        assert result["duration"] == 60
        assert "participants" in result
        mock_llm.generate_structured_output.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_schedule(self, mock_db_session):
        """Test schedule retrieval"""
        agent = SchedulingAgent()
        agent.db = mock_db_session
        
        # Mock query response
        mock_meetings = [
            MagicMock(spec=Meeting, **{
                "id": "meeting-1",
                "title": "Meeting 1",
                "date_time": datetime.utcnow() + timedelta(hours=1),
                "duration": 30,
                "participants": ["user1@example.com"],
                "status": "scheduled"
            })
        ]
        
        mock_query = MagicMock()
        mock_query.filter = MagicMock(return_value=mock_query)
        mock_query.order_by = MagicMock(return_value=mock_meetings)
        mock_db_session.query.return_value = mock_query
        
        result = await agent.get_schedule({
            "user_id": "test-user-123",
            "start_date": datetime.utcnow(),
            "end_date": datetime.utcnow() + timedelta(days=7)
        })
        
        assert result["success"] is True
        assert len(result["meetings"]) == 1
        assert result["count"] == 1

class TestDataRetrievalAgent:
    @pytest.mark.asyncio
    async def test_get_meetings(self, mock_db_session):
        """Test meetings retrieval"""
        agent = DataRetrievalAgent()
        agent.db = mock_db_session
        
        # Mock query response
        mock_meetings = [
            MagicMock(spec=Meeting, **{
                "id": "meeting-1",
                "title": "Meeting 1",
                "date_time": datetime.utcnow(),
                "duration": 60,
                "participants": ["user1@example.com"],
                "status": "scheduled"
            })
        ]
        
        mock_query = MagicMock()
        mock_query.filter = MagicMock(return_value=mock_query)
        mock_query.order_by = MagicMock(return_value=mock_meetings)
        mock_db_session.query.return_value = mock_query
        
        result = await agent.get_meetings("test-user-123", {"upcoming": True})
        
        assert result["success"] is True
        assert "meetings" in result["data"]
        assert result["data"]["count"] == 1
    
    @pytest.mark.asyncio
    async def test_get_tasks(self, mock_db_session):
        """Test tasks retrieval"""
        agent = DataRetrievalAgent()
        agent.db = mock_db_session
        
        # Mock query response
        mock_tasks = [
            MagicMock(spec=Task, **{
                "id": "task-1",
                "title": "Task 1",
                "description": "Description",
                "priority": "high",
                "status": "pending",
                "due_date": datetime.utcnow() + timedelta(days=1),
                "meeting": MagicMock(title="Related Meeting")
            })
        ]
        
        mock_query = MagicMock()
        mock_query.filter = MagicMock(return_value=mock_query)
        mock_query.order_by = MagicMock(return_value=mock_tasks)
        mock_db_session.query.return_value = mock_query
        
        result = await agent.get_tasks("test-user-123", {"status": "pending"})
        
        assert result["success"] is True
        assert "tasks" in result["data"]
        assert result["data"]["count"] == 1
    
    @pytest.mark.asyncio
    async def test_get_daily_summary(self, mock_llm, mock_db_session):
        """Test daily summary generation"""
        agent = DataRetrievalAgent()
        agent.llm = mock_llm
        agent.db = mock_db_session
        
        # Mock LLM response
        mock_llm.generate_chat_completion.return_value = "Your daily summary..."
        
        # Mock queries
        mock_db_session.query.return_value.filter.return_value.all.side_effect = [
            [],  # No meetings today
            []   # No pending tasks
        ]
        
        result = await agent.get_daily_summary("test-user-123", {})
        
        assert result["success"] is True
        assert "summary" in result["data"]
        assert result["data"]["meetings_count"] == 0
        mock_llm.generate_chat_completion.assert_called_once()

@pytest.mark.asyncio
async def test_agent_factory_pattern():
    """Test that different LLM providers can be used"""
    # Test with OpenAI
    openai_agent = OrchestratorAgent(llm_provider=LLMProvider.OPENAI)
    assert openai_agent.llm.__class__.__name__ == "OpenAIClient"
    
    # Test with Gemini
    gemini_agent = OrchestratorAgent(llm_provider=LLMProvider.GEMINI)
    assert gemini_agent.llm.__class__.__name__ == "GeminiClient"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])