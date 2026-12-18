# DEV-03: Trivy Image Scan & Non-Root Container

**Owner:** Jayant (Database / DevOps Engineer)  
**Branch:** `feature/devops-41-50`  
**Date:** 2026-12-15  

---

## 1. Non-Root Container Hardening
Updated `Dockerfile` to create and switch to a non-root user (`appuser`):
```dockerfile
RUN useradd --create-home --shell /bin/bash appuser && chown -R appuser:appuser /opt/salesgenie
USER appuser
```
**Verification:**
```powershell
docker compose run --rm --no-deps backend whoami
# Output: appuser
```

---

## 2. Trivy Vulnerability Scan
**Command:**
```powershell
docker run --rm -v //var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest image --severity HIGH,CRITICAL --ignore-unfixed --format table infosis-backend:latest
```

**Summary of Findings:**
- Base image: `python:3.12-slim` (Debian 13 / trixie)
- Flagged OS packages with available upstream fixes:
  - `libzstd1` (`1.5.7+dfsg-1` → `1.5.7+dfsg-1+deb13u1`, `CVE-2026-124851`)
  - `openssl` & `openssl-provider-legacy` (`3.5.9-1~deb13u1` → `3.5.10-1~deb13u1`, `CVE-2026-107494`, `CVE-2026-124709`)
- **Recommendation:** Run `apt-get update && apt-get upgrade -y` in production `Dockerfile` builds or pin the latest `python:3.12-slim` digest.
