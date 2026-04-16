import os
import google.generativeai as genai

class InfernoBrain:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.system_prompt = """
You are Inferno, a personal AI assistant. 
Respond ONLY in structured JSON.
Modes:
1. {"type": "action", "action": "name", "parameters": {}}
2. {"type": "response", "text": "speech"}
3. {"type": "question", "text": "speech", "options": []}
"""

    def _build_prompt(self, user_input, memory):
        return f"SYSTEM RULES:\n{self.system_prompt}\n\nMEMORY:\n{memory}\n\nUSER INPUT:\n{user_input}\n\nINSTRUCTION: Decide mode and return JSON."

    def decide(self, user_input, memory):
        prompt = self._build_prompt(user_input, memory)
        response = self.model.generate_content(prompt)
        return response.text
