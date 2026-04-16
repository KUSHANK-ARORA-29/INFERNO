# Inferno SDK Refactor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transition Inferno from the deprecated `google-generativeai` SDK to the modern `google-genai` SDK and enable native JSON enforcement.

**Architecture:** Update `InfernoBrain` to use the new `Client` architecture and `response_mime_type` configuration. Simplify `ActionDispatcher` by removing manual string manipulation for JSON parsing.

**Tech Stack:** Python 3.10+, `google-genai`.

---

### Task 1: Dependency Migration

**Files:**
- Modify: `requirements.txt`

- [ ] **Step 1: Update requirements.txt**

```text
google-genai
python-dotenv
pytest
openwakeword
faster-whisper
piper-tts
PyAudio
webrtcvad-wheels
```

- [ ] **Step 2: Install new dependencies**

Run: `pip uninstall google-generativeai -y && pip install -r requirements.txt`
Expected: Installation completes successfully.

- [ ] **Step 3: Commit**

```bash
git add requirements.txt
git commit -m "chore: migrate from google-generativeai to google-genai"
```

---

### Task 2: InfernoBrain Refactor (Modern SDK)

**Files:**
- Modify: `src/brain.py`
- Modify: `tests/test_brain.py`

- [ ] **Step 1: Update Brain tests for new SDK mocking**

```python
# In tests/test_brain.py
from src.brain import InfernoBrain
from unittest.mock import patch, MagicMock

def test_prompt_construction_with_history():
    # This test should still pass as construction logic is internal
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
```

- [ ] **Step 2: Run tests to verify failure**

Run: `pytest tests/test_brain.py -v`
Expected: FAIL (ImportError or AttributeError)

- [ ] **Step 3: Refactor InfernoBrain to use google-genai**

```python
import os
from google import genai

class InfernoBrain:
    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key)
        self.model_id = 'gemini-2.0-flash'
        self.system_prompt = """
You are Inferno, a personal AI assistant. 
Respond ONLY in structured JSON.
Modes:
1. {"type": "action", "action": "name", "parameters": {}}
2. {"type": "response", "text": "speech"}
3. {"type": "question", "text": "speech", "options": []}
"""

    def _build_prompt(self, user_input, memory, history=None):
        history_str = ""
        if history:
            history_str = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])
        
        return f"""SYSTEM RULES:
{self.system_prompt}

MEMORY (LONG-TERM):
{memory}

CONVERSATION HISTORY (SHORT-TERM):
{history_str}

USER INPUT:
{user_input}

INSTRUCTION: Decide mode and return JSON."""

    def decide(self, user_input, memory, history=None):
        prompt = self._build_prompt(user_input, memory, history)
        # Use native JSON enforcement
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt,
            config={
                'response_mime_type': 'application/json',
            }
        )
        return response.text
```

- [ ] **Step 4: Run tests to verify success**

Run: `pytest tests/test_brain.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/brain.py tests/test_brain.py
git commit -m "feat: refactor InfernoBrain to use modern google-genai SDK"
```

---

### Task 3: ActionDispatcher Simplification

**Files:**
- Modify: `src/dispatcher.py`
- Modify: `tests/test_dispatcher.py`

- [ ] **Step 1: Update Dispatcher tests**

```python
# In tests/test_dispatcher.py
def test_dispatch_raw_json():
    # Test that it no longer needs to strip markdown
    dispatcher = ActionDispatcher()
    raw_json = '{"type": "response", "text": "Clean JSON"}'
    result = dispatcher.dispatch(raw_json)
    assert result == "Clean JSON"
```

- [ ] **Step 2: Simplify ActionDispatcher logic**

```python
import json
from src.tools.app_launcher import AppLauncher

class ActionDispatcher:
    def parse(self, raw_json):
        try:
            # Removed markdown stripping logic as Brain now returns clean JSON
            return json.loads(raw_json.strip())
        except Exception as e:
            return {"type": "response", "text": f"I encountered a parsing error: {e}"}

    def dispatch(self, raw_json, app_manager=None):
        data = self.parse(raw_json)
        if data['type'] == 'response':
            return data['text']
        
        if data['type'] == 'action':
            action = data.get('action')
            params = data.get('parameters', {})
            
            if action == 'open_app' and app_manager:
                app_name = params.get('app_name')
                path = app_manager.resolve(app_name)
                if path:
                    if AppLauncher.launch(path):
                        return f"Opening {app_name}..."
                    else:
                        return f"I found {app_name} but failed to launch it."
                else:
                    return f"I couldn't find the application {app_name}."
            
            return f"ACTION_REQUIRED: {action}({params})"
        
        return "Unknown output mode."
```

- [ ] **Step 3: Run all project tests**

Run: `pytest tests/ -v`
Expected: ALL 24+ tests PASS (Ensure Orchestrator mocks still work with new Brain signature if changed)

- [ ] **Step 4: Commit**

```bash
git add src/dispatcher.py tests/test_dispatcher.py
git commit -m "refactor: simplify ActionDispatcher by removing markdown parsing"
```
