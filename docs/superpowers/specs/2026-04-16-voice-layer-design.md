# Design Spec: Inferno Voice Layer (Local)

**Date:** 2026-04-16
**Topic:** Inferno Voice Layer Implementation (Approach 2: Concurrent Loop)
**Status:** Draft

## 1. Overview
Implementing a fully local, Jarvis-like voice interface for Inferno. This layer enables hands-free interaction via wake-word detection, high-performance speech-to-text (STT), and neural text-to-speech (TTS).

## 2. Architecture (Concurrent Loop)
The voice layer operates using three concurrent threads to ensure responsiveness and support for "barge-in" (interrupting the assistant).

### Components
- **`VoiceListener` (Background Thread)**:
  - Uses `OpenWakeWord` for low-latency wake-word detection.
  - Monitors the microphone continuously.
  - When "Inferno" is detected, it triggers audio recording for the user's command.
- **`Transcriber` (STT Thread)**:
  - Uses `Faster-Whisper` (Local) to convert captured audio into text.
  - Leverages VAD (Voice Activity Detection) to stop recording automatically during silence.
- **`SpeechSynthesizer` (TTS Thread)**:
  - Uses `Piper` for high-quality, neural local speech synthesis.
  - Manages an audio playback queue.
  - Includes an emergency "Kill Switch" to stop playback if a new wake word is detected.
- **`VoiceOrchestrator`**:
  - Bridges the existing `InfernoOrchestrator` with the new voice threads.

## 3. Data Flow
1. **Idle**: `VoiceListener` listens for "Inferno".
2. **Detection**: `VoiceListener` detects wake word, plays a subtle "listening" tone (optional), and starts recording.
3. **Speech**: User speaks; `Transcriber` converts audio to text once VAD detects silence.
4. **Thought**: Text is sent to `InfernoOrchestrator` -> Gemini API.
5. **Response**: JSON response is parsed; text is sent to `SpeechSynthesizer`.
6. **Barge-in**: If a wake word is detected while `SpeechSynthesizer` is talking, playback is killed immediately.

## 4. Technical Stack
- **STT**: `Faster-Whisper`
- **TTS**: `Piper`
- **Wake Word**: `OpenWakeWord`
- **Audio I/O**: `PyAudio` / `SoundDevice`
- **VAD**: `webrtcvad`

## 5. Success Criteria
- Wake word detection works with <500ms latency.
- STT accuracy is sufficient for general commands.
- TTS playback is clear and feels natural (Jarvis-like).
- The user can interrupt Inferno while it is speaking.

## 6. Implementation Phases
- **Phase 1**: Hardware check and basic audio capture/playback.
- **Phase 2**: Wake word detection (OpenWakeWord) integration.
- **Phase 3**: Local STT (Faster-Whisper) and TTS (Piper) wrappers.
- **Phase 4**: Concurrent loop management and barge-in logic.
