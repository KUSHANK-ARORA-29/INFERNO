import os
import threading
from dotenv import load_dotenv
from src.voice.orchestrator import VoiceOrchestrator
from src.voice.ui import InfernoUI

def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    tts_model = os.getenv("PIPER_MODEL_PATH", "models/en_US-lessac-medium.onnx")
    mic_index = int(os.getenv("MIC_INDEX", 1))
    
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env")
        return

    def on_quit():
        print("Shutting down...")
        os._exit(0)

    ui = InfernoUI(on_quit_callback=on_quit)
    voice_engine = VoiceOrchestrator(
        api_key, 
        tts_model, 
        on_detect_callback=ui.show_popup,
        input_device_index=mic_index
    )

    print("Starting Inferno Voice Layer...")
    
    # Start voice engine in a daemon thread
    voice_thread = threading.Thread(target=voice_engine.run, daemon=True)
    voice_thread.start()

    # Run UI in the main thread (required for Tkinter/pystray)
    try:
        ui.run()
    except KeyboardInterrupt:
        on_quit()

if __name__ == "__main__":
    main()
