import json

class ActionDispatcher:
    def parse(self, raw_json):
        try:
            # Strip markdown code blocks if Gemini includes them
            clean_json = raw_json.strip().replace('```json', '').replace('```', '')
            return json.loads(clean_json)
        except:
            return {"type": "response", "text": "I encountered a parsing error."}

    def dispatch(self, raw_json):
        data = self.parse(raw_json)
        if data['type'] == 'response':
            return data['text']
        if data['type'] == 'action':
            return f"ACTION_REQUIRED: {data['action']}({data['parameters']})"
        return "Unknown output mode."
