# Design Spec: Inferno Tool Mapping (Application Management)

**Date:** 2026-04-16
**Topic:** Tool Mapping Implementation (Phase 1: Application Management)
**Status:** Draft

## 1. Overview
Implementing the first set of "Action" capabilities for Inferno, focusing on local application discovery and execution on Windows. This enables the assistant to fulfill commands like "Open Chrome" or "Launch Spotify."

## 2. Architecture (System Scanner & Cache)
The system uses an automated discovery mechanism to identify installed software and a persistent cache to ensure fast execution.

### Components
- **`AppManager`**: The top-level interface for application operations. It handles fuzzy name resolution (e.g., "Chrome" -> "google-chrome.exe").
- **`AppCache`**: Manages the `app_index.json` file, which stores mappings of application names to their absolute file paths.
- **`SystemScanner`**: A background utility that crawls standard Windows installation directories to populate the cache.
- **`AppLauncher`**: Responsible for spawning the application process in a detached state.

## 3. Data Flow
1. **Request**: `ActionDispatcher` receives an `open_app` action from the Brain.
2. **Lookup**: `AppManager` queries `AppCache` for the requested name.
3. **Discovery (Fallback)**: If the app is missing from the cache, `SystemScanner` performs a targeted crawl of common paths.
4. **Resolution**: `AppManager` applies fuzzy matching to find the best `.exe` match.
5. **Execution**: `AppLauncher` uses `os.startfile()` to launch the application.
6. **Confirmation**: A success/failure response is returned to the Orchestrator for voice/text output.

## 4. Technical Stack
- **Language**: Python 3.10+
- **Matching**: `difflib` (Standard Library)
- **Execution**: `os` and `subprocess` modules
- **Search Paths**:
  - `C:\Program Files`
  - `C:\Program Files (x86)`
  - `%LOCALAPPDATA%\Programs`
  - `%APPDATA%\Microsoft\Windows\Start Menu\Programs` (for shortcuts)

## 5. Success Criteria
- Common browsers (Chrome/Edge) and editors (VS Code) are discovered automatically.
- Application launch latency is <1 second (when cached).
- Fuzzy matching correctly resolves "Chrome" to the full Google Chrome path.
- The assistant provides clear feedback if an application cannot be found.

## 6. Implementation Phases
- **Phase 1**: `AppCache` and basic `SystemScanner` (limited paths).
- **Phase 2**: Fuzzy matching and `AppLauncher` implementation.
- **Phase 3**: Integration with `ActionDispatcher`.
- **Phase 4**: Expanded scanning and custom alias support.
