# Production Execution Roadmap

## Objective
- Execute `docs/plans/PBL-ProdReady.md` until the system is production-ready in the real sense: all main logic works against real runtime dependencies, not only mocked tests or prototype placeholders.
- Current codebase is an executable baseline with production-hardening started. It is not production-ready yet.

## Status Legend
- `[x]` verified in current code/docs.
- `[~]` partially done; code exists but needs runtime validation or production hardening.
- `[ ]` not done.

## Phase 0 - Baseline Reconciliation
- [x] Update `AGENTS.md` to reflect current code-level state and remaining production blockers.
- [x] Mark stale docs/audits that previously said YOLO wiring/deps did not exist.
- [x] Align README/TODOS/testing/deploy docs around one current status: executable baseline, not production.
- [x] Keep this roadmap updated whenever implementation changes.
- Exit gate: no doc should imply production-ready before real validation evidence exists.

## Phase 1 - Production Guardrails
- [x] Production-like env detection exists via `APP_ENV` in `backend/app/core/config.py`.
- [x] Staging/production rejects default `SECRET_KEY`, `WORKER_API_KEY`, `DATABASE_URL`, `CORS_ORIGINS`, and `SEED_DEMO_ASSETS=true`.
- [x] Frontend auth cookie uses secure cookies when `NODE_ENV=production`.
- [x] Frontend/backend env contract uses `BACKEND_API_BASE_URL` with public fallback only for dev compatibility.
- [~] Bootstrap credentials are env-driven and production now rejects default bootstrap secrets, but production still needs an explicit one-time admin/bootstrap procedure and demo account lockout.
- [x] Add fail-fast production checks for YOLO model/dependencies, MQTT broker config, WhatsApp config, snapshot storage, ffmpeg, and required runtime paths.
- Exit gate: production service cannot start using demo config or critical no-op fallback.

## Phase 2 - Real YOLO And Vision Runtime
- [x] `backend/requirements.txt` includes `ultralytics==8.3.186`.
- [x] `YOLORawAPDAnalyzer` exists and is wired as default primary analyzer behind `FallbackRawAPDAnalyzer`.
- [x] `PPE_MODEL_ARCHIVE_PATH` can materialize `best.pt.zip` into `PPE_MODEL_PATH`.
- [x] Label mapping is env-configurable for person/helmet/vest/no_helmet/no_vest.
- [x] Analyzer integration and fallback behavior have mocked tests in `backend/tests/test_worker_runtime.py`.
- [x] Install/runtime smoke with real `ultralytics`, `torch`, and actual `best.pt.zip` model load in `/tmp/opencode/pbl-venv`.
- [ ] Validate model class names and thresholds against real CCTV/video frames.
- [x] Make production mode fail fast instead of silently using no-op detection; worker default no-op fallback is dev/test only.
- Exit gate: worker emits real detections/violations from the production model and real frames.

## Phase 3 - Real RTSP, Stream, And Worker Hardening
- [x] Worker reads active cameras from DB and captures frames with ffmpeg.
- [x] MJPEG endpoint is role-aware and hides raw RTSP credentials.
- [x] Worker updates camera online/offline and logs stream success/failure.
- [x] Replace `POST /api/v1/cameras/{id}/test` config-only behavior with real RTSP probe/frame capture.
- [~] Add reconnect/backoff/failure counters/graceful shutdown/worker health state; worker health snapshot, graceful shutdown signal handling, and per-camera failure counters exist, but reconnect/backoff policy still needs real-device tuning.
- [x] Add stale-frame handling for MJPEG relay; relay returns 503 when latest frame exceeds `FRAME_STALE_SECONDS`.
- [x] Add snapshot retention/storage policy; worker writes timestamped snapshots, keeps latest snapshot, and prunes per-camera history by `SNAPSHOT_RETENTION_COUNT`.
- [ ] Validate with real CCTV RTSP stream on target network.
- Exit gate: dashboard live view and worker remain reliable with real CCTV failures and recovery.

## Phase 4 - Device, Alarm, And Maintenance Automation
- [x] MQTT publish function exists and alarm test can publish when broker is reachable.
- [x] Device heartbeat endpoint validates credential and updates status/last_seen.
- [x] Manual stale sweep endpoint exists: `POST /api/v1/alarm-devices/sweep-stale`.
- [x] Add automatic stale-device scheduler or maintenance process in the worker maintenance cycle.
- [x] Add MQTT heartbeat/status bridge; `python -m app.mqtt_bridge` subscribes to ESP32 heartbeat and alarm status topics and updates DB/security logs.
- [ ] Validate MQTT broker + ESP32 subscriber + PAM speaker end-to-end.
- [~] Add alarm auto-off/state normalization if required by field behavior; ESP32 firmware supports timed auto-off, but physical field behavior is not validated.
- [~] Add broker lifecycle, publish failure, reconnect, and scheduler logs; bridge processes status/heartbeat and example ACLs exist, but real broker/device reconnect logging still needs field validation.
- Exit gate: ESP32 alarm lifecycle works physically and automatically.

## Phase 5 - GOWA / WhatsApp Delivery Production Flow
- [x] Basic caption builder and HTTP adapter exist.
- [x] Delivery statuses currently include `skipped`, `queued`, `failed`, and `sent`.
- [x] Provider direction selected: GOWA/`go-whatsapp-web-multidevice`.
- [x] Root `document_text.txt` documents WhatsApp Gateway API as a project requirement.
- [x] GOWA server is reachable on this VPS at local port `3000`; `/devices` returns success and the active device is logged in.
- [x] Finalize production GOWA endpoint/token/payload/media contract in repo docs/config: Basic Auth or bearer token, `X-Device-Id`, `/send/message` JSON, `/send/image` multipart, and WhatsApp JID phone format.
- [x] Add retry/backoff/idempotency/dead-letter workflow; retry/backoff/dead-letter exists and retry sends deterministic notification idempotency headers.
- [~] Add delivery reconciliation/status update path; manual retry endpoint, recipient check reconciliation via GOWA `/user/check`, and provider id/status storage exist, provider message polling/webhook reconciliation still pending.
- [x] Validate real message delivery with text and media in provider environment; text, image URL, and valid JPEG multipart delivery succeeded to the user-provided test recipient through the VPS GOWA service.
- Exit gate: confirmed violations produce reliable WhatsApp delivery or actionable retry/dead-letter state.

## Phase 6 - Product Operations Completeness
- [x] Admin can list users; frontend users page is API-backed.
- [x] Core dashboard pages are backend API-backed.
- [~] `frontend/src/lib/dashboard-data.ts` remains for navigation/reference and must not be runtime truth.
- [x] Add user create/update/deactivate and sector assignment management in backend API.
- [x] Add violation follow-up/ack workflow in backend API with auditor read-only enforcement.
- [x] Add frontend UI for user create/update/deactivate, PIC sector assignment, and violation follow-up.
- [~] Add frontend production error/loading/empty states for API and stream failures; empty states and operational actions exist, but broader UX polish/UAT still remains.
- [x] Ensure analytics are fully operational-data based and documented at dashboard level; summary uses backend operational tables and labels the metric definitions.
- Exit gate: daily operation can be done from UI/API without manual DB/source edits.

## Phase 7 - Deploy Surface, CI, And Observability
- [x] Add production Dockerfile/container packaging for backend API.
- [x] Add production Dockerfile/container packaging for worker via backend image and `python -m app.worker` command.
- [x] Add production frontend build/runtime definition.
- [~] Add production-like compose/service manifest with healthchecks, env, volumes, DB, API, worker, MQTT bridge, MQTT broker, and frontend; reverse proxy/TLS/provider checks still need final production wiring.
- [x] Add repo CI for backend tests and frontend typecheck/build.
- [x] Add API readiness check for database and worker health file written after each worker cycle.
- [~] Add metrics strategy beyond basic health/readiness signals; `/metrics` exposes basic Prometheus-style API/DB, violation, notification, dead-letter, alarm-device, and camera-offline gauges.
- [~] Add monitoring/alerting/runbook for stream, worker, MQTT, heartbeat, WhatsApp, DB, and storage failures; `docs/todos/09-ops-runbook.md` exists, but live alert routing is not configured.
- [~] Add backup/restore and rollback docs matching the production artifact; runbook and scripts exist, local backup/restore drill succeeded, but production rollback drill is not yet validated.
- Exit gate: deployment is reproducible and observable.

## Phase 8 - Staging Validation Gate
- [ ] Run backend automated tests in clean environment.
- [ ] Run frontend typecheck/build in clean environment.
- [ ] Run migration/seed with production-like env and no demo seed.
- [ ] Validate RBAC and PIC sector isolation.
- [ ] Validate browser never receives RTSP credentials.
- [ ] Validate real RTSP -> YOLO -> violation -> snapshot -> alarm -> WhatsApp flow.
- [ ] Validate scheduler stale sweep and heartbeat recovery.
- [ ] Validate rollback drill from packaged deployment.
- Exit gate: system can be called `staging-ready` only with recorded evidence.

## Phase 9 - Production Release Gate
- [ ] Freeze env contract and deployment procedure.
- [ ] Rotate all secrets and remove/lock demo bootstrap accounts.
- [ ] Confirm backup/recovery works.
- [ ] Confirm observability and alert routing are active.
- [ ] Complete final go/no-go with residual-risk list.
- Exit gate: system can be called `production-ready` only after this gate passes.

## Current Known External Dependencies
- Real `best.pt.zip` model-load smoke now passes in `/tmp/opencode/pbl-venv`; field inference validation still needs real CCTV/video frames and production thresholds.
- Production GOWA/go-whatsapp API server is running on this VPS. Text, image URL, and valid JPEG multipart send succeeded to the user-provided test recipient; provider polling/webhook reconciliation is still pending.
- Real RTSP CCTV, physical ESP32 alarm, PAM speaker, and target network are required for production validation; MQTT bridge code/config exists but physical device validation remains.
- ESP32 MQTT alarm firmware now exists under `firmware/esp32-alarm-mqtt/`; physical validation with DAC GPIO25 -> capacitor -> PAM8403 is still required.

## Last Documented Verification
- Backend: `/tmp/opencode/pbl-venv/bin/python -m pytest` from `backend/` passed with `47 passed`.
- GOWA: local VPS service on port `3000` responded to authenticated `/devices`; actual device status endpoint returned logged-in/connected, and text plus media delivery succeeded to the user-provided test recipient.
- Frontend: `npm run typecheck` and `npm run build` from `frontend/` passed with Next.js `15.5.18`.
- Deploy surface: `docker compose --env-file .env.production.example -f docker-compose.production.example.yml config` passed with DB/API/worker/mqtt-bridge/frontend/MQTT services; frontend verify image build completed; backend verify image exists locally, although the build command timed out during final large-image unpack.
- Database: `/tmp/opencode/pbl-venv/bin/python -m alembic upgrade head` succeeded against local Docker Compose PostgreSQL through revision `0002_notification_retry_state`; `/tmp/opencode/pbl-venv/bin/python -m app.db.seed` also succeeded; local backup/restore drill to `pbl_apd_restore_drill` succeeded using `POSTGRES_CONTAINER=pbl_apd_postgres` fallback.
- YOLO runtime smoke in `/tmp/opencode/pbl-venv` reported `ultralytics=True`, `torch=True version=2.12.0+cu130`, `model_loaded=True`, and model class names `{0: 'helmet', 1: 'vest'}` from `best.pt`.
