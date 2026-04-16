# Design Spec: Inferno SDK Refactor (Legacy to Modern)

**Date:** 2026-04-16
**Topic:** Transitioning to google-genai SDK
**Status:** Draft

## 1. Overview
Upgrading Inferno's core communication layer to use the modern `google-genai` SDK. This refactor addresses deprecation warnings and enhances system reliability through native structured output (JSON) enforcement.

## 2. Architecture (Modernized Brain)
The refactor focuses on the `InfernoBrain` class while simplifying the `ActionDispatcher` parsing logic.

### Components
- **`InfernoBrain`**: Updated to use the new `genai.Client`. It will now explicitly configure the model to return raw JSON objects.
- **`ActionDispatcher`**: Simplified to remove manual markdown stripping, as the Brain will now provide clean JSON directly from the SDK.
- **`requirements.txt`**: Updated to include the new `google-genai` package and remove the deprecated `google-generativeai`.

## 3. Data Flow
1. **Request**: `InfernoBrain` builds the prompt as before.
2. **Inference**: `client.models.generate_content()` is called with `response_mime_type="application/json"`.
3. **Response**: Gemini returns a raw JSON string (e.g., `{"type": "response", "text": "Hello"}`).
4. **Parsing**: `ActionDispatcher.parse()` performs a direct `json.loads()` on the string.
5. **Dispatching**: The Orchestrator continues to route actions and responses as normal.

## 4. Technical Stack
- **Legacy SDK**: `google-generativeai` (Deprecated)
- **New SDK**: `google-genai`
- **JSON Enforcement**: Native SDK `response_mime_type`
- **Language**: Python 3.10+

## 5. Success Criteria
- The deprecation warning for `google-generativeai` is resolved.
- All 24 existing tests pass after minor adjustments to mocks.
- Responses from the Brain no longer contain markdown code blocks (```json ... ```).
- The system is more robust against malformed JSON responses due to API-level enforcement.

## 6. Implementation Phases
- **Phase 1**: Dependency update and installation.
- **Phase 2**: `InfernoBrain` migration to `genai.Client`.
- **Phase 3**: `ActionDispatcher` parsing simplification.
- **Phase 4**: Verification and regression testing.
