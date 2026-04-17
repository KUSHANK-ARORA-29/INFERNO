from openwakeword.model import Model
import numpy as np

import os

class VoiceListener:
    def __init__(self, model_names=None):
        # Default to 'hey_jarvis_v0.1' which was downloaded to models/
        models_dir = os.path.abspath("models")
        if model_names:
            wakeword_models = [os.path.join(models_dir, name + ".onnx") for name in model_names]
        else:
            wakeword_models = [os.path.join(models_dir, "hey_jarvis_v0.1.onnx")]
            
        self.model = Model(
            wakeword_models=wakeword_models,
            inference_framework="onnx",
            melspec_model_path=os.path.join(models_dir, "melspectrogram.onnx"),
            embedding_model_path=os.path.join(models_dir, "embedding_model.onnx")
        )

    def detect(self, audio_chunk):
        # Expects 16kHz audio chunk
        self.model.predict(audio_chunk)
        
        max_val = 0
        for v in self.model.prediction_buffer.values():
            if v[-1] > max_val:
                max_val = v[-1]
        
        if max_val > 0.1: # Debug low-level triggers
             print(f"DEBUG: Max confidence: {max_val:.2f}", end="\r")

        if max_val > 0.5:
            print(f"\nDetection confirmed: {max_val:.2f}")
            return True
        return False
