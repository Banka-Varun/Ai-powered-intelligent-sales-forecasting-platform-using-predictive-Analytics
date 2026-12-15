# SalesGenie AI — DevOps Complete Report (Days 41–50: DEV-01 to DEV-07)

**Intern Name:** Jayant  
**Role:** Database / DevOps Engineer  
**Branch:** `feature/devops-41-50`  
**Repository:** `https://github.com/rani400/Ai-powered-intelligent-sales-forecasting-platform-using-predictive-Analytics`  
**Date:** 2026-12-15  

---

## Summary of All 7 Tasks

| Task ID | Day | Activity | Status | Evidence File in Repo |
| :--- | :---: | :--- | :---: | :--- |
| **DEV-01** | 41 | Compose & secrets checklist | Done | `docs/devops/DEV-01-compose-secrets-checklist.md` |
| **DEV-02** | 42 | Staging latency benchmark | Done | `docs/devops/DEV-02-staging-latency-benchmark.md` |
| **DEV-03** | 43 | Trivy image scan & non-root containers | Done | `Dockerfile`, `docs/devops/DEV-03-trivy-nonroot.md` |
| **DEV-04** | 44 | Ollama fallback prod docs | Done | `docs/devops/DEV-04-ollama-fallback-prod.md` |
| **DEV-05** | 47 | GitHub Actions CI/CD | Done | `.github/workflows/ci.yml` |
| **DEV-06** | 47 | Backup, restore & rollback drills | Done | `docs/devops/DEV-06-backup-restore-rollback.md` |
| **DEV-07** | 48 | Deployment guide & `.env.example` | Done | `docs/devops/DEV-07-deployment-guide.md`, `.env.example` |

---

## Detailed Activity Breakdown & Verification

### DEV-01: Compose & Secrets Checklist
- Audited `docker-compose.yml`, `Dockerfile`, `.dockerignore`, and `.env.example`.
- Verified `POSTGRES_PASSWORD` and `SALESGENIE_JWT_SECRET` are enforced via `:?` syntax in `docker-compose.yml`.
- Verified localhost-only port bindings (`127.0.0.1:8000` and `127.0.0.1:8501`), Postgres healthcheck (`pg_isready`), and `.dockerignore` default-deny rules.

### DEV-02: Staging Latency Benchmark
- Built and started the full stack with `docker compose up -d --build` (`postgres:16-alpine`, `infosis-backend`, `infosis-frontend`).
- Ran 30 sequential HTTP GET requests per endpoint:
  - **Backend (`http://127.0.0.1:8000/health`)**: `200 OK` | min `3.08 ms` | avg `13.80 ms` | p50 `6.48 ms` | p95 `27.49 ms` | max `127.24 ms`
  - **Frontend (`http://127.0.0.1:8501/_stcore/health`)**: `200 OK` | min `2.37 ms` | avg `6.69 ms` | p50 `3.60 ms` | p95 `18.27 ms` | max `26.54 ms`

### DEV-03: Trivy Image Scan & Non-Root Container
- Updated `Dockerfile` to add `appuser` and switch with `USER appuser` (chown `/opt/salesgenie`).
- Verified non-root execution: `docker compose run --rm --no-deps backend whoami` → `appuser`.
- Ran Trivy scan (`aquasec/trivy:latest image --severity HIGH,CRITICAL --ignore-unfixed infosis-backend:latest`), documenting upstream Debian package updates (`libzstd1`, `openssl`, `openssl-provider-legacy`).

### DEV-04: Ollama Fallback Production Documentation
- Documented `LLM_PROVIDER=ollama`, `LLM_API_URL`, `LLM_MODEL`, and Docker Compose sidecar setup for production fallback when cloud LLM keys are unavailable or rate-limited.

### DEV-05: GitHub Actions CI/CD
- Added `.github/workflows/ci.yml` with two jobs:
  1. `test`: Python 3.12 setup, dependency install, `pytest -q`.
  2. `docker-build-and-scan`: Docker image build + `aquasecurity/trivy-action@0.28.0` scan (`HIGH,CRITICAL`, `--ignore-unfixed`).

### DEV-06: Backup, Restore & Rollback Drills
- Ran live `pg_dump -U salesgenie -d salesgenie > backup_drill.sql` → verified `59,392` bytes.
- Ran Alembic rollback drill against live Postgres:
  - `alembic current` → `0008 (head)`
  - `alembic downgrade -1` → `0008 -> 0007`
  - `alembic upgrade head` → `0007 -> 0008`

### DEV-07: Deployment Guide & `.env.example`
- Updated `.env.example` to include `POSTGRES_PASSWORD` and `SALESGENIE_JWT_SECRET`.
- Created `docs/devops/DEV-07-deployment-guide.md` with prerequisites, quick-start commands, health verification, and backup instructions.
