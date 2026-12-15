# DEV-07: SalesGenie AI Deployment Guide

**Owner:** Jayant (Database / DevOps Engineer)  
**Branch:** `feature/devops-41-50`  
**Date:** 2026-12-15  

---

## 1. Prerequisites
- Docker Engine & Docker Compose v2+
- Private `.env` file copied from `.env.example`

---

## 2. Quick Start (Docker Compose)
1. Copy `.env.example` to `.env` and set required secrets:
   - `POSTGRES_PASSWORD` (URL-safe password)
   - `SALESGENIE_JWT_SECRET` (32+ character random string)
2. Build and start all services:
   ```powershell
   docker compose up -d --build
   ```
3. Verify services:
   - Backend health: `http://127.0.0.1:8000/health`
   - Frontend UI: `http://127.0.0.1:8501`
4. Stop services:
   ```powershell
   docker compose down
   ```

---

## 3. Database Migrations & Backups
- Migrations run automatically on backend startup (`alembic upgrade head`).
- Manual backup: `docker compose exec -T postgres pg_dump -U salesgenie -d salesgenie > backup.sql`
