# Inferno Core Engine Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the core agentic brain for Inferno, enabling structured JSON responses, persistent memory, and tool dispatching.

**Architecture:** A modular Python system using an Orchestrator to coordinate between Memory (JSON), Brain (Gemini), and Dispatcher (Action Routing).

**Tech Stack:** Python 3.10+, `google-generativeai`, `python-dotenv`, `pytest`.

---

### Task 1: Environment and Dependencies

**Files:**
- Create: `requirements.txt`
- Create: `.env`

- [ ] **Step 1: Create requirements.txt**

```text
google-generativeai
python-dotenv
pytest
```

- [ ] **Step 2: Install dependencies**

Run: `pip install -r requirements.txt`
Expected: Installation completes successfully.

- [ ] **Step 3: Create .env template**

```text
GEMINI_API_KEY=your_api_key_here
```

- [ ] **Step 4: Commit**

```bash
git add requirements.txt .env
git commit -m "chore: setup environment and dependencies"
```

---

### Task 2: MemoryManager Implementation

**Files:**
- Create: `src/memory.py`
- Test: `tests/test_memory.py`

- [ ] **Step 1: Write test for MemoryManager**

```python
import os
import json
import pytest
from src.memory import MemoryManager

def test_memory_persistence():
    test_file = "test_memory.json"
    if os.path.exists(test_file): os.remove(test_file)
    
    mem = MemoryManager(test_file)
    mem.set("user_name", "Kushal")
    
    # Reload from disk
    mem2 = MemoryManager(test_file)
    assert mem2.get("user_name") == "Kushal"
    
    os.remove(test_file)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_memory.py -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: Implement MemoryManager**

```python
import json
import os

class MemoryManager:
    def __init__(self, file_path="memory.json"):
        self.file_path = file_path
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r') as f:
                return json.load(f)
        return {}

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value
        with open(self.file_path, 'w') as f:
            json.dump(self.data, f, indent=4)

    def get_all(self):
        return self.data
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_memory.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/memory.py tests/test_memory.py
git commit -m "feat: add MemoryManager for JSON persistence"
```

---

### Task 3: InfernoBrain (Gemini Wrapper)

**Files:**
- Create: `src/brain.py`
- Test: `tests/test_brain.py`

- [ ] **Step 1: Write test for Brain prompt construction**

```python
from src.brain import InfernoBrain

def test_prompt_construction():
    brain = InfernoBrain(api_key="fake_key")
    memory = {"user_name": "Kushal"}
    prompt = brain._build_prompt("Hello", memory)
    assert "Kushal" in prompt
    assert "USER INPUT" in prompt
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_brain.py -v`
Expected: FAIL

- [ ] **Step 3: Implement InfernoBrain**

```python
import os
import google.generativeai as genai

class InfernoBrain:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.system_prompt = """
You are Inferno, a personal AI assistant. 
Respond ONLY in structured JSON.
Modes:
1. {"type": "action", "action": "name", "parameters": {}}
2. {"type": "response", "text": "speech"}
3. {"type": "question", "text": "speech", "options": []}
"""

    def _build_prompt(self, user_input, memory):
        return f"SYSTEM RULES:\n{self.system_prompt}\n\nMEMORY:\n{memory}\n\nUSER INPUT:\n{user_input}\n\nINSTRUCTION: Decide mode and return JSON."

    def decide(self, user_input, memory):
        prompt = self._build_prompt(user_input, memory)
        response = self.model.generate_content(prompt)
        return response.text
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_brain.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/brain.py tests/test_brain.py
git commit -m "feat: add InfernoBrain Gemini wrapper"
```

---

### Task 4: ActionDispatcher Implementation

**Files:**
- Create: `src/dispatcher.py`
- Test: `tests/test_dispatcher.py`

- [ ] **Step 1: Write test for Dispatcher**

```python
from src.dispatcher import ActionDispatcher

def test_dispatch_response():
    dispatcher = ActionDispatcher()
    json_input = '{"type": "response", "text": "Hello Sir"}'
    result = dispatcher.dispatch(json_input)
    assert result == "Hello Sir"

def test_dispatch_memory_action():
    dispatcher = ActionDispatcher()
    json_input = '{"type": "action", "action": "save_memory", "parameters": {"key": "color", "value": "blue"}}'
    # We'll need a way to mock memory or handle this action
    action = dispatcher.parse(json_input)
    assert action['action'] == "save_memory"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_dispatcher.py -v`
Expected: FAIL

- [ ] **Step 3: Implement ActionDispatcher**

```python
import json

class ActionDispatcher:
    def parse(self, raw_json):
        try:
            # Strip markdown code blocks if Gemini includes them
            clean_json = raw_json.strip().replace('```json', '').replace('```', '')
            return json.loads(clean_json)
        except:
            return {"type": "response", "text": "I encountered a parsing error."}

    def dispatch(self, raw_json):
        data = self.parse(raw_json)
        if data['type'] == 'response':
            return data['text']
        if data['type'] == 'action':
            return f"ACTION_REQUIRED: {data['action']}({data['parameters']})"
        return "Unknown output mode."
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_dispatcher.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/dispatcher.py tests/test_dispatcher.py
git commit -m "feat: add ActionDispatcher for JSON routing"
```

---

### Task 5: InfernoOrchestrator and CLI Loop

**Files:**
- Create: `src/orchestrator.py`
- Create: `main.py`

- [ ] **Step 1: Implement InfernoOrchestrator**

```python
from src.memory import MemoryManager
from src.brain import InfernoBrain
from src.dispatcher import ActionDispatcher

class InfernoOrchestrator:
    def __init__(self, api_key):
        self.memory = MemoryManager()
        self.brain = InfernoBrain(api_key)
        self.dispatcher = ActionDispatcher()

    def process_input(self, user_input):
        current_memory = self.memory.get_all()
        raw_response = self.brain.decide(user_input, current_memory)
        
        # Handle special save_memory action internally for now
        data = self.dispatcher.parse(raw_response)
        if data.get('type') == 'action' and data.get('action') == 'save_memory':
            params = data.get('parameters', {})
            self.memory.set(params.get('key'), params.get('value'))
            return f"Memory updated: {params.get('key')} is now {params.get('value')}"
            
        return self.dispatcher.dispatch(raw_response)
```

- [ ] **Step 2: Create main.py entry point**

```python
import os
from dotenv import load_dotenv
from src.orchestrator import InfernoOrchestrator

def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env")
        return

    inferno = InfernoOrchestrator(api_key)
    print("Inferno Core Online. Type 'exit' to quit.")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ['exit', 'quit']:
            break
        
        response = inferno.process_input(user_input)
        print(f"Inferno: {response}")

if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Run final integration test (Manual)**

Run: `python main.py`
Input: "Remember I like coffee"
Expected: Inferno confirms memory update or responds as Jarvis.
Check: `memory.json` contains `{"preference": "coffee"}` or similar.

- [ ] **Step 4: Commit**

```bash
git add src/orchestrator.py main.py
git commit -m "feat: complete Inferno Core Orchestrator and CLI loop"
```
