"""
Deltares LLM Client Module

This module provides functionality to:
1. Fetch available models from Deltares API
2. Select and initialize a Deltares LLM model
3. Send prompts to the LLM and get responses
"""

import sys
from pathlib import Path

# Add the DLLMForge directory to the path
dllmforge_path = Path(__file__).parent.parent / "DLLMForge"
if str(dllmforge_path) not in sys.path:
    sys.path.insert(0, str(dllmforge_path))

from dllmforge.LLMs.Deltares_LLMs import DeltaresOllamaLLM, get_deltares_models


class DeltaresLLMClient:
    """Client for interacting with Deltares LLMs"""
    
    def __init__(self, base_url: str = "https://chat-api.deltares.nl"):
        """
        Initialize the LLM client.
        
        Args:
            base_url: The base URL of the Deltares API
        """
        self.base_url = base_url
        self.llm = None
        self.available_models = []
        self.selected_model = None
    
    def get_available_models(self) -> list[str]:
        """
        Fetch available models from the Deltares API.
        
        Returns:
            List of available model names
        """
        try:
            self.available_models = get_deltares_models(self.base_url)
            return self.available_models
        except Exception as e:
            print(f"Error fetching models: {e}")
            return []
    
    def select_model(self, model_name: str) -> bool:
        """
        Select and initialize a model.
        
        Args:
            model_name: Name of the model to select
        
        Returns:
            True if successful, False otherwise
        """
        if model_name not in self.available_models:
            print(f"Model '{model_name}' not found in available models")
            return False
        
        try:
            self.llm = DeltaresOllamaLLM(
                base_url=self.base_url,
                model_name=model_name
            )
            self.selected_model = model_name
            return True
        except Exception as e:
            print(f"Error initializing model: {e}")
            return False
    
    def send_prompt(self, prompt: str, temperature: float = 0.2, max_tokens: int = 1024) -> str:
        """
        Send a prompt to the selected LLM.
        
        Args:
            prompt: The prompt text
            temperature: Sampling temperature (0.0-1.0), default 0.2
            max_tokens: Maximum tokens to generate, default 1024
        
        Returns:
            The response from the LLM, or empty string if error
        """
        if not self.llm:
            print("Error: No model selected. Please select a model first.")
            return ""
        
        try:
            messages = [{"role": "user", "content": prompt}]
            response = self.llm.chat_completion(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
            return content
        except Exception as e:
            print(f"Error sending prompt: {e}")
            return "" 
        