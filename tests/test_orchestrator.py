import pytest
from unittest.mock import MagicMock, patch, ANY
from src.orchestrator import InfernoOrchestrator

@pytest.fixture
def mock_dependencies():
    with patch('src.orchestrator.MemoryManager') as mock_memory, \
         patch('src.orchestrator.HistoryManager') as mock_history, \
         patch('src.orchestrator.InfernoBrain') as mock_brain, \
         patch('src.orchestrator.ActionDispatcher') as mock_dispatcher, \
         patch('src.orchestrator.AppScanner') as mock_scanner, \
         patch('src.orchestrator.AppManager') as mock_manager:
        
        # Setup mock returns
        mock_memory_instance = mock_memory.return_value
        mock_memory_instance.get_all.return_value = {"user": "Kushal"}
        
        mock_history_instance = mock_history.return_value
        mock_history_instance.get_recent.return_value = []
        
        mock_brain_instance = mock_brain.return_value
        mock_brain_instance.decide.return_value = '{"type": "response", "text": "Hello Kushal"}'
        
        mock_dispatcher_instance = mock_dispatcher.return_value
        mock_dispatcher_instance.parse.return_value = {"type": "response", "text": "Hello Kushal"}
        mock_dispatcher_instance.dispatch.return_value = "Hello Kushal"
        
        mock_scanner_instance = mock_scanner.return_value
        mock_scanner_instance.index = {}
        
        yield {
            "memory": mock_memory_instance,
            "history": mock_history_instance,
            "brain": mock_brain_instance,
            "dispatcher": mock_dispatcher_instance,
            "scanner": mock_scanner_instance,
            "manager": mock_manager.return_value
        }

def test_orchestrator_process_input_response(mock_dependencies):
    orchestrator = InfernoOrchestrator(api_key="fake_key")
    response = orchestrator.process_input("Hello")
    
    assert response == "Hello Kushal"
    mock_dependencies["brain"].decide.assert_called_once_with("Hello", {"user": "Kushal"}, [])
    mock_dependencies["dispatcher"].dispatch.assert_called_once_with('{"type": "response", "text": "Hello Kushal"}', ANY)

def test_orchestrator_process_input_save_memory(mock_dependencies):
    mock_dependencies["brain"].decide.return_value = '{"type": "action", "action": "save_memory", "parameters": {"key": "color", "value": "blue"}}'
    mock_dependencies["dispatcher"].parse.return_value = {
        "type": "action", 
        "action": "save_memory", 
        "parameters": {"key": "color", "value": "blue"}
    }
    
    orchestrator = InfernoOrchestrator(api_key="fake_key")
    response = orchestrator.process_input("My favorite color is blue")
    
    assert "Memory updated: color is now blue" in response
    mock_dependencies["memory"].set.assert_called_once_with("color", "blue")

@patch('src.orchestrator.HistoryManager')
def test_orchestrator_logs_history(mock_history_class, mock_dependencies):
    mock_history = mock_history_class.return_value
    orchestrator = InfernoOrchestrator(api_key="fake_key")
    
    orchestrator.process_input("What is my name?")
    
    # Verify both user input and assistant response are logged
    assert mock_history.add_message.call_count >= 2
