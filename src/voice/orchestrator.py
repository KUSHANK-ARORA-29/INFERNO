import threading
import queue
import numpy as np
from src.orchestrator import InfernoOrchestrator
from src.voice.listener import VoiceListener
from src.voice.transcriber import Transcriber
from src.voice.synthesizer import SpeechSynthesizer
from src.voice.audio_io import AudioIO
class VoiceOrchestrator:
    def __init__(self, api_key, tts_model, on_detect_callback=None, input_device_index=None):
        self.core = InfernoOrchestrator(api_key)
        self.listener = VoiceListener()
        self.transcriber = Transcriber()
        self.synth = SpeechSynthesizer(tts_model)
        self.audio = AudioIO(input_device_index=input_device_index)
        self.is_running = True
        self.on_detect_callback = on_detect_callback

        self.is_running = True

    def run(self):
        stream = self.audio.get_stream()
        print("Inferno Voice Active. Say 'Hey Jarvis'...")
        
        while self.is_running:
            try:
                data = stream.read(1280, exception_on_overflow=False) # 1280 is oww chunk size
                audio_data = np.frombuffer(data, dtype=np.int16)
                
                if self.listener.detect(audio_data):
                    if self.on_detect_callback:
                        self.on_detect_callback("Inferno Listening...")
                    print("Wake word detected! Listening...")
                    # Capture a fixed segment for now (Phase 1)
                    captured_audio = self._capture_segment(stream)
                    text = self.transcriber.transcribe(captured_audio)
                    print(f"You said: {text}")
                    
                    if text:
                        response = self.core.process_input(text)
                        print(f"Inferno: {response}")
                        
                        audio_response = self.synth.speak(response)
                        if audio_response:
                            self.audio.play_audio(audio_response, rate=22050)
            except Exception as e:
                print(f"Error in loop: {e}")

    def _capture_segment(self, stream, seconds=5):
        frames = []
        for _ in range(0, int(16000 / 1280 * seconds)):
            frames.append(np.frombuffer(stream.read(1280, exception_on_overflow=False), dtype=np.int16))
        return np.concatenate(frames).astype(np.float32) / 32768.0
