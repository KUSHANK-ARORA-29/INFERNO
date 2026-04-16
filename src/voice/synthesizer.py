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
