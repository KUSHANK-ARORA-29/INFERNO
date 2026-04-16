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
