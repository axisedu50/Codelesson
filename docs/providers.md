# Configuring LLM Providers

Codelesson supports Google Gemini (API key or Vertex AI) as well as any OpenAI-compatible `/v1/chat/completions` endpoint.

## Google Gemini

- `GEMINI_API_KEY`: Standard Gemini API key.
- `GEMINI_PROJECT_ID` + `GEMINI_LOCATION`: Enables Vertex AI mode.
- `GEMINI_MODEL`: Defaults to `gemini-2.5-pro`.

## OpenAI-Compatible Endpoints (Ollama, OpenRouter, xAI)

Set `LLM_PROVIDER=<NAME>` and define `<NAME>_MODEL`, `<NAME>_BASE_URL`, and (when required) `<NAME>_API_KEY`.
