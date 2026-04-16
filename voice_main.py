import os
from dotenv import load_dotenv
from src.voice.orchestrator import VoiceOrchestrator

def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    tts_model = os.getenv("PIPER_MODEL_PATH", "models/en_US-lessac-medium.onnx")
    
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env")
        return

    voice_engine = VoiceOrchestrator(api_key, tts_model)
    print("Starting Inferno Voice Layer...")
    try:
        voice_engine.run()
    except KeyboardInterrupt:
        print("Shutting down...")

if __name__ == "__main__":
    main()
