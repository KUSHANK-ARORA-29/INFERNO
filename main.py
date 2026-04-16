import os
from dotenv import load_dotenv
from src.orchestrator import InfernoOrchestrator

def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in .env")
        return

    inferno = InfernoOrchestrator(api_key)
    print("Inferno Core Online. Type 'exit' to quit.")
    
    while True:
        try:
            user_input = input("You: ")
            if user_input.lower() in ['exit', 'quit']:
                break
            
            response = inferno.process_input(user_input)
            print(f"Inferno: {response}")
        except EOFError:
            break
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()
