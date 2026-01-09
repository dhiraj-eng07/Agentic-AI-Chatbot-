from agents.base_agent import BaseAgent
from core.config import LLMProvider
from core.models import Task
from typing import Dict, Any, List
import json
from datetime import datetime, timedelta

class MeetingSummarizerAgent(BaseAgent):
    def can_handle(self, intent: str) -> bool:
        return intent in ["summarize_meeting", "process_transcript", "extract_action_items"]
    
    async def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Summarize meeting transcript and extract key information
        """
        meeting_id = task.get("meeting_id")
        transcript = task.get("transcript")
        audio_file = task.get("audio_file")
        
        if audio_file:
            # Convert audio to text (would integrate with speech-to-text service)
            transcript = await self._transcribe_audio(audio_file)
        
        # Generate summary using LLM
        summary = await self._generate_summary(transcript)
        
        # Extract structured information
        structured_data = await self._extract_structured_data(transcript)
        
        # Update meeting record
        from core.database import get_database
        db = get_database()
        
        await db.meetings.update_one(
            {"_id": meeting_id},
            {
                "$set": {
                    "transcript": transcript,
                    "summary": summary.get("summary"),
                    "key_points": summary.get("key_points", []),
                    "action_items": structured_data.get("action_items", []),
                    "decisions_made": structured_data.get("decisions", []),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        # Create tasks from action items
        await self._create_tasks_from_action_items(
            meeting_id, 
            structured_data.get("action_items", []),
            task.get("user_id")
        )
        
        # Log execution
        await self.log_execution(
            user_id=task.get("user_id"),
            task=task,
            result={"summary": summary, "structured_data": structured_data},
            agent_name="MeetingSummarizerAgent"
        )
        
        return {
            "success": True,
            "summary": summary,
            "structured_data": structured_data,
            "meeting_id": meeting_id
        }
    
    async def _generate_summary(self, transcript: str) -> Dict[str, Any]:
        prompt = f"""Please provide a comprehensive summary of this meeting transcript:
        
        {transcript}
        
        Provide:
        1. A concise overall summary (2-3 paragraphs)
        2. Key discussion points (bullet points)
        3. Important decisions made
        4. Action items with responsible persons
        5. Next steps
        
        Format the response as JSON with keys: summary, key_points, decisions, action_items, next_steps"""
        
        schema = {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "key_points": {"type": "array", "items": {"type": "string"}},
                "decisions": {"type": "array", "items": {"type": "string"}},
                "action_items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "description": {"type": "string"},
                            "responsible": {"type": "string"},
                            "deadline": {"type": "string"}
                        }
                    }
                },
                "next_steps": {"type": "array", "items": {"type": "string"}}
            }
        }
        
        return await self.llm.generate_structured_output(prompt, schema)
    
    async def _extract_structured_data(self, transcript: str) -> Dict[str, Any]:
        prompt = f"""Extract structured information from this meeting transcript:
        
        {transcript}
        
        Extract:
        1. Action items (who, what, when)
        2. Decisions made
        3. Important dates mentioned
        4. People mentioned
        5. Topics discussed"""
        
        schema = {
            "type": "object",
            "properties": {
                "action_items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "task": {"type": "string"},
                            "assignee": {"type": "string"},
                            "deadline": {"type": "string"},
                            "priority": {"type": "string"}
                        }
                    }
                },
                "decisions": {"type": "array", "items": {"type": "string"}},
                "dates": {"type": "array", "items": {"type": "string"}},
                "people": {"type": "array", "items": {"type": "string"}},
                "topics": {"type": "array", "items": {"type": "string"}}
            }
        }
        
        return await self.llm.generate_structured_output(prompt, schema)
    
    async def _create_tasks_from_action_items(self, meeting_id: str, action_items: List[Dict[str, Any]], user_id: str):
        for item in action_items:
            # Find user by email
            from core.database import get_database
            db = get_database()
            
            assigned_user = await db.users.find_one({"email": item.get("assignee")})
            
            task = Task(
                title=item.get("task", "Follow-up task"),
                description=f"From meeting",
                assigned_to=assigned_user.get("_id") if assigned_user else user_id,
                due_date=self._parse_date(item.get("deadline")),
                meeting_id=meeting_id,
                priority=item.get("priority", "medium")
            )
            
            await task.insert()
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        # Simple date parsing - in production, use dateutil.parser
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except:
            return None
    
    async def _transcribe_audio(self, audio_file: Any) -> str:
        # Integrate with speech-to-text service (Google Speech-to-Text, Whisper, etc.)
        # This is a placeholder implementation
        return "Transcribed text from audio file"