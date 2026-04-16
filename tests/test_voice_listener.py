from src.voice.listener import VoiceListener

def test_listener_init():
    listener = VoiceListener()
    assert listener.model is not None
