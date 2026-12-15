# SalesGenie AI — Complete DevOps Engineering Report (Days 1–50)

**Intern Name:** Jayant  
**Role:** Database / DevOps Engineer  
**Project:** SalesGenie AI (AI Sales Assistant & Lead Intelligence Platform)  
**Branch:** `feature/devops-41-50`  
**Repository:** `https://github.com/rani400/Ai-powered-intelligent-sales-forecasting-platform-using-predictive-Analytics`  
**Date:** 2026-12-15  

---

## 1. Executive Summary

This report documents the complete **Database & DevOps Engineering** work for **SalesGenie AI**, covering both:
1. **40-Day Core SDLC Foundation (100% Complete):** PostgreSQL 16 + SQLAlchemy + Alembic migrations (`0001`–`0008`), Dockerization (`Dockerfile`, `docker-compose.yml`, `.dockerignore`), and environment configuration.
2. **Days 41–50 Extension Plan (`DEV-01` through `DEV-07` — 100% Complete):** Security hardening, staging latency benchmarking, Trivy vulnerability scanning, non-root containerization, Ollama fallback documentation, GitHub Actions CI/CD, PostgreSQL backup/restore & Alembic rollback drills, and production deployment documentation.

---

## 2. System & Deployment Architecture

```mermaid
flowchart LR
    User["User / Browser"] -->|"127.0.0.1:8501"| FE["Streamlit Frontend\n(infosis-frontend)\nUser: appuser"]
    FE -->|"http://backend:8000"| BE["FastAPI Backend\n(infosis-backend)\nUser: appuser"]
    BE -->|"postgresql+psycopg://postgres:5432"| DB[("PostgreSQL 16 Alpine\n(infosis-postgres)\nVolume: db_data")]
    BE -.->|"Fallback: LLM_PROVIDER=ollama"| OL["Ollama Sidecar / Host\n(:11434)"]
```

---

## 3. 40-Day Core DevOps Foundation (Verified on `main`)

| Component | File / Artifact | Status | Details |
| :--- | :--- | :---: | :--- |
| **Container Image** | `Dockerfile` | Complete | `python:3.12-slim`, runs `alembic upgrade head` then `uvicorn app.main:app` |
| **Orchestration** | `docker-compose.yml` | Complete | 3 services (`postgres`, `backend`, `frontend`), healthcheck, persistent `db_data` volume |
| **Build Context** | `.dockerignore` | Complete | Default-deny (`**`) with explicit allowlist for app, frontend, migrations, and artifacts |
| **DB Migrations** | `migrations/versions/` | Complete | 8 Alembic revisions (`0001_initial_four_modules.py` → `0008_login_rate_limit.py`) |
| **Environment** | `.env.example` | Complete | Template for DB, JWT, CORS, LLM, HubSpot, Salesforce, and Google OAuth |

---

## 4. Days 41–50 Extension Plan (`DEV-01` to `DEV-07`)

### Summary Tracker

| Task ID | Day | Theme | Activity | Status | Evidence File |
| :--- | :---: | :--- | :--- | :---: | :--- |
| **DEV-01** | 41 | Gap Audit & Planning | Compose & secrets checklist | Done | `docs/devops/DEV-01-compose-secrets-checklist.md` |
| **DEV-02** | 42 | Performance & Load | Staging latency benchmark | Done | `docs/devops/DEV-02-staging-latency-benchmark.md` |
| **DEV-03** | 43 | Security Hardening | Trivy image scan & non-root containers | Done | `Dockerfile`, `docs/devops/DEV-03-trivy-nonroot.md` |
| **DEV-04** | 44 | Integration & Fallback | Ollama fallback prod docs | Done | `docs/devops/DEV-04-ollama-fallback-prod.md` |
| **DEV-05** | 47 | Monitoring & CI/CD | GitHub Actions CI/CD | Done | `docs/devops/ci.yml` |
| **DEV-06** | 47 | Backup & Rollback | Backup, restore & rollback drills | Done | `docs/devops/DEV-06-backup-restore-rollback.md` |
| **DEV-07** | 48 | Docs & KT | Deployment guide & `.env.example` | Done | `docs/devops/DEV-07-deployment-guide.md`, `.env.example` |

---

### DEV-01: Docker Compose & Secrets Checklist
- **Objective:** Audit `docker-compose.yml`, `.dockerignore`, and `.env.example` for secret hygiene and production readiness.
- **Key Findings & Actions:**
  - Verified `POSTGRES_PASSWORD` and `SALESGENIE_JWT_SECRET` use `:?` fail-fast syntax in `docker-compose.yml`.
  - Verified host ports are bound strictly to `127.0.0.1:8000` and `127.0.0.1:8501`.
  - Verified Postgres healthcheck (`pg_isready -U salesgenie -d salesgenie`, `interval: 5s`, `retries: 10`).
  - Identified that `SALESGENIE_JWT_SECRET` was missing from `.env.example` and `Dockerfile` ran as `root` (resolved in `DEV-03` and `DEV-07`).

---

### DEV-02: Staging Latency Benchmark
- **Objective:** Build and boot the full Docker Compose stack and measure endpoint latency.
- **Stack Status (`docker compose ps`):**
  - `infosis-postgres-1` (`postgres:16-alpine`) — **Up (healthy)**
  - `infosis-backend-1` (`infosis-backend`) — **Up** (`127.0.0.1:8000->8000/tcp`)
  - `infosis-frontend-1` (`infosis-frontend`) — **Up** (`127.0.0.1:8501->8501/tcp`)
- **Benchmark Results (30 sequential HTTP GET requests per endpoint):**

| Service | Endpoint | HTTP Status | Min | Avg | p50 | p95 | Max |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Backend (FastAPI)** | `http://127.0.0.1:8000/health` | `200` | 3.08 ms | 13.80 ms | 6.48 ms | 27.49 ms | 127.24 ms |
| **Frontend (Streamlit)** | `http://127.0.0.1:8501/_stcore/health` | `200` | 2.37 ms | 6.69 ms | 3.60 ms | 18.27 ms | 26.54 ms |

---

### DEV-03: Trivy Image Scan & Non-Root Container
- **Non-Root Hardening (`Dockerfile`):**
  ```dockerfile
  RUN useradd --create-home --shell /bin/bash appuser && chown -R appuser:appuser /opt/salesgenie
  USER appuser
  ```
- **Verification:**
  ```powershell
  docker compose run --rm --no-deps backend whoami
  # Output: appuser
  ```
- **Trivy Vulnerability Scan:**
  - Command: `docker run --rm -v //var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest image --severity HIGH,CRITICAL --ignore-unfixed --format table infosis-backend:latest`
  - Findings: Flagged upstream Debian 13 (`trixie`) OS packages with available fixes (`libzstd1` `CVE-2026-124851`, `openssl` / `openssl-provider-legacy` `CVE-2026-107494`, `CVE-2026-124709`).

---

### DEV-04: Ollama Fallback Production Documentation
- **Objective:** Document production configuration for local/self-hosted Ollama fallback when cloud LLM providers (Gemini/OpenAI) are unavailable or rate-limited.
- **Configuration:**
  - `LLM_PROVIDER=ollama`
  - `LLM_API_URL=http://host.docker.internal:11434/api/generate` (or `http://ollama:11434/api/generate` with Compose sidecar)
  - `LLM_MODEL=llama3.2:3b`

---

### DEV-05: GitHub Actions CI/CD

```mermaid
flowchart LR
    A["Push / PR to main"] --> B["Job 1: test\nPython 3.12 + pytest -q"]
    B --> C["Job 2: docker-build-and-scan\ndocker build"]
    C --> D["Trivy Vulnerability Scan\nHIGH, CRITICAL"]
```

- **Workflow File:** `docs/devops/ci.yml` (ready to be placed in `.github/workflows/ci.yml` by repository owner).
- **Jobs:**
  1. `test`: Sets up Python 3.12, installs `requirements.txt`, and runs `pytest -q` with SQLite + mock LLM.
  2. `docker-build-and-scan`: Builds `salesgenie-backend:ci` and runs `aquasecurity/trivy-action@0.28.0`.

---

### DEV-06: Backup, Restore & Rollback Drills
- **PostgreSQL Backup Drill:**
  ```powershell
  docker compose exec -T postgres pg_dump -U salesgenie -d salesgenie > backup_drill.sql
  # Verified output: 59,392 bytes
  ```
- **Alembic Schema Rollback Drill (Live Postgres):**
  1. `alembic current` → `0008 (head)`
  2. `alembic downgrade -1` → `Running downgrade 0008 -> 0007, Database-backed login rate limiting.`
  3. `alembic upgrade head` → `Running upgrade 0007 -> 0008, Database-backed login rate limiting.`

---

### DEV-07: Deployment Guide & `.env.example`
- Updated `.env.example` to include `POSTGRES_PASSWORD` and `SALESGENIE_JWT_SECRET`.
- Created `docs/devops/DEV-07-deployment-guide.md` covering prerequisites, quick-start commands, health checks, and manual backup procedures.
