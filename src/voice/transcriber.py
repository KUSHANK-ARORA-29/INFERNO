from faster_whisper import WhisperModel
import numpy as np

class Transcriber:
    def __init__(self, model_size="base"):
        # Use CPU by default for portability. int8 quantization for speed.
        # Point to the local models directory
        self.model = WhisperModel(
            model_size, 
            device="cpu", 
            compute_type="int8",
            download_root="models/whisper-base",
            local_files_only=True
        )

    def transcribe(self, audio_data):
        # audio_data should be a float32 numpy array
        segments, info = self.model.transcribe(audio_data, beam_size=5)
        return " ".join([s.text for s in segments]).strip()
