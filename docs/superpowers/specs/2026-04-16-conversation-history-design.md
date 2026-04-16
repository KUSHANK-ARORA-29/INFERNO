# Design Spec: Inferno Conversation History (Hybrid Architecture)

**Date:** 2026-04-16
**Topic:** Conversation History and Memory Promotion
**Status:** Draft

## 1. Overview
Implementing a hybrid memory system for Inferno. This system combines "short-term" dialogue context (rolling window of recent messages) with "long-term" persistent memory (facts and preferences stored in `memory.json`).

## 2. Architecture (Hybrid DB & Promotion)
The system uses a local SQLite database for exhaustive message logging and a promotion mechanism to distill important facts into long-term storage.

### Components
- **`HistoryManager`**: Manages the `conversation.db` SQLite database. It logs every user input and assistant response with timestamps and roles.
- **`ContextEngine`**: Retrieves the most recent $N$ messages (default: 10) from the database to provide immediate conversational context to the LLM.
- **`MemoryPromoter`**: An automated or user-triggered mechanism that identifies persistent facts within the conversation history and "promotes" them to the `MemoryManager` (`memory.json`).
- **`InfernoBrain` (Updated)**: Modified to accept and process the conversation history alongside the system prompt and current memory.

## 3. Data Flow
1. **Log Input**: User message is received and immediately logged to `conversation.db`.
2. **Fetch Context**: `HistoryManager` retrieves the last 10 messages.
3. **Prompt Construction**: `InfernoBrain` builds a prompt containing:
   - System Rules (Personality)
   - Long-term Memory (Facts/Preferences)
   - Short-term History (Recent dialogue)
   - User Input
4. **Inference**: Gemini returns a JSON response.
5. **Log Output**: Inferno's response is logged to `conversation.db`.
6. **Promotion**: If the response includes a `save_memory` action, `MemoryManager` updates the long-term store.

## 4. Technical Stack
- **Database**: SQLite (via `sqlite3` standard library)
- **Persistence**: `conversation.db` (Messages), `memory.json` (Facts)
- **Logic**: Python 3.10+
- **LLM**: Gemini 2.0 Flash (for context processing)

## 5. Success Criteria
- Inferno remembers details mentioned earlier in the same session (e.g., "As I said before...").
- Significant facts (e.g., "I like coffee") are correctly promoted to `memory.json`.
- The system prompt effectively manages the balance between history and instructions.
- Database operations are non-blocking and atomic.

## 6. Implementation Phases
- **Phase 1**: `HistoryManager` and SQLite schema setup.
- **Phase 2**: `ContextEngine` integration with `InfernoBrain` prompt construction.
- **Phase 3**: Orchestrator updates to log every turn.
- **Phase 4**: Memory promotion logic (Auto and Explicit).
