from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Dict, Any
from datetime import datetime

from core.auth import get_current_user
from core.models import User, Meeting, Task, ChatSession
from agents.orchestrator import OrchestratorAgent
from core.config import LLMProvider

router = APIRouter()
security = HTTPBearer()

@router.post("/chat/send")
async def send_message(
    request: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """
    Send a message to the chatbot (REST alternative to WebSocket)
    """
    message = request.get("message")
    llm_provider = request.get("llm_provider", "openai")
    session_id = request.get("session_id")
    
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    # Get or create chat session
    if not session_id:
        session = ChatSession(
            user_id=current_user.id,
            title=message[:50],
            llm_provider=llm_provider
        )
        await session.insert()
        session_id = str(session.id)
    else:
        from core.database import get_database
        db = get_database()
        
        session_data = await db.chat_sessions.find_one({
            "_id": session_id,
            "user_id": current_user.id
        })
        
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")
    
    # Process message
    orchestrator = OrchestratorAgent(llm_provider=LLMProvider(llm_provider))
    
    task = {
        "message": message,
        "user_id": str(current_user.id),
        "session_id": session_id,
        "llm_provider": llm_provider
    }
    
    result = await orchestrator.execute(task)
    
    # Save messages
    from core.models import ChatMessage
    
    user_msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=message
    )
    
    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=str(result.get("result", {}).get("data", {})),
        metadata={
            "agent": result.get("agent"),
            "intent": result.get("intent")
        }
    )
    
    await user_msg.insert()
    await assistant_msg.insert()
    
    return {
        "success": True,
        "session_id": session_id,
        "response": result.get("result", {}).get("data", {}),
        "agent": result.get("agent"),
        "suggestions": result.get("suggestions", [])
    }

@router.get("/meetings")
async def get_meetings(
    upcoming: bool = True,
    current_user: User = Depends(get_current_user)
):
    """
    Get user's meetings
    """
    from core.database import get_database
    db = get_database()
    
    query = {"organizer_id": current_user.id}
    
    if upcoming:
        query["date_time"] = {"$gte": datetime.utcnow()}
    
    meetings = await db.meetings.find(query).sort("date_time", 1).to_list(100)
    
    return {
        "success": True,
        "meetings": meetings,
        "count": len(meetings)
    }

@router.post("/meetings/{meeting_id}/summarize")
async def summarize_meeting(
    meeting_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Trigger meeting summarization
    """
    from core.database import get_database
    db = get_database()
    
    meeting_data = await db.meetings.find_one({
        "_id": meeting_id,
        "organizer_id": current_user.id
    })
    
    if not meeting_data:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    if not meeting_data.get("transcript"):
        raise HTTPException(status_code=400, detail="No transcript available")
    
    # Use meeting summarizer agent
    from agents.meeting_summarizer import MeetingSummarizerAgent
    
    agent = MeetingSummarizerAgent()
    result = await agent.execute({
        "meeting_id": meeting_id,
        "transcript": meeting_data["transcript"]
    })
    
    # Update meeting with summary
    await db.meetings.update_one(
        {"_id": meeting_id},
        {
            "$set": {
                "summary": result.get("summary"),
                "key_points": result.get("structured_data", {}).get("key_points", []),
                "action_items": result.get("structured_data", {}).get("action_items", []),
                "decisions_made": result.get("structured_data", {}).get("decisions", []),
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    return {
        "success": True,
        "summary": result.get("summary"),
        "action_items": result.get("structured_data", {}).get("action_items", [])
    }

@router.get("/tasks")
async def get_tasks(
    status: str = None,
    priority: str = None,
    current_user: User = Depends(get_current_user)
):
    """
    Get user's tasks
    """
    from core.database import get_database
    db = get_database()
    
    query = {"assigned_to": current_user.id}
    
    if status:
        query["status"] = status
    
    if priority:
        query["priority"] = priority
    
    tasks = await db.tasks.find(query).sort("due_date", 1).to_list(100)
    
    return {
        "success": True,
        "tasks": tasks,
        "count": len(tasks)
    }

@router.get("/llm-providers")
async def get_llm_providers():
    """
    Get available LLM providers
    """
    return {
        "success": True,
        "providers": [
            {
                "id": "openai",
                "name": "OpenAI GPT",
                "models": ["gpt-4", "gpt-3.5-turbo"]
            },
            {
                "id": "gemini",
                "name": "Google Gemini",
                "models": ["gemini-pro", "gemini-pro-vision"]
            }
        ],
        "default": "openai"
    }