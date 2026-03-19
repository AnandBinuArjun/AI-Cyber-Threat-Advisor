import os
from typing import Optional

class LLMService:
    def __init__(self, provider: str = "openai"):
        self.provider = provider
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY")

    def generate(self, prompt: str, system_message: str = "You are a senior cybersecurity analyst.") -> str:
        """Central entry point for LLM generation with fallback potential."""
        if self.provider == "gemini" and self.gemini_key:
            return self._gemini_generate(prompt, system_message)
        
        # Default to OpenAI if gemini not requested or missing key
        if self.openai_key:
            return self._openai_generate(prompt, system_message)
            
        return "LLM Service Offline: API Keys Missing."

    def generate_stream(self, prompt: str, system_message: str = "You are a senior cybersecurity analyst."):
        """Asynchronous token streaming for real-time UI updates."""
        if self.provider == "openai" and self.openai_key:
            yield from self._openai_stream(prompt, system_message)
        else:
            # For simplicity, other providers use non-stream fallback
            yield self.generate(prompt, system_message)

    def _openai_stream(self, prompt: str, system_message: str):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_key)
            stream = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                stream=True
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            yield f"Stream Error: {str(e)}"

    def _openai_generate(self, prompt: str, system_message: str) -> str:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"OpenAI Error: {str(e)}"

    def _gemini_generate(self, prompt: str, system_message: str) -> str:
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.gemini_key)
            model = genai.GenerativeModel("gemini-pro")
            # Combine system message and prompt for Gemini
            full_prompt = f"{system_message}\n\nUSER REQUEST: {prompt}"
            response = model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            # Fallback to OpenAI if Gemini fails
            print(f"Gemini failed, falling back... {e}")
            return self._openai_generate(prompt, system_message)

def select_llm_provider(mode: str) -> str:
    """Dynamic provider selection based on task affinity."""
    if mode == "learning":
        return "gemini" # Gemini is great for educational multi-modal explanations
    return "openai" # OpenAI is industry standard for precise reasoning

llm_service = LLMService()
