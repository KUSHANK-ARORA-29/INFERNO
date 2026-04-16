# Inferno Tool Mapping (App Management) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enable Inferno to discover and launch local Windows applications automatically via fuzzy name matching.

**Architecture:** A three-tier system: `AppScanner` (discovery), `AppCache` (persistence), and `AppManager` (resolution and execution).

**Tech Stack:** Python 3.10+, `difflib`, `os`, `json`, `subprocess`.

---

### Task 1: AppScanner and AppCache (Discovery & Persistence)

**Files:**
- Create: `src/tools/app_scanner.py`
- Test: `tests/test_app_scanner.py`

- [ ] **Step 1: Write test for AppScanner and Cache**

```python
import os
import json
import pytest
from src.tools.app_scanner import AppScanner

def test_scanner_and_cache():
    cache_file = "test_app_index.json"
    if os.path.exists(cache_file): os.remove(cache_file)
    
    scanner = AppScanner(cache_file=cache_file)
    # Mock scanning a small test directory or just manually inject
    scanner.index = {"notepad": "C:\\Windows\\System32\\notepad.exe"}
    scanner.save_cache()
    
    assert os.path.exists(cache_file)
    with open(cache_file, 'r') as f:
        data = json.load(f)
        assert data["notepad"] == "C:\\Windows\\System32\\notepad.exe"
    
    os.remove(cache_file)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_app_scanner.py -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: Implement AppScanner and Cache**

```python
import os
import json

class AppScanner:
    def __init__(self, cache_file="app_index.json"):
        self.cache_file = cache_file
        self.index = self._load_cache()

    def _load_cache(self):
        if os.path.exists(self.cache_file):
            with open(self.cache_file, 'r') as f:
                return json.load(f)
        return {}

    def save_cache(self):
        with open(self.cache_file, 'w') as f:
            json.dump(self.index, f, indent=4)

    def scan(self, paths=None):
        if paths is None:
            paths = [
                os.environ.get("ProgramFiles", "C:\\Program Files"),
                os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
                os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")
            ]
        
        for path in paths:
            if not os.path.exists(path): continue
            for root, dirs, files in os.walk(path):
                # Shallow scan: only look 2 levels deep for performance
                if root.count(os.sep) - path.count(os.sep) > 2:
                    del dirs[:]
                    continue
                
                for file in files:
                    if file.endswith(".exe"):
                        name = os.path.splitext(file)[0].lower()
                        self.index[name] = os.path.join(root, file)
        self.save_cache()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_app_scanner.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/tools/app_scanner.py tests/test_app_scanner.py
git commit -m "feat: add AppScanner and caching for application discovery"
```

---

### Task 2: AppManager (Fuzzy Resolution)

**Files:**
- Create: `src/tools/app_manager.py`
- Test: `tests/test_app_manager.py`

- [ ] **Step 1: Write test for AppManager resolution**

```python
from src.tools.app_manager import AppManager

def test_fuzzy_resolution():
    # Mock index
    mock_index = {"google chrome": "C:\\Path\\chrome.exe", "visual studio code": "C:\\Path\\code.exe"}
    manager = AppManager(index=mock_index)
    
    # Test close matches
    assert manager.resolve("chrome") == "C:\\Path\\chrome.exe"
    assert manager.resolve("vs code") == "C:\\Path\\code.exe"
    assert manager.resolve("unknown") is None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_app_manager.py -v`
Expected: FAIL

- [ ] **Step 3: Implement AppManager with fuzzy matching**

```python
import difflib

class AppManager:
    def __init__(self, index=None):
        self.index = index if index else {}

    def resolve(self, app_name):
        app_name = app_name.lower()
        if app_name in self.index:
            return self.index[app_name]
        
        # Fuzzy match
        matches = difflib.get_close_matches(app_name, self.index.keys(), n=1, cutoff=0.5)
        if matches:
            return self.index[matches[0]]
        
        # Substring match fallback
        for name in self.index:
            if app_name in name:
                return self.index[name]
                
        return None
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_app_manager.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/tools/app_manager.py tests/test_app_manager.py
git commit -m "feat: add AppManager with fuzzy name resolution"
```

---

### Task 3: AppLauncher and Integration

**Files:**
- Create: `src/tools/app_launcher.py`
- Modify: `src/dispatcher.py`
- Modify: `src/orchestrator.py`

- [ ] **Step 1: Create AppLauncher**

```python
import os
import subprocess

class AppLauncher:
    @staticmethod
    def launch(path):
        if not os.path.exists(path):
            return False
        try:
            # os.startfile is non-blocking on Windows
            os.startfile(path)
            return True
        except Exception as e:
            print(f"Launch error: {e}")
            return False
```

- [ ] **Step 2: Integrate into ActionDispatcher**

```python
# In src/dispatcher.py
from src.tools.app_launcher import AppLauncher

# Update dispatch method:
    def dispatch(self, raw_json, app_manager=None):
        data = self.parse(raw_json)
        if data['type'] == 'response':
            return data['text']
        if data['type'] == 'action':
            if data['action'] == 'open_app' and app_manager:
                app_name = data['parameters'].get('app_name')
                path = app_manager.resolve(app_name)
                if path and AppLauncher.launch(path):
                    return f"Done. Opening {app_name}."
                return f"I'm sorry, I couldn't find {app_name}."
            return f"ACTION_REQUIRED: {data['action']}({data['parameters']})"
        return "Unknown output mode."
```

- [ ] **Step 3: Update Orchestrator to initialize tools**

```python
# In src/orchestrator.py
from src.tools.app_scanner import AppScanner
from src.tools.app_manager import AppManager

# In __init__:
        self.scanner = AppScanner()
        # If cache is empty, do an initial quick scan
        if not self.scanner.index:
            self.scanner.scan()
        self.app_manager = AppManager(self.scanner.index)

# In process_input:
        return self.dispatcher.dispatch(raw_response, self.app_manager)
```

- [ ] **Step 4: Verify Integration (Manual)**

Run: `python main.py`
Input: "Open Notepad"
Expected: Notepad opens, Inferno says "Done. Opening Notepad."

- [ ] **Step 5: Commit**

```bash
git add src/tools/app_launcher.py src/dispatcher.py src/orchestrator.py
git commit -m "feat: integrate app management into the orchestrator"
```
