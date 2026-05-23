# AGENTS.md

## Read First
- Start with `README.md` for current status and commands, then `TODOS.md` for the active roadmap index.
- For production work, read `docs/plans/PBL-ProdReady.md` and `docs/todos/08-production-execution-roadmap.md` before editing implementation.
- For architecture/background, read `docs/plans/PBL-Prototype.md` only as completed baseline history, then use the relevant repo specs in `docs/specs/`.
- Treat root ZIPs and legacy scripts as references only. `ServiceAPDBackend.py` is empty; older YOLO script variants are not the final architecture.

## Commands
- Backend uses pip requirements in `backend/requirements.txt`; run backend commands from `backend/` so `.env` loading and relative model paths match `app.core.config`.
- Frontend uses npm with `frontend/package-lock.json`; run frontend commands from `frontend/`.
- Local Postgres only: `docker compose up -d db` from repo root. Compose does not run backend/frontend/worker.
- Backend setup: `python -m pip install -r requirements.txt`, then `alembic upgrade head`, then `python -m app.db.seed`.
- Backend dev/API: `uvicorn app.main:app --reload`; worker: `python -m app.worker`.
- Backend verification: `python -m pytest`; focused tests work, for example `python -m pytest tests/test_worker_runtime.py`.
- Frontend dev: `npm run dev`; verification: `npm run typecheck` then `npm run build`.

## Runtime Facts
- Default database URL is `postgresql+psycopg://pbl:pbl@localhost:5432/pbl_apd`; tests override this to in-memory SQLite in `backend/tests/conftest.py`.
- `alembic/env.py` reads `DATABASE_URL` through `app.core.config`, so shell env or `backend/.env` overrides `alembic.ini`.
- API routers mount under `/api/v1`; liveness is `GET /health`, readiness is `GET /health/ready`.
- Frontend server API base is `BACKEND_API_BASE_URL`, falling back to `NEXT_PUBLIC_API_BASE_URL`, then `http://localhost:8000`.
- Frontend source is `frontend/src`; `@/*` maps to `frontend/src/*`.
- `frontend/src/lib/dashboard-data.ts` is dummy/navigation reference data, not backend truth.

## Architecture
- Current stack: FastAPI, SQLAlchemy/Alembic, PostgreSQL, Next.js 15/React 19 dashboard, MQTT alarm path, GOWA/go-whatsapp REST adapter, and separate detection worker.
- Current repo is an executable baseline with production-hardening started, not a production-ready system yet. Do not mark production complete without evidence from real runtime dependencies and devices.
- One node means one monitoring sector. A sector owns CCTV IP Camera config, ESP32 alarm device, PIC/contact metadata, and operational status.
- Camera source must be CCTV IP Camera over RTSP. Do not substitute ESP32-CAM, phone camera, or generic webcam.
- ESP32 Dev is only the alarm controller driving PAM 5V amplifier/speaker; it is not a camera node.
- Add sectors, cameras, alarm devices, users, and mappings through database/API flows. Do not hardcode `camera_1`, `sector_1`, IPs, RTSP URLs, MQTT topics, credentials, or WhatsApp numbers.
- Keep RTSP credentials backend-side. Browser/dashboard should receive authorized stream relay endpoints, not raw RTSP URLs.

## Worker And Streams
- `backend/app/worker.py` runs the polling detection runtime separately from API requests; it reads active cameras from the database.
- Worker frame capture uses ffmpeg (`WORKER_FFMPEG_PATH`, default `ffmpeg`) and writes latest snapshots under `backend/snapshots/` by default.
- MJPEG relay is minimum working: `backend/app/api/streams.py` serves frames from the in-memory `frame_store`, so it returns 503 until the worker has published a frame in the same runtime process.
- Frame store tracks publish time; MJPEG relay returns 503 for stale frames based on `FRAME_STALE_SECONDS`.
- YOLO analyzer copies `PPE_MODEL_ARCHIVE_PATH` to `PPE_MODEL_PATH` if needed, but currently has a safe fallback when model/dependencies fail. That fallback is acceptable for dev/test only; production must fail fast or report unhealthy instead of silently running no-op detection.
- Latest local smoke in `/tmp/opencode/pbl-venv` loads `ultralytics`, `torch`, and `best.pt`; do not claim production inference until class mapping/thresholds are validated against real CCTV/video frames.
- Worker writes a JSON health snapshot to `WORKER_HEALTH_PATH` after each cycle and tracks per-camera failure counters; `GET /metrics` exposes basic API/ops gauges but is not a full observability stack.
- Confirmed violations require the stabilizer path: consecutive violation frames, safe-frame hysteresis, and cooldown. Do not trigger alarm/WhatsApp from a single raw frame.

## Security And Access
- Staging/production must override default `SECRET_KEY`, `WORKER_API_KEY`, `DATABASE_URL`, `CORS_ORIGINS`, bootstrap passwords, device credential, and set `SEED_DEMO_ASSETS=false`.
- Never commit Neon/Postgres URLs, RTSP credentials, MQTT credentials, WhatsApp tokens, or bootstrap secrets.
- Roles are `superuser`, `admin/developer`, `pic`, and `auditor`; PIC access is limited by `user_sectors`, auditor is read-only.
- MQTT alarm topics follow `pbl/sectors/{sector_id}/alarm/cmd`, `pbl/sectors/{sector_id}/alarm/status`, and `pbl/devices/{device_uid}/heartbeat`.
- MQTT heartbeat/status bridge runs with `python -m app.mqtt_bridge`; keep it as a separate process/container from API and detection worker.
- ESP32 alarm firmware lives in `firmware/esp32-alarm-mqtt/`; hardware target is DAC GPIO25 through a series capacitor into PAM8403 input.
- Prefer MQTT over TLS when feasible; do not add custom payload encryption unless explicitly required.
- Security logs should cover device auth failures, unknown devices, login failures, stream test failures, and camera/alarm config changes.

## Production Blockers
- Follow `docs/todos/08-production-execution-roadmap.md` for the active Phase 0-9 production plan.
- Real `ultralytics`/`torch`/`best.pt` model-load smoke passes in the temporary venv, but real CCTV/frame class validation is still required.
- `POST /api/v1/cameras/{id}/test` now performs a real ffmpeg RTSP/frame probe and returns 503 on probe failure.
- Stale alarm-device sweeping exists as `POST /api/v1/alarm-devices/sweep-stale` and also runs from the worker maintenance cycle.
- GOWA/go-whatsapp is the selected WhatsApp gateway direction; the deployed VPS service contract is implemented and text/media send has succeeded to a user-provided test recipient.
- WhatsApp sending is queued when `GO_WHATSAPP_BASE_URL` is unset; retry/backoff/dead-letter, idempotency headers, and recipient check reconciliation exist, but provider message polling/webhook reconciliation still needs validation.
- Backend/frontend Dockerfiles, production compose template with MQTT service and `mqtt-bridge`, CI, API readiness, `/metrics`, worker health file, `.env.production.example`, backup/restore scripts, local restore drill, and an ops runbook now exist. Real CCTV, ESP32 speaker, live alerting, production rollback drill, and staging evidence must still be validated before production-ready can be claimed.

## Commits
- If asked to commit, include `Co-Authored-By: OpenCode gpt-5.5 <noreply@opencode.ai>` in AI-authored commit messages.
