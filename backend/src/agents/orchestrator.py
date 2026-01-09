from agents.base_agent import BaseAgent
from agents.meeting_summarizer import MeetingSummarizerAgent
from agents.scheduling_agent import SchedulingAgent
from agents.reminder_agent import ReminderAgent
from agents.data_retrieval_agent import DataRetrievalAgent
from agents.notification_agent import NotificationAgent
from core.config import LLMProvider
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class OrchestratorAgent(BaseAgent):
    def __init__(self, llm_provider: LLMProvider = None):
        super().__init__(llm_provider)
        self.agents = {
            "summarizer": MeetingSummarizerAgent(llm_provider),
            "scheduler": SchedulingAgent(llm_provider),
            "reminder": ReminderAgent(llm_provider),
            "data_retrieval": DataRetrievalAgent(llm_provider),
            "notification": NotificationAgent(llm_provider)
        }
    
    def can_handle(self, intent: str) -> bool:
        return True  # Orchestrator handles all intents
    
    async def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Route task to appropriate agent and orchestrate execution
        """
        # Detect intent
        intent = await self._detect_intent(task.get("message", ""))
        
        # Select agent
        selected_agent = await self._select_agent(intent, task)
        
        if not selected_agent:
            return {
                "success": False,
                "error": f"No agent can handle intent: {intent}",
                "suggestions": await self._get_suggestions(intent)
            }
        
        # Execute agent
        try:
            result = await selected_agent.execute(task, context)
            
            # Check if follow-up actions needed
            if result.get("requires_followup"):
                await self._handle_followup(result, context)
            
            return {
                "success": True,
                "intent": intent,
                "agent": selected_agent.__class__.__name__,
                "result": result,
                "suggestions": await self._get_followup_suggestions(result)
            }
            
        except Exception as e:
            logger.error(f"Agent execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "intent": intent,
                "agent": selected_agent.__class__.__name__
            }
    
    async def _detect_intent(self, message: str) -> str:
        """
        Use LLM to detect user intent
        """
        prompt = f"""Analyze this user message and determine the intent:
        
        Message: "{message}"
        
        Possible intents:
        - summarize_meeting: Request to summarize a meeting or transcript
        - schedule_meeting: Request to schedule a new meeting
        - get_schedule: Request to view upcoming meetings
        - set_reminder: Request to set a reminder
        - create_task: Request to create a new task
        - get_tasks: Request to view tasks
        - send_notification: Request to send notifications
        - general_query: General question or conversation
        
        Return only the intent name as a string."""
        
        response = await self.llm.generate_chat_completion([
            {"role": "system", "content": "You are an intent detection system. Return only the intent name."},
            {"role": "user", "content": prompt}
        ])
        
        return response.strip().lower()
    
    async def _select_agent(self, intent: str, task: Dict[str, Any]) -> BaseAgent:
        """
        Select appropriate agent for the intent
        """
        for agent_name, agent in self.agents.items():
            if agent.can_handle(intent):
                return agent
        
        # If no agent can handle directly, use data retrieval as fallback
        return self.agents.get("data_retrieval")
    
    async def _get_suggestions(self, intent: str) -> List[str]:
        """
        Get suggestions for the user based on intent
        """
        suggestions = {
            "summarize_meeting": [
                "Would you like me to extract action items from the meeting?",
                "Should I schedule follow-up meetings based on the discussion?"
            ],
            "schedule_meeting": [
                "Would you like me to send invitations to participants?",
                "Should I set up reminders for this meeting?"
            ],
            "get_schedule": [
                "Would you like me to reschedule any meetings?",
                "Should I send you daily schedule summaries?"
            ]
        }
        
        return suggestions.get(intent, [])
    
    async def _get_followup_suggestions(self, result: Dict[str, Any]) -> List[str]:
        """
        Generate follow-up suggestions based on agent result
        """
        # This would use LLM to generate contextual suggestions
        return []
    
    async def _handle_followup(self, result: Dict[str, Any], context: Dict[str, Any]):
        """
        Handle any required follow-up actions
        """
        pass