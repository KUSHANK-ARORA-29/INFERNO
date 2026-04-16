from src.brain import InfernoBrain

def test_prompt_construction():
    brain = InfernoBrain(api_key="fake_key")
    memory = {"user_name": "Kushal"}
    prompt = brain._build_prompt("Hello", memory)
    assert "Kushal" in prompt
    assert "USER INPUT" in prompt

def test_prompt_construction_with_history():
    brain = InfernoBrain(api_key="fake_key")
    memory = {"user_name": "Kushal"}
    history = [{"role": "user", "content": "My name is Kushal"}, {"role": "assistant", "content": "Understood."}]
    prompt = brain._build_prompt("How are you?", memory, history)
    
    assert "Kushal" in prompt
    assert "My name is Kushal" in prompt
    assert "How are you?" in prompt
