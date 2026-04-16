from src.dispatcher import ActionDispatcher

def test_dispatch_response():
    dispatcher = ActionDispatcher()
    json_input = '{"type": "response", "text": "Hello Sir"}'
    result = dispatcher.dispatch(json_input)
    assert result == "Hello Sir"

def test_dispatch_memory_action():
    dispatcher = ActionDispatcher()
    json_input = '{"type": "action", "action": "save_memory", "parameters": {"key": "color", "value": "blue"}}'
    action = dispatcher.parse(json_input)
    assert action['action'] == "save_memory"

def test_dispatch_raw_json():
    # Test that it no longer needs to strip markdown
    dispatcher = ActionDispatcher()
    raw_json = '{"type": "response", "text": "Clean JSON"}'
    result = dispatcher.dispatch(raw_json)
    assert result == "Clean JSON"
