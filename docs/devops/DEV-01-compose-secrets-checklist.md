# DEV-01: Docker Compose & Secrets Checklist

**Owner:** Jayant (Database / DevOps Engineer)  
**Branch:** `feature/devops-41-50`  
**Date:** 2026-12-15  

---

## 1. `docker-compose.yml` Audit

| Check | Status | Notes |
| :--- | :---: | :--- |
| Required secrets enforced (`:?` syntax) | Pass | `POSTGRES_PASSWORD` and `SALESGENIE_JWT_SECRET` fail fast if unset |
| Localhost port binding | Pass | `127.0.0.1:8000:8000` and `127.0.0.1:8501:8501` (not exposed to `0.0.0.0` on host) |
| Postgres healthcheck | Pass | `pg_isready -U salesgenie -d salesgenie` (`interval: 5s`, `timeout: 3s`, `retries: 10`) |
| Persistent DB volume | Pass | Named volume `db_data:/var/lib/postgresql/data` |
| Backend depends on healthy DB | Pass | `depends_on: postgres: condition: service_healthy` |
| No hardcoded credentials in Compose | Pass | All secrets injected via `.env` / environment variables |
| Backend/Frontend healthchecks | Gap (Tracked) | Add container healthchecks for `backend` (`/health`) and `frontend` |

---

## 2. `.dockerignore` & Image Hygiene Audit

| Check | Status | Notes |
| :--- | :---: | :--- |
| Default-deny (`**`) | Pass | Only explicitly allowlisted files/directories are copied |
| `.env` / `.git` excluded | Pass | `**/.*/**` excludes `.env`, `.git`, etc. (with `!.streamlit/config.toml` allowlisted) |
| `__pycache__` excluded | Pass | `**/__pycache__/**` excluded |
| Non-root user in `Dockerfile` | Gap (DEV-03) | Currently runs as `root`; will be fixed in `DEV-03` |

---

## 3. Secrets & `.env.example` Audit

| Secret / Variable | In `.env.example`? | Required in Compose? | Action |
| :--- | :---: | :---: | :--- |
| `POSTGRES_PASSWORD` | Commented | Yes | Uncomment/document clearly in `DEV-07` |
| `SALESGENIE_JWT_SECRET` | **Missing** | Yes | Add to `.env.example` in `DEV-07` |
| `CRM_ADMIN_KEY` | Yes (empty) | Optional | Keep empty in example; set in private `.env` |
| `HUBSPOT_ENCRYPTION_KEY` | Yes (empty) | Optional | Keep empty in example; set in private `.env` |
| `GOOGLE_CLIENT_ID` / `SECRET` | Yes (empty) | Optional | Keep empty in example; set in private `.env` |
| `LLM_API_KEY` | Yes (empty) | Optional | Keep empty in example; set in private `.env` |
| `env.example` (duplicate) | Present | No | Consolidate or document alongside `.env.example` in `DEV-07` |

---

## 4. Security Rules Verified
- `.env` is listed in `.gitignore` and never committed.
- No real API keys, JWT secrets, or database passwords are present in `docker-compose.yml`, `Dockerfile`, or `.env.example`.
