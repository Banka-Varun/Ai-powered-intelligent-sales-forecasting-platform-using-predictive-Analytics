# DEV-02: Staging Latency Benchmark

**Owner:** Jayant (Database / DevOps Engineer)  
**Branch:** `feature/devops-41-50`  
**Date:** 2026-12-15  

---

## 1. Environment
- **Stack:** `docker compose up -d --build` (`postgres:16-alpine`, `infosis-backend`, `infosis-frontend`)
- **Migrations:** `alembic upgrade head` executed on container startup
- **Sample Size:** 30 sequential HTTP GET requests per endpoint

---

## 2. Benchmark Results

| Service | Endpoint | HTTP Status | Min | Avg | p50 | p95 | Max |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Backend (FastAPI)** | `http://127.0.0.1:8000/health` | `200` | 3.08 ms | 13.80 ms | 6.48 ms | 27.49 ms | 127.24 ms |
| **Frontend (Streamlit)** | `http://127.0.0.1:8501/_stcore/health` | `200` | 2.37 ms | 6.69 ms | 3.60 ms | 18.27 ms | 26.54 ms |

---

## 3. Conclusion
- Both services are healthy and responsive under local Docker staging.
- Backend p95 is **27.49 ms** and Frontend p95 is **18.27 ms**, well within acceptable staging thresholds.
