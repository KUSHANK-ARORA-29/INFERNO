from src.brain import InfernoBrain
from unittest.mock import patch, MagicMock

def test_prompt_construction_with_history():
    brain = InfernoBrain(api_key="fake_key")
    memory = {"user_name": "Kushal"}
    history = [{"role": "user", "content": "Hello"}]
    prompt = brain._build_prompt("Hi", memory, history)
    assert "Kushal" in prompt
    assert "USER INPUT" in prompt

@patch('src.brain.genai.Client')
def test_brain_decide_calls_new_sdk(mock_client_class):
    mock_client = mock_client_class.return_value
    mock_client.models.generate_content.return_value.text = '{"type": "response", "text": "Success"}'
    
    brain = InfernoBrain(api_key="fake_key")
    result = brain.decide("Hello", {}, [])
    
    assert result == '{"type": "response", "text": "Success"}'
    mock_client.models.generate_content.assert_called_once()
