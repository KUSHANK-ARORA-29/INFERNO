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
