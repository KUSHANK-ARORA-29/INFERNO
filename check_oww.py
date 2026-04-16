from openwakeword.model import Model
try:
    m = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")
    print("Success")
except Exception as e:
    print(f"Error: {e}")
