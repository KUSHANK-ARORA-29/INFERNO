from src.memory import MemoryManager
from src.brain import InfernoBrain
from src.dispatcher import ActionDispatcher
from src.tools.app_scanner import AppScanner
from src.tools.app_manager import AppManager
from src.history import HistoryManager

class InfernoOrchestrator:
    def __init__(self, api_key):
        self.memory = MemoryManager()
        self.history = HistoryManager()
        self.brain = InfernoBrain(api_key)
        self.dispatcher = ActionDispatcher()
        
        # Initialize App Discovery
        self.scanner = AppScanner()
        if not self.scanner.index:
            self.scanner.scan()
        self.app_manager = AppManager(self.scanner.index)

    def process_input(self, user_input):
        # 1. Log User Input
        self.history.add_message("user", user_input)
        
        # 2. Get Context (Memory + History)
        current_memory = self.memory.get_all()
        current_history = self.history.get_recent(limit=10)
        
        # 3. Inference
        raw_response = self.brain.decide(user_input, current_memory, current_history)
        
        # 4. Handle Logic (Dispatcher)
        data = self.dispatcher.parse(raw_response)
        
        # Internal save_memory handling (Memory Promotion)
        if data.get('type') == 'action' and data.get('action') == 'save_memory':
            params = data.get('parameters', {})
            self.memory.set(params.get('key'), params.get('value'))
            response_text = f"Memory updated: {params.get('key')} is now {params.get('value')}"
        else:
            response_text = self.dispatcher.dispatch(raw_response, self.app_manager)
            
        # 5. Log Assistant Response
        self.history.add_message("assistant", response_text)
        
        return response_text
