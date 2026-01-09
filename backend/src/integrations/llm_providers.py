from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from enum import Enum
import openai
import google.generativeai as genai
from core.config import settings, LLMProvider
import logging

logger = logging.getLogger(__name__)

class LLMBase(ABC):
    @abstractmethod
    async def generate_chat_completion(self, messages: List[Dict[str, str]], **kwargs) -> str:
        pass
    
    @abstractmethod
    async def generate_structured_output(self, prompt: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        pass

class OpenAIClient(LLMBase):
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
    async def generate_chat_completion(self, messages: List[Dict[str, str]], **kwargs) -> str:
        try:
            response = await self.client.chat.completions.create(
                model=kwargs.get("model", settings.OPENAI_MODEL),
                messages=messages,
                temperature=kwargs.get("temperature", 0.7),
                max_tokens=kwargs.get("max_tokens", 1000)
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    async def generate_structured_output(self, prompt: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        system_prompt = f"""Generate a JSON response following this schema: {schema}
        Return only valid JSON, no additional text."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        response = await self.generate_chat_completion(
            messages=messages,
            temperature=0.1
        )
        
        # Parse JSON response
        import json
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse OpenAI response as JSON: {response}")
            raise

class GeminiClient(LLMBase):
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        
    async def generate_chat_completion(self, messages: List[Dict[str, str]], **kwargs) -> str:
        try:
            # Convert OpenAI format to Gemini format
            gemini_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    gemini_messages.append({"role": "user", "parts": [msg["content"]]})
                    gemini_messages.append({"role": "model", "parts": ["Understood."]})
                else:
                    gemini_messages.append({"role": msg["role"], "parts": [msg["content"]]})
            
            chat = self.model.start_chat(history=gemini_messages[:-1])
            response = await chat.send_message_async(gemini_messages[-1]["parts"][0])
            return response.text
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise
    
    async def generate_structured_output(self, prompt: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        structured_prompt = f"""Generate a JSON response following this exact schema:
        {schema}
        
        For this request:
        {prompt}
        
        Return ONLY the JSON object, no additional text or markdown."""
        
        response = await self.generate_chat_completion(
            messages=[{"role": "user", "content": structured_prompt}],
            temperature=0.1
        )
        
        # Clean response and parse JSON
        import json
        import re
        
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
        else:
            json_str = response
            
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse Gemini response as JSON: {response}")
            raise

class LLMFactory:
    _clients = {}
    
    @classmethod
    def get_client(cls, provider: LLMProvider = None) -> LLMBase:
        if provider is None:
            provider = settings.DEFAULT_LLM_PROVIDER
        
        if provider not in cls._clients:
            if provider == LLMProvider.OPENAI:
                cls._clients[provider] = OpenAIClient()
            elif provider == LLMProvider.GEMINI:
                cls._clients[provider] = GeminiClient()
            else:
                raise ValueError(f"Unsupported LLM provider: {provider}")
        
        return cls._clients[provider]