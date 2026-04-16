import os
import unittest
from unittest.mock import patch, MagicMock
from src.tools.app_launcher import AppLauncher

class TestAppLauncher(unittest.TestCase):
    @patch('os.path.exists')
    @patch('os.startfile')
    def test_launch_success(self, mock_startfile, mock_exists):
        mock_exists.return_value = True
        result = AppLauncher.launch("C:\\path\\to\\app.exe")
        self.assertTrue(result)
        mock_startfile.assert_called_once_with("C:\\path\\to\\app.exe")

    @patch('os.path.exists')
    def test_launch_file_not_found(self, mock_exists):
        mock_exists.return_value = False
        result = AppLauncher.launch("C:\\path\\to\\nonexistent.exe")
        self.assertFalse(result)

    @patch('os.path.exists')
    @patch('os.startfile')
    def test_launch_error(self, mock_startfile, mock_exists):
        mock_exists.return_value = True
        mock_startfile.side_effect = Exception("Launch failed")
        result = AppLauncher.launch("C:\\path\\to\\app.exe")
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()
