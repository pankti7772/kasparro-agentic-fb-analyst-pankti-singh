import os
from typing import Optional, Dict, Any
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    def __init__(self, provider: str = "gemini", model_name: str = "gemini-1.5-pro"):
        self.provider = provider
        self.model_name = model_name
        self.client = None
        
        if provider == "gemini":
            api_key = os.getenv("GOOGLE_API_KEY")
            if api_key:
                genai.configure(api_key=api_key)
                self.client = genai.GenerativeModel(model_name)
            else:
                print("Warning: GOOGLE_API_KEY not found. LLM calls will fail unless mocked.")
        elif provider == "openai":
             # Kept for backward compatibility if needed, though requirements removed
             pass

    def generate_completion(self, system_prompt: str, user_prompt: str, temperature: float = 0.0) -> str:
        if not self.client and self.provider == "gemini":
             # Mock response for testing without API key
            return "MOCK RESPONSE: LLM Client not initialized with API key."

        try:
            if self.provider == "gemini":
                # Gemini doesn't have system prompt in the same way as OpenAI chat, 
                # but we can prepend it or use system_instruction if supported by the specific model version/SDK.
                # For simplicity and broad compatibility, we'll prepend.
                # Note: Newer Gemini models support system_instruction in GenerativeModel constructor.
                # Let's try to use the chat interface or generate_content.
                
                full_prompt = f"{system_prompt}\n\n{user_prompt}"
                
                generation_config = genai.types.GenerationConfig(
                    temperature=temperature
                )
                
                response = self.client.generate_content(
                    full_prompt,
                    generation_config=generation_config
                )
                return response.text
            
            return "Error: Provider not supported"
            
        except Exception as e:
            return f"Error calling LLM: {str(e)}"
