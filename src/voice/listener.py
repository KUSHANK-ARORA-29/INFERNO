from openwakeword.model import Model
import numpy as np

class VoiceListener:
    def __init__(self, model_names=None):
        # Default to 'hey_jarvis' which is now available in resources
        self.model = Model(
            wakeword_models=model_names if model_names else ["hey_jarvis"],
            inference_framework="onnx"
        )

    def detect(self, audio_chunk):
        # Expects 16kHz audio chunk
        self.model.predict(audio_chunk)
        for v in self.model.prediction_buffer.values():
            if v[-1] > 0.5:
                return True
        return False
