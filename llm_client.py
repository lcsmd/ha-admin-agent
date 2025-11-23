"""
Home Assistant AI Admin Agent - LLM Client (OpenAI/Ollama)
Created by Lawrence C. Sullivan, M.D. (c) 2025
"""

from typing import List, Dict, Any, Optional, Callable
import json
from openai import OpenAI


class LLMClient:
    def __init__(self, provider: str, model: str, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.provider = provider.lower()
        self.model = model
        
        if self.provider == "openai":
            self.client = OpenAI(api_key=api_key)
        elif self.provider == "ollama":
            self.client = OpenAI(
                base_url=base_url or "http://localhost:11434/v1",
                api_key="ollama"
            )
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def chat(
        self, 
        messages: List[Dict[str, str]], 
        tools: Optional[List[Dict]] = None,
        tool_choice: str = "auto"
    ) -> Dict[str, Any]:
        kwargs = {
            "model": self.model,
            "messages": messages,
        }
        
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = tool_choice
        
        try:
            response = self.client.chat.completions.create(timeout=60, **kwargs)
            return self._parse_response(response)
        except Exception as e:
            error_msg = f"LLM request failed: {str(e)}"
            print(f"LLM Client Error: {error_msg}")
            # Provide more specific error messages
            if "rate_limit" in str(e).lower():
                raise Exception("Rate limit exceeded. Please wait a moment and try again.")
            elif "api_key" in str(e).lower() or "authentication" in str(e).lower():
                raise Exception("API authentication failed. Please check your API key configuration.")
            elif "timeout" in str(e).lower():
                raise Exception("Request timed out. The AI service may be experiencing high load. Please try again.")
            elif "model" in str(e).lower() and "not found" in str(e).lower():
                raise Exception(f"Model '{self.model}' not found. Please check your model configuration.")
            else:
                raise Exception(error_msg)
    
    def _parse_response(self, response) -> Dict[str, Any]:
        message = response.choices[0].message
        
        result = {
            "content": message.content,
            "role": message.role,
            "tool_calls": [],
            "tool_calls_raw": []  # Keep original for API
        }
        
        if hasattr(message, 'tool_calls') and message.tool_calls:
            for tool_call in message.tool_calls:
                # Parsed version for our use
                result["tool_calls"].append({
                    "id": tool_call.id,
                    "type": tool_call.type,
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": json.loads(tool_call.function.arguments)
                    }
                })
                # Raw version for sending back to API
                result["tool_calls_raw"].append({
                    "id": tool_call.id,
                    "type": tool_call.type,
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments  # Keep as string
                    }
                })
        
        return result
