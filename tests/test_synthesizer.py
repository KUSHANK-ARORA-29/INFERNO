from src.voice.synthesizer import SpeechSynthesizer
from unittest.mock import patch, MagicMock
import os

def test_synthesizer_init():
    # Note: Requires piper model file to exist or be mocked
    synth = SpeechSynthesizer(model_path="dummy.onnx")
    assert synth is not None

def test_synthesizer_speak_no_model():
    synth = SpeechSynthesizer(model_path="nonexistent.onnx")
    with patch('os.path.exists', return_value=False):
        result = synth.speak("hello")
        assert result is None

@patch('subprocess.Popen')
@patch('os.path.exists')
def test_synthesizer_speak_success(mock_exists, mock_popen):
    mock_exists.return_value = True
    
    # Mock subprocess process
    mock_process = MagicMock()
    mock_process.communicate.return_value = (b"raw audio data", None)
    mock_popen.return_value = mock_process
    
    synth = SpeechSynthesizer(model_path="dummy.onnx")
    result = synth.speak("hello")
    
    assert result == b"raw audio data"
    mock_popen.assert_called_once()
    args, kwargs = mock_popen.call_args
    assert "dummy.onnx" in args[0]
    assert "piper" in args[0]
