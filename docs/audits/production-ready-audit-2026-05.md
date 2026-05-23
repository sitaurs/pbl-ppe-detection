# Production Ready Audit

## Scope
- Audit target: backend, worker runtime, frontend, API surface, config, deploy surface, and operational readiness.
- Baseline assumption: prototype roadmap `Phase 0-7` is already executable as internal baseline.
- Goal: identify the exact blockers between current repo state and true production-ready deployment.

## Current Verdict
- Current status: `executable baseline with production-hardening started`, not `production ready`.
- Backend/API baseline is real and test-verified.
- Frontend baseline is connected to real backend APIs and build-verified.
- Secret/config hardening and YOLO analyzer integration have moved forward since the older audit.
- Production blocker is now the missing field/runtime validation and operating layer: real CCTV/frame threshold validation, RTSP device network, ESP32/MQTT validation, GOWA provider reconciliation, live observability/alerting, backup/rollback drills, and staging evidence.

## What Changed Since The Older Audit
- `backend/requirements.txt` now includes `ultralytics==8.3.186`.
- `backend/app/services/worker_runtime.py` now has `YOLORawAPDAnalyzer`, model archive materialization, label mapping, stabilizer wrapper, ffmpeg frame grabber, and worker runtime polling active cameras.
- Worker default is no longer a pure `NoopRawAPDAnalyzer`; dev/test uses YOLO behind a safe fallback, while production-like env uses YOLO directly without the no-op fallback.
- `frontend/src/app/login/actions.ts` sets auth cookie `secure` based on `NODE_ENV === "production"`.
- `.env.example` and frontend server fetch flow document/use `BACKEND_API_BASE_URL` as the primary server-side backend URL.
- Backend tests were last documented at `47 passed` in `/tmp/opencode/pbl-venv`.
- Local YOLO smoke in `/tmp/opencode/pbl-venv` loads `ultralytics`, `torch`, and `best.pt` with classes `{0: 'helmet', 1: 'vest'}`.
- `POST /api/v1/cameras/{camera_id}/test` now performs a real ffmpeg RTSP/frame probe and returns 503 on probe failure.
- Stale alarm-device detection now exists via manual endpoint and worker maintenance cycle.
- GOWA/WhatsApp notifications now have retry/backoff/dead-letter state and a manual retry endpoint.
- Admin user lifecycle API now supports create/update/deactivate and PIC sector assignment.
- Violation follow-up API now supports status updates with auditor read-only enforcement.
- API readiness endpoint checks database connectivity and worker writes a health snapshot file after every cycle.
- API exposes a basic Prometheus-style `/metrics` endpoint.
- GOWA recipient check reconciliation via `/user/check` now exists for notification admin operations, but provider message polling/webhook reconciliation is still pending.
- Worker now tracks frame publish time, returns stale-frame 503 through the MJPEG relay, writes per-camera failure counters in health JSON, rotates snapshots with retention, and handles SIGTERM/SIGINT stop requests.
- ESP32 MQTT alarm firmware now exists under `firmware/esp32-alarm-mqtt/` for DAC GPIO25 through capacitor coupling into PAM8403.
- MQTT heartbeat/status bridge now exists as `python -m app.mqtt_bridge` and updates DB/security logs from ESP32 heartbeat/status topics.
- Backup/restore scripts now exist under `scripts/`, local restore drill succeeded to a temporary database, and deploy support includes Mosquitto smoke plus auth/ACL examples under `deploy/`.
- Frontend now exposes user lifecycle and violation follow-up UI paths backed by the production APIs.
- Repo now has backend and frontend Dockerfiles, a production-like compose template, `.env.production.example`, an ops runbook, and GitHub Actions CI for backend tests plus frontend typecheck/build.

## Critical Blockers

### 1. Real YOLO field inference is not production-verified
- Files: `backend/app/services/worker_runtime.py`, `backend/requirements.txt`, root `best.pt.zip`.
- Code-level analyzer integration exists and local model-load smoke passes with `ultralytics=True`, `torch=True`, and class names `{0: 'helmet', 1: 'vest'}`.
- Production-like runtime no longer silently uses the no-op fallback when model/dependency is missing.
- Remaining gap: real CCTV/video frames still need class mapping, thresholds, lighting/angle, and false-positive validation.
- Impact: the core business function is not production-ready until field APD inference is validated, not just model-load smoke.

### 2. No real device/runtime end-to-end validation yet
- RTSP CCTV path and MQTT broker -> ESP32 speaker are not validated as one real integrated flow. GOWA text/media delivery has been validated against a user-provided test recipient, but provider reconciliation is still pending.
- Existing automated coverage proves internal logic, not physical/runtime correctness.
- Impact: production rollout would still be guesswork at the camera/device/provider boundary.

### 3. Production guardrails still need full environment proof
- `backend/app/core/config.py` rejects several unsafe staging/production defaults, which is good.
- It now also checks required model/archive, `ultralytics`/`torch`, broker/provider URLs, storage paths, ffmpeg availability, SQLite usage, and demo bootstrap lockout.
- Remaining production proof: validate these checks in the actual service manager/container/VPS environment and add explicit health reporting for DB/broker/provider reachability.
- Impact: a misconfigured production env is much harder to start silently, but service-level health and field verification are still required.

## High-Priority Blockers

### 4. Real RTSP network/device validation is still pending
- File: `backend/app/api/cameras.py`
- `POST /api/v1/cameras/{camera_id}/test` now uses ffmpeg to probe RTSP/frame capture and returns 503 on failure.
- Remaining gap: validate against the real CCTV, real credentials, production VLAN/network, and expected stream profile.
- Impact: onboarding logic is now real, but field evidence is still required.

### 5. Stale device and MQTT status handling exist, but physical proof is still pending
- Files: `backend/app/api/alarm_devices.py`, `backend/app/services/maintenance.py`, `backend/app/services/worker_runtime.py`, `backend/app/services/alarm_bridge.py`.
- `POST /api/v1/alarm-devices/sweep-stale` still exists for manual/admin action.
- Worker maintenance cycle now runs stale sweep automatically based on `MAINTENANCE_SWEEP_INTERVAL_SECONDS`.
- MQTT bridge subscribes heartbeat/status topics and updates device status/last_seen/security logs.
- Remaining gap: validate bridge behavior with the real ESP32 and broker under field network conditions.

### 6. GOWA / WhatsApp delivery lifecycle is partially production-hardened
- File: `backend/app/services/notifications.py`
- Provider direction is GOWA/`go-whatsapp-web-multidevice`, and root `document_text.txt` documents WhatsApp Gateway API at project-report level.
- GOWA server is running on this VPS and authenticated device/status endpoints were validated locally; the actual device is logged in.
- Current send path records attempt count, last/next attempt timestamps, last error, provider message id, retry/backoff, and dead-letter status.
- Worker maintenance processes due retry notifications, admin can manually retry a notification, and retries include deterministic idempotency headers.
- Adapter contract now matches deployed GOWA: Basic Auth or bearer token, `X-Device-Id`, `/send/message` JSON, `/send/image` multipart, and WhatsApp JID phone normalization.
- Real delivery evidence now exists for text, image URL, and valid JPEG multipart send to the user-provided test recipient through the VPS GOWA service.
- Remaining gap: provider polling/webhook reconciliation and field delivery evidence from the actual violation flow.
- Impact: transient provider failures are now observable/retryable and the VPS service contract is implemented, but final production assurance still needs provider reconciliation and staging E2E evidence.

### 7. Production packaging/CI surface is started, but not field-proven
- Files: `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.production.example.yml`, `.github/workflows/ci.yml`.
- Backend API and worker can share the backend image; worker command is `python -m app.worker`.
- Frontend production build/runtime image exists.
- Compose template includes DB, API, worker, MQTT bridge, MQTT broker, frontend, volumes, env file, and basic healthchecks.
- Remaining gap: final broker/reverse proxy/TLS/provider checks, image-build CI, migration smoke, and a real staging deployment drill.
- Impact: deploy surface is no longer blank, but it still needs environment proof before production.

## Medium-Priority Blockers

### 8. Observability is not production-grade
- API liveness/readiness exists, `/metrics` exposes basic Prometheus-style gauges, and worker writes a health snapshot file.
- No structured tracing/latency/error counters.
- `docs/todos/09-ops-runbook.md` defines minimum alert targets, but live alert routing is not configured.
- Current security logs are useful but not equivalent to production observability.

### 9. Worker runtime needs operational hardening
- File: `backend/app/services/worker_runtime.py`
- Infinite polling loop still uses fixed sleep and needs real-device reconnect/backoff tuning.
- Worker handles SIGTERM/SIGINT stop requests and writes a stopped health snapshot.
- Worker writes a basic health snapshot after each cycle with camera failure counters.
- Snapshots are stored on local disk with latest snapshot plus timestamped per-camera retention.
- MJPEG relay uses in-memory frame store; separate API/worker processes will not share frames without additional storage/broker/shared runtime design.

### 10. Database/runtime tuning is still minimal
- File: `backend/app/db/session.py`
- Only `pool_pre_ping=True` is configured.
- No production pool sizing, recycle, timeout, or connection policy tuning is present.
- Backup/restore/rollback are documented in the ops runbook, and a local restore drill has succeeded; no scheduled backup job or production rollback drill exists yet.

### 11. User/admin operations need UAT evidence
- File: `backend/app/api/users.py`
- Backend API and frontend UI support list/create/update/deactivate and PIC sector assignment.
- Remaining gap: UAT evidence for the full operator workflow.

### 12. Violation follow-up workflow still needs UAT completion
- Backend API and frontend UI support follow-up status updates and keep auditor read-only.
- Remaining gap: field SOP and UAT evidence.

## Low-Priority / Structural Gaps

### 13. Frontend production polish and resilience are still thin
- Pages are API-backed, but still use simple fallback patterns via `apiFetchSafe(...)`.
- No explicit production loading/error UX strategy.
- No frontend lint/test pipeline exists.

### 14. Some historical docs remain baseline/prototype-oriented
- `docs/plans/PBL-Prototype.md`, `docs/todos/00-ringkasan.md`, and `docs/todos/01-strategy-roadmap.md` remain useful as completed baseline history.
- Active production tracking is now `docs/plans/PBL-ProdReady.md` and `docs/todos/08-production-execution-roadmap.md`.

## What Is Already Strong Enough To Reuse
- FastAPI auth/RBAC baseline is real and tested.
- Sector/camera/alarm DB-backed config flow exists.
- MJPEG relay hides RTSP credentials from browser.
- Worker-confirmed detection persistence path is test-covered.
- YOLO analyzer code path exists, is mocked/testable, and local model-load smoke passes.
- MQTT publish path exists.
- Heartbeat ingest + manual/worker-maintenance stale sweep exists.
- Frontend API cutover is largely complete.
- Backend verification baseline is solid: `47 passed`.

## Production Readiness Decision
- Ready for internal dev/test baseline: yes.
- Ready for staging after focused hardening: not yet.
- Ready for production: no.

## Minimum Production Gate
- The repo should not be called production-ready until all of the following are true:
- Real `best.pt` inference is active in worker runtime with field CCTV/video class mapping and thresholds validated.
- Production startup fails fast or marks unhealthy when critical model, broker, provider, DB, ffmpeg, or storage dependencies are missing; service health proves those checks in production runtime.
- Camera connectivity test performs real RTSP validation and frame capture against the production CCTV network.
- Stale device handling runs automatically in background and worker health is observable.
- WhatsApp delivery has retry/backoff/dead-letter, idempotency headers, and successful text/media send against GOWA; provider reconciliation policy still needs validation.
- Deploy surface exists for backend, worker, frontend, and database template, plus final broker/reverse proxy/provider wiring is validated.
- Observability covers worker, relay, MQTT, heartbeat lifecycle, and notification delivery.
- Backup/restore and rollback are documented and tested.
- Real RTSP -> YOLO -> violation -> snapshot -> MQTT alarm -> ESP32 speaker -> WhatsApp flow is validated in staging-like environment with evidence.

## Active Execution Artifact
- Use `docs/todos/08-production-execution-roadmap.md` as the production execution checklist derived from this audit and `docs/plans/PBL-ProdReady.md`.
