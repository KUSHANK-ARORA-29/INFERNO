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
