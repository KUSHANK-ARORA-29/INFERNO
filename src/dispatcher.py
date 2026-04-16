import json
from src.tools.app_launcher import AppLauncher

class ActionDispatcher:
    def parse(self, raw_json):
        try:
            # Removed markdown stripping logic as Brain now returns clean JSON
            return json.loads(raw_json.strip())
        except Exception as e:
            return {"type": "response", "text": f"I encountered a parsing error: {e}"}

    def dispatch(self, raw_json, app_manager=None):
        data = self.parse(raw_json)
        if data['type'] == 'response':
            return data['text']
        
        if data['type'] == 'action':
            action = data.get('action')
            params = data.get('parameters', {})
            
            if action == 'open_app' and app_manager:
                app_name = params.get('app_name')
                path = app_manager.resolve(app_name)
                if path:
                    if AppLauncher.launch(path):
                        return f"Opening {app_name}..."
                    else:
                        return f"I found {app_name} but failed to launch it."
                else:
                    return f"I couldn't find the application {app_name}."
            
            return f"ACTION_REQUIRED: {action}({params})"
        
        return "Unknown output mode."
