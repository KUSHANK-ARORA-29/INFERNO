from src.voice.transcriber import Transcriber
import numpy as np
import pytest

def test_transcription_placeholder():
    # Use a tiny model for fast testing
    transcriber = Transcriber(model_size="tiny")
    # Empty audio check (silence)
    text = transcriber.transcribe(np.zeros(16000, dtype=np.float32))
    assert isinstance(text, str)
