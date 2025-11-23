"""
Home Assistant AI Admin Agent - Configuration
Created by Lawrence C. Sullivan, M.D. (c) 2025
"""

import os
from dotenv import load_dotenv
from typing import Optional


class Config:
    def __init__(self):
        load_dotenv()
        
        self.ha_url = os.getenv("HA_URL")
        self.ha_token = os.getenv("HA_TOKEN")
        
        self.llm_provider = os.getenv("LLM_PROVIDER", "openai")
        self.llm_model = os.getenv("LLM_MODEL")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        
        self.ssh_host = os.getenv("SSH_HOST")
        self.ssh_port = int(os.getenv("SSH_PORT", "22"))
        self.ssh_username = os.getenv("SSH_USERNAME")
        self.ssh_password = os.getenv("SSH_PASSWORD")
        self.ssh_key_path = os.getenv("SSH_KEY_PATH")
        
        self._validate()
    
    def _validate(self):
        if not self.ha_url:
            raise ValueError("HA_URL is required in .env file")
        if not self.ha_token:
            raise ValueError("HA_TOKEN is required in .env file")
        
        if self.llm_provider == "openai":
            if not self.openai_api_key:
                raise ValueError("OPENAI_API_KEY is required when using OpenAI")
            if not self.llm_model:
                self.llm_model = "gpt-4-turbo-preview"
        elif self.llm_provider == "ollama":
            if not self.llm_model:
                self.llm_model = "llama3.1:8b"
        else:
            raise ValueError(f"Unsupported LLM_PROVIDER: {self.llm_provider}")
