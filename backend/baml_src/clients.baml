// BAML Named Client — Cloudflare AI Gateway
// All LLM calls must route through CF AI Gateway (REM-8).
// The base_url and api_key are injected via environment variables
// at import time by app/integrations/baml_setup.py.
//
// Provider: openai (CF Gateway proxies OpenAI-compatible APIs)
// Model: overridable via BAML_GLOSSARY_MODEL env var

client<llm> CFGateway {
  provider "openai"
  options {
    model env.BAML_GLOSSARY_MODEL
    api_key env.BAML_GLOSSARY_API_KEY
    base_url env.BAML_GLOSSARY_BASE_URL
    temperature 0.1
  }
}
