# Repo Gap Checklist

Legend:
- `[x]` sudah ada dan terverifikasi dari repo/test/docs saat ini.
- `[~]` sebagian sudah ada, tetapi masih butuh hardening atau validasi runtime nyata.
- `[ ]` belum selesai untuk production.

## Backend Foundation
- [x] FastAPI app dan router `/api/v1`
- [x] JWT login backend
- [x] RBAC dasar dan `user_sectors`
- [x] SQLAlchemy models, Alembic, seed
- [x] Baseline pytest, terakhir terdokumentasi `47 passed` di `/tmp/opencode/pbl-venv`
- [x] Production config guardrails menolak default production secrets, SQLite, env runtime kosong, ffmpeg hilang, model path/archive hilang, serta dependency `ultralytics`/`torch` hilang

## Detection Pipeline
- [x] Worker membaca kamera aktif dari DB
- [~] Worker membuka stream memakai ffmpeg, tetapi RTSP CCTV lapangan belum tervalidasi
- [~] Worker punya YOLO analyzer code path dan local model-load smoke berhasil, tetapi real CCTV/video class threshold belum tervalidasi
- [x] Worker memakai stabilizer anti-false-alarm per stream/event
- [x] Worker mengirim event terkonfirmasi saja
- [x] Snapshot bukti disimpan dengan latest snapshot dan timestamped retention per kamera
- [x] Production-like worker tidak memakai no-op fallback dan config fail-fast saat model/dependency tidak tersedia

## Stream Relay
- [~] Endpoint MJPEG mengembalikan stream dari in-memory frame store jika worker sudah publish frame
- [x] Browser tidak pernah menerima RTSP mentah dari camera API/relay flow
- [ ] Shared frame/storage design untuk API dan worker sebagai process/service terpisah
- [ ] Detection view dengan overlay/bounding box punya desain implementasi jelas
- [x] Relay mengembalikan 503 untuk stale frame berdasarkan `FRAME_STALE_SECONDS`

## MQTT / IoT Alarm
- [x] Topic convention sektor/device terdokumentasi dan tersimpan di DB
- [x] Alarm log queue/publish record ada
- [x] MQTT publisher dasar untuk alarm command ada
- [x] Heartbeat endpoint update `last_seen` dan status device ada
- [x] MQTT bridge consume heartbeat/status ESP32 ke DB/security log via `python -m app.mqtt_bridge`
- [x] Device offline timeout logic ada via manual sweep dan worker maintenance scheduler
- [~] Alarm test publish ke broker jika broker tersedia, tetapi real broker/ESP32/speaker belum tervalidasi
- [~] Alarm auto-off/state normalization ada di firmware timed alarm, tetapi field behavior belum tervalidasi
- [x] Firmware ESP32 MQTT alarm untuk PAM8403 via DAC/capacitor tersedia di `firmware/esp32-alarm-mqtt/`

## GOWA / WhatsApp Notifications
- [x] Caption builder ada
- [x] HTTP adapter dasar ada
- [x] Provider direction dipilih: GOWA/`go-whatsapp-web-multidevice`
- [x] Server GOWA berjalan di VPS ini, `/devices` dan status device actual terverifikasi authenticated/logged-in
- [x] Retry/error/backoff/dead-letter ada; idempotency header deterministic dikirim saat retry notification
- [x] Provider contract final tercatat dan diimplementasikan: Basic Auth/token, `X-Device-Id`, `/send/message`, `/send/image`, JID phone format
- [x] Media path dikirim sebagai multipart `/send/image`; delivery real text, image URL, dan valid JPEG multipart berhasil ke recipient test yang diberikan user
- [~] Dead-letter dan recipient check reconciliation ada; provider message polling atau webhook belum tervalidasi

## Frontend
- [x] App Router skeleton dan page map utama ada
- [x] Login real ke `/api/v1/auth/login`
- [x] Token/session handling via httpOnly cookie
- [x] Fetch API real untuk dashboard utama dan halaman inti
- [~] `frontend/src/lib/dashboard-data.ts` masih dipakai untuk navigasi/reference, bukan backend truth
- [~] Role gating nyata ada di API dan sebagian UI, perlu UAT production
- [~] Live stream page terhubung ke relay, tetapi frame real/stale behavior belum field-validated
- [~] Production loading/error/resilience UX strategy masih perlu polish/UAT lintas halaman

## Product Operations
- [x] Backend API user lifecycle: create/update/deactivate user
- [x] Backend API PIC sector assignment
- [x] Backend API violation follow-up/ack status update
- [x] Auditor tetap read-only untuk follow-up violation
- [x] Frontend UI untuk user lifecycle dan follow-up violation
- [~] UAT lengkap untuk user lifecycle dan follow-up violation

## Analytics
- [x] Endpoint summary dasar ada
- [~] Sumber data analytics memakai query operasional live, belum agregasi production
- [~] `analytics_daily` opsional belum dipakai aktif
- [~] Dashboard analytics tidak lagi full dummy, tetapi perlu validasi data production

## Security / Operational
- [x] Security log login success/failure ada
- [x] Browser tidak menerima RTSP URL mentah
- [x] Auth model worker/service account via `X-Worker-Key` ada untuk endpoint worker
- [x] Secret/runtime guardrails staging/production mencakup default secrets, DB, ffmpeg, YOLO deps/model, MQTT, GOWA, dan snapshot storage
- [x] Device auth failure flow real
- [x] Stream test failure flow memakai ffmpeg RTSP probe dan mengembalikan 503 saat gagal
- [x] API readiness endpoint mengecek database
- [x] Worker menulis health snapshot JSON setelah cycle
- [~] Dockerfiles/service manifest/CI dasar ada; compose config mencakup mqtt-bridge dan image lokal terverifikasi, tetapi broker/reverse proxy/provider checks dan image-build CI masih perlu finalisasi
- [~] Health/readiness dan `/metrics` dasar ada, tetapi logging/alerting production belum lengkap
- [~] Backup/restore/rollback runbook dan scripts ada; local restore drill berhasil, tetapi drill production/rollback belum tervalidasi

## Docs
- [x] `AGENTS.md` punya daftar blocker production aktif
- [x] `Data-Model.md` diselaraskan ke PostgreSQL baseline
- [x] `03-testing-uat.md` dipisah antara executable vs blocked
- [x] `04-deploy-rollback.md` dipisah antara current commands vs future production deploy
- [x] `08-production-execution-roadmap.md` menjadi checklist production aktif
