import os
from google import genai

class InfernoBrain:
    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key)
        self.model_id = 'gemini-2.0-flash'
        self.system_prompt = """
You are Inferno, a personal AI assistant. 
Respond ONLY in structured JSON.
Modes:
1. {"type": "action", "action": "name", "parameters": {}}
2. {"type": "response", "text": "speech"}
3. {"type": "question", "text": "speech", "options": []}
"""

    def _build_prompt(self, user_input, memory, history=None):
        history_str = ""
        if history:
            history_str = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])
        
        return f"""SYSTEM RULES:
{self.system_prompt}

MEMORY (LONG-TERM):
{memory}

CONVERSATION HISTORY (SHORT-TERM):
{history_str}

USER INPUT:
{user_input}

INSTRUCTION: Decide mode and return JSON."""

    def decide(self, user_input, memory, history=None):
        prompt = self._build_prompt(user_input, memory, history)
        # Use native JSON enforcement
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt,
            config={
                'response_mime_type': 'application/json',
            }
        )
        return response.text
