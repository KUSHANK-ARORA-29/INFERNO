# Inferno Conversation History Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement a hybrid memory system that logs every interaction to a SQLite database and injects recent context into the Brain's prompt.

**Architecture:** A `HistoryManager` handles SQLite persistence, the `InfernoBrain` is updated to include short-term history in its prompts, and the `Orchestrator` coordinates logging every turn.

**Tech Stack:** Python 3.10+, `sqlite3`, Gemini 2.0 Flash.

---

### Task 1: HistoryManager (SQLite Persistence)

**Files:**
- Create: `src/history.py`
- Test: `tests/test_history.py`

- [ ] **Step 1: Write test for HistoryManager**

```python
import os
import pytest
from src.history import HistoryManager

def test_history_logging():
    test_db = "test_conversation.db"
    if os.path.exists(test_db): os.remove(test_db)
    
    history = HistoryManager(db_path=test_db)
    history.add_message("user", "Hello Inferno")
    history.add_message("assistant", "Greetings, Sir.")
    
    recent = history.get_recent(limit=10)
    assert len(recent) == 2
    assert recent[0]["role"] == "user"
    assert recent[0]["content"] == "Hello Inferno"
    assert recent[1]["role"] == "assistant"
    
    os.remove(test_db)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_history.py -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: Implement HistoryManager**

```python
import sqlite3
from datetime import datetime

class HistoryManager:
    def __init__(self, db_path="conversation.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def add_message(self, role, content):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO messages (role, content) VALUES (?, ?)",
                (role, content)
            )

    def get_recent(self, limit=10):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT role, content FROM messages ORDER BY timestamp ASC LIMIT ?",
                (limit,)
            )
            return [{"role": row["role"], "content": row["content"]} for row in cursor.fetchall()]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_history.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/history.py tests/test_history.py
git commit -m "feat: add HistoryManager for SQLite message logging"
```

---

### Task 2: Brain Update (Short-term Context)

**Files:**
- Modify: `src/brain.py`
- Test: `tests/test_brain.py`

- [ ] **Step 1: Write test for Brain with history context**

```python
from src.brain import InfernoBrain

def test_prompt_construction_with_history():
    brain = InfernoBrain(api_key="fake_key")
    memory = {"user_name": "Kushal"}
    history = [{"role": "user", "content": "My name is Kushal"}, {"role": "assistant", "content": "Understood."}]
    prompt = brain._build_prompt("How are you?", memory, history)
    
    assert "Kushal" in prompt
    assert "My name is Kushal" in prompt
    assert "How are you?" in prompt
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_brain.py -v`
Expected: FAIL (TypeError: _build_prompt() takes 3 positional arguments but 4 were given)

- [ ] **Step 3: Update InfernoBrain to include history**

```python
# In src/brain.py

class InfernoBrain:
    # ... __init__ stays similar, maybe update system prompt to encourage memory usage ...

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
        response = self.model.generate_content(prompt)
        return response.text
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_brain.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/brain.py tests/test_brain.py
git commit -m "feat: update InfernoBrain to support short-term context"
```

---

### Task 3: Orchestrator Integration (Logging Turns)

**Files:**
- Modify: `src/orchestrator.py`
- Test: `tests/test_orchestrator.py`

- [ ] **Step 1: Write integration test for History logging**

```python
from src.orchestrator import InfernoOrchestrator
from unittest.mock import patch, MagicMock

@patch('src.orchestrator.HistoryManager')
def test_orchestrator_logs_history(mock_history_class, mock_dependencies):
    mock_history = mock_history_class.return_value
    orchestrator = InfernoOrchestrator(api_key="fake_key")
    
    orchestrator.process_input("What is my name?")
    
    # Verify both user input and assistant response are logged
    assert mock_history.add_message.call_count >= 2
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_orchestrator.py -v`
Expected: FAIL

- [ ] **Step 3: Update Orchestrator to use HistoryManager**

```python
# In src/orchestrator.py
from src.history import HistoryManager

class InfernoOrchestrator:
    def __init__(self, api_key):
        self.memory = MemoryManager()
        self.history = HistoryManager() # NEW
        self.brain = InfernoBrain(api_key)
        self.dispatcher = ActionDispatcher()
        # ... app discovery init ...

    def process_input(self, user_input):
        # 1. Log User Input
        self.history.add_message("user", user_input)
        
        # 2. Get Context (Memory + History)
        current_memory = self.memory.get_all()
        current_history = self.history.get_recent(limit=10)
        
        # 3. Inference
        raw_response = self.brain.decide(user_input, current_memory, current_history)
        
        # 4. Handle Logic (Dispatcher)
        data = self.dispatcher.parse(raw_response)
        
        # Internal save_memory handling (Memory Promotion)
        if data.get('type') == 'action' and data.get('action') == 'save_memory':
            params = data.get('parameters', {})
            self.memory.set(params.get('key'), params.get('value'))
            response_text = f"Memory updated: {params.get('key')} is now {params.get('value')}"
        else:
            response_text = self.dispatcher.dispatch(raw_response, self.app_manager)
            
        # 5. Log Assistant Response
        self.history.add_message("assistant", response_text)
        
        return response_text
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_orchestrator.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/orchestrator.py tests/test_orchestrator.py
git commit -m "feat: integrate conversation logging into orchestrator"
```
