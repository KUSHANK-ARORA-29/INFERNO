from src.brain import InfernoBrain

def test_prompt_construction():
    brain = InfernoBrain(api_key="fake_key")
    memory = {"user_name": "Kushal"}
    prompt = brain._build_prompt("Hello", memory)
    assert "Kushal" in prompt
    assert "USER INPUT" in prompt
