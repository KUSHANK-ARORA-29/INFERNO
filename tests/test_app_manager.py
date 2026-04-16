from src.tools.app_manager import AppManager

def test_fuzzy_resolution():
    # Mock index
    mock_index = {"google chrome": "C:\\Path\\chrome.exe", "visual studio code": "C:\\Path\\code.exe"}
    manager = AppManager(index=mock_index)
    
    # Test close matches
    assert manager.resolve("chrome") == "C:\\Path\\chrome.exe"
    assert manager.resolve("vs code") == "C:\\Path\\code.exe"
    assert manager.resolve("unknown") is None
