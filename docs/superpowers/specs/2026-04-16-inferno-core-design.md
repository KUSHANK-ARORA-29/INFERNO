# Design Spec: Inferno Core Engine

**Date:** 2026-04-16
**Topic:** Inferno Core Engine Implementation
**Status:** Draft

## 1. Overview
Implementing the core agentic brain for "Inferno," a Jarvis-like voice assistant. The engine focuses on structured JSON output, memory persistence, and tool dispatching as defined in `GEMINI.md.py`.

## 2. Architecture (Structured Engine)
The system follows a modular class-based architecture to ensure separation of concerns and ease of testing.

### Components
- **`MemoryManager`**: Manages a local `memory.json` file for long-term storage of user preferences and facts.
- **`InfernoBrain`**: Wraps the Gemini API, handles prompt construction (injecting system rules and memory), and enforces JSON output.
- **`ActionDispatcher`**: Validates the LLM's JSON response and maps actions to local Python functions.
- **`InfernoOrchestrator`**: Coordinates the flow: Input -> Brain -> Dispatcher -> Output/Action.

## 3. Data Flow
1. User provides input (text-based for this phase).
2. Orchestrator gathers context from `MemoryManager`.
3. `InfernoBrain` sends the prompt to Gemini.
4. Gemini returns a JSON string in one of three modes: `action`, `response`, or `question`.
5. `ActionDispatcher` parses the JSON and executes the corresponding logic.
6. If memory updates are requested, `MemoryManager` persists them.

## 4. Technical Stack
- **Language**: Python 3.10+
- **LLM**: Google Gemini API (via `google-generativeai`)
- **Persistence**: Local JSON file (`memory.json`)
- **Configuration**: `.env` for API keys

## 5. Success Criteria
- Valid JSON is produced and parsed successfully for 95%+ of requests.
- Memory persists correctly between sessions.
- Actions (e.g., `save_memory`) are executed automatically by the dispatcher.
- The system prompt effectively maintains a "Jarvis-like" tone.

## 6. Implementation Phases
- **Phase 1**: Environment setup and API connectivity.
- **Phase 2**: `MemoryManager` and `InfernoBrain` development.
- **Phase 3**: `ActionDispatcher` and the `InfernoOrchestrator` loop.
- **Phase 4**: Basic tool implementation (e.g., `open_app` placeholder).
