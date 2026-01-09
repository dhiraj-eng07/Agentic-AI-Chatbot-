from agents.base_agent import BaseAgent
from core.config import LLMProvider
from core.models import Meeting
from integrations.google_calendar import GoogleCalendarClient
from typing import Dict, Any
from datetime import datetime, timedelta
import json

class SchedulingAgent(BaseAgent):
    def __init__(self, llm_provider: LLMProvider = None):
        super().__init__(llm_provider)
        self.calendar_client = GoogleCalendarClient()
    
    def can_handle(self, intent: str) -> bool:
        return intent in ["schedule_meeting", "reschedule_meeting", "cancel_meeting", "get_schedule"]
    
    async def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        intent = task.get("intent", "schedule_meeting")
        
        if intent == "schedule_meeting":
            return await self.schedule_meeting(task)
        elif intent == "get_schedule":
            return await self.get_schedule(task)
        elif intent == "reschedule_meeting":
            return await self.reschedule_meeting(task)
        elif intent == "cancel_meeting":
            return await self.cancel_meeting(task)
    
    async def schedule_meeting(self, task: Dict[str, Any]) -> Dict[str, Any]:
        # Extract meeting details from natural language
        meeting_details = await self._extract_meeting_details(task.get("message", ""))
        
        # Create meeting in database
        meeting = Meeting(
            title=meeting_details.get("title"),
            description=meeting_details.get("description"),
            date_time=meeting_details.get("date_time"),
            duration=meeting_details.get("duration", 60),
            participants=meeting_details.get("participants", []),
            location=meeting_details.get("location"),
            owner_id=task.get("user_id")
        )
        
        self.db.add(meeting)
        self.db.commit()
        
        # Create calendar event
        if task.get("create_calendar_event", True):
            calendar_event = await self.calendar_client.create_event(
                meeting_details,
                task.get("user_id")
            )
            
            if calendar_event:
                meeting.calendar_event_id = calendar_event.get("id")
                meeting.meeting_link = calendar_event.get("hangoutLink")
                self.db.commit()
        
        return {
            "success": True,
            "meeting": {
                "id": meeting.id,
                "title": meeting.title,
                "date_time": meeting.date_time.isoformat(),
                "participants": meeting.participants,
                "calendar_event_id": meeting.calendar_event_id
            },
            "requires_followup": True
        }
    
    async def get_schedule(self, task: Dict[str, Any]) -> Dict[str, Any]:
        user_id = task.get("user_id")
        start_date = task.get("start_date")
        end_date = task.get("end_date")
        
        # Query meetings
        query = self.db.query(Meeting).filter(Meeting.owner_id == user_id)
        
        if start_date:
            query = query.filter(Meeting.date_time >= start_date)
        if end_date:
            query = query.filter(Meeting.date_time <= end_date)
        
        meetings = query.order_by(Meeting.date_time).all()
        
        # Format response
        formatted_meetings = []
        for meeting in meetings:
            formatted_meetings.append({
                "id": meeting.id,
                "title": meeting.title,
                "date_time": meeting.date_time.isoformat(),
                "duration": meeting.duration,
                "participants": meeting.participants,
                "status": meeting.status
            })
        
        return {
            "success": True,
            "meetings": formatted_meetings,
            "count": len(formatted_meetings)
        }
    
    async def _extract_meeting_details(self, message: str) -> Dict[str, Any]:
        """
        Extract structured meeting details from natural language
        """
        prompt = f"""Extract meeting details from this message:
        
        "{message}"
        
        Extract:
        1. Meeting title/subject
        2. Date and time (convert to ISO format)
        3. Duration in minutes
        4. Participants (list of email addresses)
        5. Location (physical or virtual)
        6. Description/agenda
        
        Return as JSON object."""
        
        schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "date_time": {"type": "string"},
                "duration": {"type": "integer"},
                "participants": {"type": "array", "items": {"type": "string"}},
                "location": {"type": "string"},
                "description": {"type": "string"}
            },
            "required": ["title", "date_time"]
        }
        
        return await self.llm.generate_structured_output(prompt, schema)
    
    async def reschedule_meeting(self, task: Dict[str, Any]) -> Dict[str, Any]:
        # Implementation for rescheduling
        pass
    
    async def cancel_meeting(self, task: Dict[str, Any]) -> Dict[str, Any]:
        # Implementation for cancellation
        pass