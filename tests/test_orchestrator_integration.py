import unittest
from unittest.mock import MagicMock, patch
from src.orchestrator import InfernoOrchestrator

class TestOrchestratorIntegration(unittest.TestCase):
    @patch('src.orchestrator.HistoryManager')
    @patch('src.orchestrator.AppScanner')
    @patch('src.orchestrator.AppManager')
    @patch('src.orchestrator.MemoryManager')
    @patch('src.orchestrator.InfernoBrain')
    @patch('src.orchestrator.ActionDispatcher')
    def test_orchestrator_initialization(self, mock_dispatcher, mock_brain, mock_memory, mock_manager, mock_scanner, mock_history):
        mock_scanner_instance = mock_scanner.return_value
        mock_scanner_instance.index = {}
        
        orchestrator = InfernoOrchestrator(api_key="fake_key")
        
        mock_scanner.assert_called_once()
        mock_manager.assert_called_once()
        mock_scanner_instance.scan.assert_called_once()

    @patch('src.orchestrator.HistoryManager')
    @patch('src.orchestrator.AppScanner')
    @patch('src.orchestrator.AppManager')
    @patch('src.orchestrator.MemoryManager')
    @patch('src.orchestrator.InfernoBrain')
    @patch('src.orchestrator.ActionDispatcher')
    def test_orchestrator_passes_app_manager_to_dispatcher(self, mock_dispatcher, mock_brain, mock_memory, mock_manager, mock_scanner, mock_history):
        mock_scanner_instance = mock_scanner.return_value
        mock_scanner_instance.index = {"notepad": "C:\\path\\to\\notepad.exe"}
        mock_manager_instance = mock_manager.return_value
        mock_dispatcher_instance = mock_dispatcher.return_value
        mock_dispatcher_instance.dispatch.return_value = "Opening notepad..."
        
        orchestrator = InfernoOrchestrator(api_key="fake_key")
        
        mock_brain.return_value.decide.return_value = '{"type": "action", "action": "open_app", "parameters": {"app_name": "notepad"}}'
        mock_dispatcher_instance.parse.return_value = {"type": "action", "action": "open_app", "parameters": {"app_name": "notepad"}}
        
        orchestrator.process_input("open notepad")
        
        mock_dispatcher_instance.dispatch.assert_called_once_with(
            '{"type": "action", "action": "open_app", "parameters": {"app_name": "notepad"}}',
            mock_manager_instance
        )

if __name__ == '__main__':
    unittest.main()
