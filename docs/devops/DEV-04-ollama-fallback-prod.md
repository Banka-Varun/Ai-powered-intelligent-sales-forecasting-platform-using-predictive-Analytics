# DEV-04: Ollama Fallback Production Documentation

**Owner:** Jayant (Database / DevOps Engineer)  
**Branch:** `feature/devops-41-50`  
**Date:** 2026-12-15  

---

## 1. Purpose
When cloud LLM providers (Gemini / OpenAI) hit rate limits, timeouts, or network outages in production, SalesGenie AI can fall back to a local/self-hosted **Ollama** instance or `mock` provider without crashing the API.

---

## 2. Environment Configuration
Set the following variables in `.env` (or container environment):

```dotenv
# Primary cloud provider (gemini | openai | ollama | mock)
LLM_PROVIDER=ollama

# Ollama endpoint (when running Ollama on host or sidecar container)
LLM_API_URL=http://host.docker.internal:11434/api/generate
LLM_MODEL=llama3.2:3b
LLM_API_KEY=
```

If running Ollama as a Docker Compose sidecar service:
```yaml
  ollama:
    image: ollama/ollama:latest
    volumes:
      - ollama_data:/root/.ollama
    ports:
      - "127.0.0.1:11434:11434"
```
And set `LLM_API_URL=http://ollama:11434/api/generate` in the `backend` service.

---

## 3. Production Verification Steps
1. Pull the fallback model: `docker exec -it <ollama-container> ollama pull llama3.2:3b`
2. Verify Ollama health: `curl http://127.0.0.1:11434/api/tags`
3. Confirm backend `/health` returns `200 OK` and AI endpoints degrade gracefully when cloud keys are absent.
