import unittest
from unittest.mock import MagicMock, patch
from src.dispatcher import ActionDispatcher

class TestActionDispatcherIntegration(unittest.TestCase):
    def test_dispatch_open_app_success(self):
        app_manager = MagicMock()
        app_manager.resolve.return_value = "C:\\path\\to\\app.exe"
        
        dispatcher = ActionDispatcher()
        json_input = '{"type": "action", "action": "open_app", "parameters": {"app_name": "notepad"}}'
        
        with patch('src.tools.app_launcher.AppLauncher.launch') as mock_launch:
            mock_launch.return_value = True
            result = dispatcher.dispatch(json_input, app_manager=app_manager)
            
            app_manager.resolve.assert_called_once_with("notepad")
            mock_launch.assert_called_once_with("C:\\path\\to\\app.exe")
            self.assertEqual(result, "Opening notepad...")

    def test_dispatch_open_app_not_found(self):
        app_manager = MagicMock()
        app_manager.resolve.return_value = None
        
        dispatcher = ActionDispatcher()
        json_input = '{"type": "action", "action": "open_app", "parameters": {"app_name": "unknown_app"}}'
        
        result = dispatcher.dispatch(json_input, app_manager=app_manager)
        self.assertEqual(result, "I couldn't find the application unknown_app.")

    def test_dispatch_open_app_failed_to_launch(self):
        app_manager = MagicMock()
        app_manager.resolve.return_value = "C:\\path\\to\\app.exe"
        
        dispatcher = ActionDispatcher()
        json_input = '{"type": "action", "action": "open_app", "parameters": {"app_name": "notepad"}}'
        
        with patch('src.tools.app_launcher.AppLauncher.launch') as mock_launch:
            mock_launch.return_value = False
            result = dispatcher.dispatch(json_input, app_manager=app_manager)
            self.assertEqual(result, "I found notepad but failed to launch it.")

if __name__ == '__main__':
    unittest.main()
