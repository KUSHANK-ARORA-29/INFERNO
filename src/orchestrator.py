from src.memory import MemoryManager
from src.brain import InfernoBrain
from src.dispatcher import ActionDispatcher

class InfernoOrchestrator:
    def __init__(self, api_key):
        self.memory = MemoryManager()
        self.brain = InfernoBrain(api_key)
        self.dispatcher = ActionDispatcher()

    def process_input(self, user_input):
        current_memory = self.memory.get_all()
        raw_response = self.brain.decide(user_input, current_memory)
        
        # Handle special save_memory action internally for now
        data = self.dispatcher.parse(raw_response)
        if data.get('type') == 'action' and data.get('action') == 'save_memory':
            params = data.get('parameters', {})
            self.memory.set(params.get('key'), params.get('value'))
            return f"Memory updated: {params.get('key')} is now {params.get('value')}"
            
        return self.dispatcher.dispatch(raw_response)
