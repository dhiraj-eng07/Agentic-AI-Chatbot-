from agents.base_agent import BaseAgent
from core.config import LLMProvider
from core.models import Meeting, Task
from typing import Dict, Any, List
from datetime import datetime, timedelta

class DataRetrievalAgent(BaseAgent):
    def can_handle(self, intent: str) -> bool:
        return intent in ["get_meetings", "get_tasks", "get_summary", "general_query"]
    
    async def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        intent = task.get("intent", "general_query")
        user_id = task.get("user_id")
        
        if intent == "get_meetings":
            return await self.get_meetings(user_id, task)
        elif intent == "get_tasks":
            return await self.get_tasks(user_id, task)
        elif intent == "get_summary":
            return await self.get_daily_summary(user_id, task)
        else:
            return await self.handle_general_query(task.get("message", ""), user_id)
    
    async def get_meetings(self, user_id: str, filters: Dict[str, Any]) -> Dict[str, Any]:
        query = self.db.query(Meeting).filter(Meeting.owner_id == user_id)
        
        # Apply filters
        if filters.get("upcoming"):
            query = query.filter(Meeting.date_time >= datetime.utcnow())
        
        if filters.get("date_range"):
            start_date = filters["date_range"].get("start")
            end_date = filters["date_range"].get("end")
            if start_date:
                query = query.filter(Meeting.date_time >= start_date)
            if end_date:
                query = query.filter(Meeting.date_time <= end_date)
        
        meetings = query.order_by(Meeting.date_time).all()
        
        return {
            "success": True,
            "data": {
                "meetings": [
                    {
                        "id": m.id,
                        "title": m.title,
                        "date_time": m.date_time.isoformat(),
                        "duration": m.duration,
                        "participants": m.participants,
                        "status": m.status
                    } for m in meetings
                ],
                "count": len(meetings)
            }
        }
    
    async def get_tasks(self, user_id: str, filters: Dict[str, Any]) -> Dict[str, Any]:
        query = self.db.query(Task).filter(Task.assigned_to == user_id)
        
        if filters.get("status"):
            query = query.filter(Task.status == filters["status"])
        
        if filters.get("priority"):
            query = query.filter(Task.priority == filters["priority"])
        
        tasks = query.order_by(Task.due_date).all()
        
        return {
            "success": True,
            "data": {
                "tasks": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "description": t.description,
                        "priority": t.priority,
                        "status": t.status,
                        "due_date": t.due_date.isoformat() if t.due_date else None,
                        "meeting_title": t.meeting.title if t.meeting else None
                    } for t in tasks
                ],
                "count": len(tasks)
            }
        }
    
    async def get_daily_summary(self, user_id: str, filters: Dict[str, Any]) -> Dict[str, Any]:
        today = datetime.utcnow().date()
        
        # Get today's meetings
        meetings = self.db.query(Meeting).filter(
            Meeting.owner_id == user_id,
            Meeting.date_time >= today,
            Meeting.date_time < today + timedelta(days=1)
        ).all()
        
        # Get pending tasks
        tasks = self.db.query(Task).filter(
            Task.assigned_to == user_id,
            Task.status == "pending",
            Task.due_date <= today + timedelta(days=7)
        ).all()
        
        # Generate summary using LLM
        summary_prompt = f"""Generate a daily summary for the user:
        
        Today's Meetings ({len(meetings)}):
        {[f"{m.title} at {m.date_time.time()}" for m in meetings]}
        
        Upcoming Tasks ({len(tasks)}):
        {[f"{t.title} (Due: {t.due_date.date() if t.due_date else 'No deadline'})" for t in tasks]}
        
        Provide a concise, friendly summary with suggestions."""
        
        summary = await self.llm.generate_chat_completion([
            {"role": "system", "content": "You are a helpful productivity assistant."},
            {"role": "user", "content": summary_prompt}
        ])
        
        return {
            "success": True,
            "data": {
                "summary": summary,
                "meetings_count": len(meetings),
                "tasks_count": len(tasks),
                "meetings": [
                    {
                        "title": m.title,
                        "time": m.date_time.time().isoformat(),
                        "duration": m.duration
                    } for m in meetings
                ],
                "priority_tasks": [
                    {
                        "title": t.title,
                        "due_date": t.due_date.date().isoformat() if t.due_date else None,
                        "priority": t.priority
                    } for t in tasks if t.priority in ["high", "critical"]
                ]
            }
        }
    
    async def handle_general_query(self, message: str, user_id: str) -> Dict[str, Any]:
        """
        Handle general queries using RAG (Retrieval Augmented Generation)
        """
        # Retrieve relevant data from database
        relevant_data = await self._retrieve_relevant_data(message, user_id)
        
        # Generate response using LLM with retrieved context
        prompt = f"""Answer the user's question based on the following context:
        
        User Query: "{message}"
        
        Context from user's data:
        {relevant_data}
        
        If you don't have enough information, ask clarifying questions.
        Be helpful and concise."""
        
        response = await self.llm.generate_chat_completion([
            {"role": "system", "content": "You are a helpful AI assistant."},
            {"role": "user", "content": prompt}
        ])
        
        return {
            "success": True,
            "data": {
                "response": response,
                "sources": relevant_data.get("sources", [])
            }
        }
    
    async def _retrieve_relevant_data(self, query: str, user_id: str) -> Dict[str, Any]:
        """
        Retrieve relevant data from database based on query
        """
        # This would use vector embeddings for semantic search
        # For now, simple keyword matching
        
        import re
        keywords = re.findall(r'\w+', query.lower())
        
        results = {
            "meetings": [],
            "tasks": [],
            "sources": []
        }
        
        # Search meetings
        meetings = self.db.query(Meeting).filter(
            Meeting.owner_id == user_id
        ).all()
        
        for meeting in meetings:
            meeting_text = f"{meeting.title} {meeting.description or ''}".lower()
            if any(keyword in meeting_text for keyword in keywords if len(keyword) > 3):
                results["meetings"].append({
                    "title": meeting.title,
                    "date": meeting.date_time.date().isoformat(),
                    "summary": meeting.summary[:100] if meeting.summary else None
                })
                results["sources"].append(f"Meeting: {meeting.title}")
        
        # Search tasks
        tasks = self.db.query(Task).filter(
            Task.assigned_to == user_id
        ).all()
        
        for task in tasks:
            task_text = f"{task.title} {task.description or ''}".lower()
            if any(keyword in task_text for keyword in keywords if len(keyword) > 3):
                results["tasks"].append({
                    "title": task.title,
                    "status": task.status,
                    "due_date": task.due_date.date().isoformat() if task.due_date else None
                })
                results["sources"].append(f"Task: {task.title}")
        
        return results