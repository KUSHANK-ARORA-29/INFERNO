import os
import pytest
from unittest.mock import patch, MagicMock
from src.orchestrator import InfernoOrchestrator

class TestSystemDesign:
    """
    System Design Level Integration Tests.
    Validates the end-to-end flow between History, Memory, Brain, and Tools.
    """

    @pytest.fixture
    def system(self):
        # Setup temporary DB and Memory files for isolated system testing
        self.test_db = "system_test_conversation.db"
        self.test_mem = "system_test_memory.json"
        if os.path.exists(self.test_db): os.remove(self.test_db)
        if os.path.exists(self.test_mem): os.remove(self.test_mem)

        # Patch dependencies to avoid actual API calls and hardware access
        with patch('src.orchestrator.InfernoBrain') as mock_brain_class, \
             patch('src.orchestrator.AppScanner') as mock_scanner, \
             patch('src.tools.app_launcher.AppLauncher.launch') as mock_launch:
            
            # Setup Brain Mock
            self.mock_brain = mock_brain_class.return_value
            # Setup Scanner Mock (Empty initially)
            mock_scanner.return_value.index = {"notepad": "C:\\Windows\\System32\\notepad.exe"}
            
            self.orchestrator = InfernoOrchestrator(api_key="fake_key")
            # Inject test paths and re-init to ensure tables exist in the test DB
            self.orchestrator.history.db_path = self.test_db
            self.orchestrator.history._init_db() 
            self.orchestrator.memory.file_path = self.test_mem
            self.orchestrator.memory.data = {} # Reset in-memory data for test
            
            yield {
                "orchestrator": self.orchestrator,
                "brain": self.mock_brain,
                "launcher": mock_launch
            }

        # Cleanup
        if os.path.exists(self.test_db): os.remove(self.test_db)
        if os.path.exists(self.test_mem): os.remove(self.test_mem)

    def test_full_agentic_workflow(self, system):
        orch = system["orchestrator"]
        brain = system["brain"]
        launcher = system["launcher"]

        # 1. TEST CONTEXT & HISTORY LOGGING
        # Scenario: User introduces themselves
        brain.decide.return_value = '{"type": "response", "text": "Hello Kushal."}'
        orch.process_input("My name is Kushal")
        
        # Verify history was logged
        history = orch.history.get_recent()
        assert any(m["content"] == "My name is Kushal" for m in history)
        assert any(m["content"] == "Hello Kushal." for m in history)

        # 2. TEST MEMORY PROMOTION
        # Scenario: User asks to remember a preference
        brain.decide.return_value = '{"type": "action", "action": "save_memory", "parameters": {"key": "color", "value": "blue"}}'
        response = orch.process_input("Remember my favorite color is blue")
        
        assert "Memory updated" in response
        assert orch.memory.get("color") == "blue"

        # 3. TEST TOOL MAPPING INTEGRATION
        # Scenario: User asks to open an app
        brain.decide.return_value = '{"type": "action", "action": "open_app", "parameters": {"app_name": "notepad"}}'
        launcher.return_value = True
        
        response = orch.process_input("Open notepad")
        
        assert "Opening notepad" in response
        launcher.assert_called_once_with("C:\\Windows\\System32\\notepad.exe")

        # 4. TEST CROSS-COMPONENT REASONING (Final System Check)
        # Verify that the final brain call included both long-term memory and history
        last_call_args = brain.decide.call_args
        # last_call_args[0] is (user_input, memory, history)
        assert last_call_args[0][1]["color"] == "blue"
        assert any(m["content"] == "My name is Kushal" for m in last_call_args[0][2])
