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
