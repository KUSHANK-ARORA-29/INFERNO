# Design: Inferno UI and Lifecycle Management

## 1. Objectives
- Implement a system tray icon (flame style) to serve as a persistent agent.
- Provide a "Kill Switch" (Quit) via the tray icon.
- Show a visual popup when "Hey Jarvis" (Inferno) is detected.
- Configure the application to start automatically with Windows.

## 2. Components

### A. System Tray (pystray)
- Runs in the main thread.
- Displays a flame icon.
- Menu:
  - **Status**: (Listening...)
  - **Quit**: Stops the background threads and exits.

### B. Detection Popup (tkinter)
- A small, borderless, semi-transparent window that appears briefly on detection.
- Disappears automatically after a few seconds or when processing completes.

### C. Background Thread (VoiceOrchestrator)
- The voice processing loop moves to a daemon thread.
- Communicates detection events to the UI thread via a queue or callback.

### D. Startup Configuration
- A VBS script wrapper (`inferno_bg.vbs`) to run the python process without a console window.
- A shortcut in `shell:startup`.

## 3. Implementation Plan
1. Add `pystray` and `Pillow` to `requirements.txt`.
2. Create `src/voice/ui.py` for Tray and Popup logic.
3. Modify `voice_main.py` to initialize the UI and run Orchestrator in a thread.
4. Create a startup script.

## 4. Dependencies
- `pystray`: Tray icon management.
- `Pillow`: Image processing for the icon.
- `tkinter`: Built-in for the popup.
