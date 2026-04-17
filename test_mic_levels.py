import pyaudio
import numpy as np

def test_mic(index):
    p = pyaudio.PyAudio()
    try:
        stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            input_device_index=index,
            frames_per_buffer=1280
        )
        print(f"Testing Microphone at Index {index}. Speak into it! Press Ctrl+C to stop.")
        while True:
            data = stream.read(1280, exception_on_overflow=False)
            audio_data = np.frombuffer(data, dtype=np.int16)
            peak = np.abs(audio_data).max()
            print(f"Peak Amplitude: {peak}", end="\r")
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()

if __name__ == "__main__":
    import sys
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    test_mic(idx)
