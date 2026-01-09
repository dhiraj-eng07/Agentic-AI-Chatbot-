from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from integrations.llm_providers import LLMFactory, LLMProvider
from core.database import get_database
import logging

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    def __init__(self, llm_provider: LLMProvider = None):
        self.llm = LLMFactory.get_client(llm_provider)
        self.db = get_database()
        
    @abstractmethod
    async def execute(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute the agent's main task
        """
        pass
    
    @abstractmethod
    def can_handle(self, intent: str) -> bool:
        """
        Check if this agent can handle the given intent
        """
        pass
    
    async def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        Validate input data
        """
        return True
    
    async def log_execution(self, user_id: str, task: Dict[str, Any], result: Dict[str, Any], agent_name: str = None):
        """
        Log agent execution to database
        """
        try:
            from core.models import AgentExecutionLog
            
            agent_log = AgentExecutionLog(
                user_id=user_id,
                agent_name=agent_name or self.__class__.__name__,
                task_description=str(task),
                input_data=task,
                output_data=result,
                status="completed" if result.get("success") else "failed"
            )
            
            await agent_log.insert()
            logger.info(f"Agent execution logged: {agent_name or self.__class__.__name__}")
            
        except Exception as e:
            logger.error(f"Failed to log agent execution: {e}")