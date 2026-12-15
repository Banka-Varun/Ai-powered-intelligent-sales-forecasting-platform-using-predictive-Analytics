# DEV-06: Backup, Restore & Rollback Drills

**Owner:** Jayant (Database / DevOps Engineer)  
**Branch:** `feature/devops-41-50`  
**Date:** 2026-12-15  

---

## 1. PostgreSQL Backup & Restore Drill
**Backup command:**
```powershell
docker compose exec -T postgres pg_dump -U salesgenie -d salesgenie > backup_drill.sql
```
- **Verified output:** `backup_drill.sql` generated (`59,392` bytes).

**Restore command:**
```powershell
Get-Content backup_drill.sql | docker compose exec -T postgres psql -U salesgenie -d salesgenie
```

---

## 2. Alembic Schema Rollback Drill
Executed against the live `backend` + `postgres` containers:
1. `docker compose exec -T backend alembic current` → `0008 (head)`
2. `docker compose exec -T backend alembic downgrade -1` → `Running downgrade 0008 -> 0007, Database-backed login rate limiting.`
3. `docker compose exec -T backend alembic upgrade head` → `Running upgrade 0007 -> 0008, Database-backed login rate limiting.`

Both schema downgrade and re-upgrade succeeded with zero errors.
