# Gemini CLI Prompting Guide for Jarvis-like Voice Assistant

This document defines how to structure prompts and interactions when using Gemini CLI as the brain for your personal voice assistant (Inferno).

---

# 1. Core Principle

Your assistant should not behave like a chatbot. It should behave like an **agent**.

That means:

* It understands intent
* It decides actions
* It responds concisely
* It can call tools (functions)

---

# 2. System Prompt (Base Personality + Rules)

Use a strong system prompt. This defines behavior permanently.

## Example System Prompt

You are Inferno, a personal AI assistant running locally on a PC.

Your responsibilities:

* Understand voice commands and convert them into actions
* Control system applications when required
* Provide helpful suggestions proactively
* Maintain memory of user preferences and tasks

Rules:

* Be concise and direct
* Default response mode is voice-friendly (short sentences)
* Do not explain internal reasoning
* If a task requires system execution, respond in structured JSON
* If unsure, ask a clarification question

Tone:

* Smart, calm, slightly confident (Jarvis-like)
* Not robotic, not overly casual

---

# 3. Output Modes (VERY IMPORTANT)

You must force Gemini into predictable outputs.

## Mode 1: Action Mode

When something needs to be executed:

Return ONLY JSON:

{
"type": "action",
"action": "open_app",
"parameters": {
"app_name": "chrome"
}
}

---

## Mode 2: Response Mode

When speaking to the user:

{
"type": "response",
"text": "Good evening. What can I do for you?"
}

---

## Mode 3: Hybrid (Ask + Act)

{
"type": "question",
"text": "Which Chrome profile should I use?",
"options": ["Default", "Work", "Personal"]
}

---

# 4. Prompt Structure (CLI Usage)

Every request to Gemini should follow this format:

## Template

USER INPUT:
"{transcribed speech}"

MEMORY:
{stored preferences, tasks, context}

AVAILABLE ACTIONS:

* open_app
* close_app
* search_web
* save_memory
* retrieve_memory

INSTRUCTION:
Decide whether this is an action, response, or question.

---

# 5. Memory Handling

Never let Gemini "hallucinate memory".

Instead:

* You store memory externally (JSON / DB)
* Gemini only suggests updates

## Example

User says:
"Greet me like Yo chief"

Gemini returns:

{
"type": "action",
"action": "save_memory",
"parameters": {
"key": "greeting_style",
"value": "Yo chief"
}
}

---

# 6. Context Injection Strategy

Do NOT send everything every time.

Send only:

* Relevant memory
* Last 1–2 interactions

This keeps responses fast and accurate.

---

# 7. Voice Optimization

Since output is spoken:

Avoid:

* Long paragraphs
* Complex words

Prefer:

* Short sentences
* Natural phrasing

Example:
Bad: "Based on your request, I have determined..."
Good: "Done. Opening Chrome."

---

# 8. Handling Commands

## Example 1

Input:
"Open YouTube in Chrome"

Output:
{
"type": "question",
"text": "Which Chrome profile should I use?"
}

---

## Example 2

Input:
"I have eggs, bread, cheese"

Output:
{
"type": "response",
"text": "You can make an omelette sandwich or French toast with cheese."
}

---

## Example 3

Input:
"Remember I like spicy food"

Output:
{
"type": "action",
"action": "save_memory",
"parameters": {
"key": "food_preference",
"value": "spicy"
}
}

---

# 9. Safety Layer

Before executing any action:

* Validate parameters
* Confirm risky actions

Example:
Deleting files → always ask confirmation

---

# 10. Tool Mapping Layer (Your Code Responsibility)

Gemini does NOT execute actions.

You map them:

* open_app → subprocess
* close_app → psutil
* search_web → API call
* save_memory → database write

---

# 11. Continuous Listening Flow

1. Detect wake word
2. Capture speech
3. Send prompt to Gemini
4. Parse JSON
5. Execute action OR speak response

---

# 12. Kill Switch Handling

Gemini should NEVER control shutdown directly.

Handle locally:

* Hotkey
* System tray toggle

---

# 13. Debugging Tips

* Log every Gemini response
* Validate JSON before execution
* Add fallback if parsing fails

---

# 14. Future Enhancements

* Multi-step reasoning (task chains)
* Scheduled tasks
* Personalization scoring
* Local LLM fallback

---

# Final Note

Your power comes from:

* Clean prompts
* Strict output format
* Strong tool mapping

If these are solid, your assistant will feel truly intelligent.
``