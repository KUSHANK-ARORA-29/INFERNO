import pyaudio
import numpy as np

class AudioIO:
    def __init__(self, rate=16000, chunk=1280, input_device_index=None):
        self.rate = rate
        self.chunk = chunk
        self.input_device_index = input_device_index
        self.p = pyaudio.PyAudio()

    def get_stream(self):
        return self.p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.rate,
            input=True,
            input_device_index=self.input_device_index,
            frames_per_buffer=self.chunk
        )
    
    def play_audio(self, data, rate=None):
        play_rate = rate if rate else self.rate
        stream = self.p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=play_rate,
            output=True
        )
        stream.write(data)
        stream.stop_stream()
        stream.close()
