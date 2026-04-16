# Inferno Voice Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a fully local, responsive voice interface for Inferno with wake-word detection, STT, and TTS.

**Architecture:** A concurrent-loop system using `OpenWakeWord`, `Faster-Whisper`, and `Piper`, managed by a `VoiceOrchestrator` to support real-time interaction and barge-in.

**Tech Stack:** Python 3.10+, `openwakeword`, `faster-whisper`, `piper-tts`, `PyAudio`, `webrtcvad`.

---

### Task 1: Voice Dependencies and Audio Setup

**Files:**
- Modify: `requirements.txt`
- Create: `src/voice/audio_io.py`

- [ ] **Step 1: Update requirements.txt**

```text
google-generativeai
python-dotenv
pytest
openwakeword
faster-whisper
piper-tts
PyAudio
webrtcvad-wheels
```

- [ ] **Step 2: Install dependencies**

Run: `pip install -r requirements.txt`
Expected: Installation completes successfully.

- [ ] **Step 3: Create Audio I/O Utility**

```python
import pyaudio
import numpy as np

class AudioIO:
    def __init__(self, rate=16000, chunk=1024):
        self.rate = rate
        self.chunk = chunk
        self.p = pyaudio.PyAudio()

    def get_stream(self):
        return self.p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )
    
    def play_audio(self, data):
        stream = self.p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.rate,
            output=True
        )
        stream.write(data)
        stream.stop_stream()
        stream.close()
```

- [ ] **Step 4: Commit**

```bash
git add requirements.txt src/voice/audio_io.py
git commit -m "chore: add voice dependencies and audio utility"
```

---

### Task 2: Wake Word Detection (OpenWakeWord)

**Files:**
- Create: `src/voice/listener.py`
- Test: `tests/test_voice_listener.py`

- [ ] **Step 1: Write test for VoiceListener initialization**

```python
from src.voice.listener import VoiceListener

def test_listener_init():
    listener = VoiceListener()
    assert listener.model is not None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_voice_listener.py -v`
Expected: FAIL (ModuleNotFoundError)

- [ ] **Step 3: Implement VoiceListener with OpenWakeWord**

```python
import openwakeword
from openwakeword.model import Model
import numpy as np

class VoiceListener:
    def __init__(self, model_path=None):
        # Default to 'hey_jarvis' or similar available model in openwakeword
        self.model = Model(wakeword_models=model_path if model_path else ["hey_jarvis"])

    def detect(self, audio_chunk):
        # Expects 16kHz audio chunk
        self.model.predict(audio_chunk)
        for v in self.model.prediction_buffer.values():
            if v[-1] > 0.5:
                return True
        return False
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_voice_listener.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/voice/listener.py tests/test_voice_listener.py
git commit -m "feat: add Wake Word detection using OpenWakeWord"
```

---

### Task 3: Local STT (Faster-Whisper)

**Files:**
- Create: `src/voice/transcriber.py`
- Test: `tests/test_transcriber.py`

- [ ] **Step 1: Write test for Transcriber**

```python
from src.voice.transcriber import Transcriber
import numpy as np

def test_transcription_placeholder():
    transcriber = Transcriber(model_size="tiny")
    # Empty audio check
    text = transcriber.transcribe(np.zeros(16000, dtype=np.float32))
    assert isinstance(text, str)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_transcriber.py -v`
Expected: FAIL

- [ ] **Step 3: Implement Transcriber with Faster-Whisper**

```python
from faster_whisper import WhisperModel
import io
import numpy as np

class Transcriber:
    def __init__(self, model_size="base"):
        # Use CPU by default for portability
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")

    def transcribe(self, audio_data):
        # audio_data should be a float32 numpy array
        segments, info = self.model.transcribe(audio_data, beam_size=5)
        return " ".join([s.text for s in segments]).strip()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_transcriber.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/voice/transcriber.py tests/test_transcriber.py
git commit -m "feat: add STT using Faster-Whisper"
```

---

### Task 4: Local TTS (Piper)

**Files:**
- Create: `src/voice/synthesizer.py`
- Test: `tests/test_synthesizer.py`

- [ ] **Step 1: Write test for Synthesizer**

```python
from src.voice.synthesizer import SpeechSynthesizer

def test_synthesizer_init():
    # Note: Requires piper model file to exist or be mocked
    synth = SpeechSynthesizer(model_path="dummy.onnx")
    assert synth is not None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_synthesizer.py -v`
Expected: FAIL

- [ ] **Step 3: Implement SpeechSynthesizer with Piper**

```python
import subprocess
import os

class SpeechSynthesizer:
    def __init__(self, model_path, piper_binary="piper"):
        self.model_path = model_path
        self.piper_binary = piper_binary

    def speak(self, text):
        if not os.path.exists(self.model_path):
            print(f"TTS Model not found at {self.model_path}")
            return
            
        # Run piper as a subprocess and pipe to a player (like aplay or direct wave)
        # For Windows, we might need a specific player or use piper to save to wav then play
        command = [
            self.piper_binary,
            "--model", self.model_path,
            "--output_raw"
        ]
        
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        out, _ = process.communicate(input=text.encode('utf-8'))
        return out # Returns raw audio bytes
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_synthesizer.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/voice/synthesizer.py tests/test_synthesizer.py
git commit -m "feat: add TTS using Piper"
```

---

### Task 5: VoiceOrchestrator and Concurrent Loop

**Files:**
- Create: `src/voice/orchestrator.py`
- Create: `voice_main.py`

- [ ] **Step 1: Implement VoiceOrchestrator**

```python
import threading
import queue
from src.orchestrator import InfernoOrchestrator
from src.voice.listener import VoiceListener
from src.voice.transcriber import Transcriber
from src.voice.synthesizer import SpeechSynthesizer
from src.voice.audio_io import AudioIO

class VoiceOrchestrator:
    def __init__(self, api_key, tts_model):
        self.core = InfernoOrchestrator(api_key)
        self.listener = VoiceListener()
        self.transcriber = Transcriber()
        self.synth = SpeechSynthesizer(tts_model)
        self.audio = AudioIO()
        self.is_running = True

    def run(self):
        stream = self.audio.get_stream()
        print("Inferno Voice Active. Say 'Hey Jarvis'...")
        
        while self.is_running:
            data = stream.read(1024)
            audio_data = np.frombuffer(data, dtype=np.int16)
            
            if self.listener.detect(audio_data):
                print("Wake word detected! Listening...")
                # Simple logic: record for 5 seconds or until silence (VAD TBD in phase 2)
                # For Phase 1, we capture a fixed segment
                captured_audio = self._capture_segment(stream)
                text = self.transcriber.transcribe(captured_audio)
                print(f"You said: {text}")
                
                response = self.core.process_input(text)
                print(f"Inferno: {response}")
                
                audio_response = self.synth.speak(response)
                if audio_response:
                    self.audio.play_audio(audio_response)

    def _capture_segment(self, stream, seconds=5):
        frames = []
        for _ in range(0, int(16000 / 1024 * seconds)):
            frames.append(np.frombuffer(stream.read(1024), dtype=np.int16))
        return np.concatenate(frames).astype(np.float32) / 32768.0
```

- [ ] **Step 2: Create voice_main.py**

```python
import os
from dotenv import load_dotenv
from src.voice.orchestrator import VoiceOrchestrator

def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    tts_model = os.getenv("PIPER_MODEL_PATH", "models/en_US-lessac-medium.onnx")
    
    voice_engine = VoiceOrchestrator(api_key, tts_model)
    try:
        voice_engine.run()
    except KeyboardInterrupt:
        print("Shutting down...")

if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Commit**

```bash
git add src/voice/orchestrator.py voice_main.py
git commit -m "feat: complete VoiceOrchestrator and concurrent loop entry point"
```
