# PBL Monitoring APD

Sistem monitoring kepatuhan APD per sektor dengan CCTV IP Camera RTSP, YOLOv8, FastAPI, PostgreSQL, Next.js dashboard, MQTT alarm ESP32, dan integrasi WhatsApp melalui GOWA/`go-whatsapp-web-multidevice`.

Repo ini sedang diarahkan menjadi production-ready. Status saat ini adalah executable baseline dengan sebagian production-hardening sudah masuk, tetapi belum boleh diklaim production-ready sampai validasi runtime nyata selesai.

## Status
- Backend baseline: FastAPI, SQLAlchemy, PostgreSQL config, Alembic migration, seed, RBAC, security logs, MQTT publish path, heartbeat ingest, stale sweep endpoint, worker runtime, YOLO analyzer integration with safe fallback, and pytest coverage.
- Frontend baseline: Next.js dashboard sudah terkoneksi ke backend untuk login, dashboard utama, sectors, cameras, alarms, violations, analytics, notifications, logs/security, settings, dan users.
- Production-hardening yang sudah mulai ada: validasi config untuk staging/production, cookie secure mengikuti `NODE_ENV=production`, `BACKEND_API_BASE_URL` untuk server-side frontend, dependency `ultralytics`, dan worker YOLO analyzer code path.
- Production blocker utama yang masih tersisa: validasi class/threshold YOLO dengan frame CCTV nyata, real RTSP CCTV di jaringan target, real MQTT/ESP32 validation, provider reconciliation GOWA, observability/alerting lebih lengkap, backup/rollback drill, dan staging gate end-to-end.
- Roadmap production aktif: `docs/plans/PBL-ProdReady.md` dan `docs/todos/08-production-execution-roadmap.md`.

## Prasyarat
- Python 3.13+
- Node.js 22+
- npm 10+
- PostgreSQL 16 atau Docker Compose untuk menjalankan service `db`
- `ffmpeg` untuk worker frame capture
- Untuk production vision runtime: `ultralytics`, `torch`, dan model APD nyata dari `best.pt.zip`/`best.pt`

Database runtime bisa memakai Neon PostgreSQL. Simpan connection string di `.env` sebagai `DATABASE_URL`; jangan commit credential database ke repo.

Production/staging runtime wajib mengganti nilai placeholder untuk `SECRET_KEY`, `WORKER_API_KEY`, `DATABASE_URL`, `CORS_ORIGINS`, `BOOTSTRAP_*`, dan `BOOTSTRAP_DEVICE_CREDENTIAL`. Set `SEED_DEMO_ASSETS=false` untuk staging/production.

## Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item -Path "..\.env.example" -Destination ".env" -Force
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

Backend API berjalan di `http://localhost:8000`. OpenAPI docs ada di `http://localhost:8000/docs`.

## Worker
```powershell
cd backend
python -m app.worker
```

Worker membaca kamera aktif dari database, mengambil frame dengan ffmpeg, menjalankan analyzer APD, mengirim frame ke relay in-memory, dan menyimpan detection/violation hanya melalui stabilizer confirmed flow.

Untuk production, safe fallback/no-op detection tidak boleh berjalan diam-diam. Runtime production harus fail fast atau marked unhealthy jika model/dependency tidak tersedia.

## Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

Frontend berjalan di `http://localhost:3000`.

Set backend URL untuk server-side frontend dengan `BACKEND_API_BASE_URL`. `NEXT_PUBLIC_API_BASE_URL` masih didukung sebagai fallback publik/dev, tetapi kontrak utama runtime server adalah `BACKEND_API_BASE_URL`.

## Database Lokal Dengan Docker
```powershell
docker compose up -d db
```

Jika Docker tidak tersedia, jalankan PostgreSQL lokal dan samakan `DATABASE_URL` di `.env`.

## Verification Commands
```powershell
cd backend
.\.venv\Scripts\python -m pytest
```

```powershell
cd frontend
npm run typecheck
npm run build
```

Hasil verifikasi terakhir di environment ini:
- `/tmp/opencode/pbl-venv/bin/python -m pytest` dari `backend/`: 47 passed.
- `/tmp/opencode/pbl-venv/bin/python -m alembic upgrade head` berhasil di Postgres lokal Docker Compose sampai revision `0002_notification_retry_state`.
- `/tmp/opencode/pbl-venv/bin/python -m app.db.seed` berhasil di Postgres lokal Docker Compose.
- `npm install` dari `frontend/`: berhasil; npm melaporkan 2 moderate vulnerabilities.
- `npm run typecheck` dari `frontend/`: berhasil.
- `npm run build` dari `frontend/`: berhasil dengan Next.js `15.5.18`.
- YOLO smoke terbaru di venv sementara `/tmp/opencode/pbl-venv`: `ultralytics=True`, `torch=True version=2.12.0+cu130`, `model_loaded=True`, class model `{0: 'helmet', 1: 'vest'}`. Real CCTV/frame validation masih belum diklaim.

## WhatsApp / GOWA
- Provider WhatsApp yang dipakai adalah GOWA/`go-whatsapp-web-multidevice`.
- `.env.example` sudah menyediakan `GO_WHATSAPP_BASE_URL`, `GO_WHATSAPP_SEND_PATH`, `GO_WHATSAPP_IMAGE_PATH`, `GO_WHATSAPP_TOKEN`, `GO_WHATSAPP_USERNAME`, `GO_WHATSAPP_PASSWORD`, dan `GO_WHATSAPP_DEVICE_ID`.
- `document_text.txt` di root menjelaskan kebutuhan WhatsApp Gateway API pada level laporan proyek.
- Dokumentasi GOWA server di root workspace (`dokumentasi gowa server.md`) menyatakan kontrak production: Basic Auth, `X-Device-Id`, JSON `{"phone", "message"}` ke `/send/message`, multipart `phone/caption/image` ke `/send/image`, dan nomor tujuan format JID `628xxx@s.whatsapp.net` atau group `...@g.us`.
- Code saat ini mengikuti kontrak itu: normalize nomor ke JID, mendukung Basic Auth atau bearer token, mengirim `X-Device-Id`, memakai multipart untuk snapshot, dan menambahkan idempotency header berbasis notification id saat retry.
- Service GOWA di VPS ini reachable pada port `3000`; `/devices` dan status device actual terverifikasi logged-in. Pengiriman teks, image URL, dan valid JPEG multipart berhasil ke recipient test yang diberikan user. Provider polling/webhook reconciliation masih belum ada.

## Health / Readiness
- `GET /health` adalah liveness ringan.
- `GET /health/ready` mengecek koneksi database dan mengembalikan 503 jika database tidak siap.
- `GET /metrics` mengeluarkan metrics Prometheus-style dasar untuk readiness API, total violation, total notification, dead-letter notification, alarm device offline, dan camera offline.
- Worker menulis health snapshot JSON ke `WORKER_HEALTH_PATH` setelah tiap cycle untuk sinyal monitoring dasar.

## Production Deploy Surface
- `backend/Dockerfile` membangun image backend API; worker memakai image yang sama dengan command `python -m app.worker`.
- `frontend/Dockerfile` membangun Next.js production runtime.
- `docker-compose.production.example.yml` adalah template production-like untuk DB, API, worker, frontend, volumes, env file, dan healthcheck dasar.
- Template compose juga menyertakan Mosquitto MQTT untuk smoke deployment; produksi wajib mengaktifkan auth sesuai `deploy/README.md`.
- `mqtt-bridge` di compose menjalankan `python -m app.mqtt_bridge` untuk consume heartbeat/status MQTT dari ESP32 ke DB.
- `.env.production.example` menyediakan placeholder env production tanpa secret nyata.
- `.github/workflows/ci.yml` menjalankan backend tests serta frontend typecheck/build.
- `docs/todos/09-ops-runbook.md` mendokumentasikan health/metrics, alert minimum, backup, restore, dan rollback.
- Template ini belum menggantikan staging validation: broker MQTT, reverse proxy/TLS, provider reconciliation, backup/rollback drill, dan monitoring final masih harus dibuktikan.

## ESP32 Alarm Firmware
- Firmware MQTT untuk ESP32 tersedia di `firmware/esp32-alarm-mqtt/esp32-alarm-mqtt.ino`.
- Wiring target: ESP32 DAC GPIO25 -> kapasitor seri 1uF-10uF -> input PAM8403, GND common, PAM8403 diberi supply 5V stabil, speaker ke output PAM8403.
- Firmware menerima command MQTT `pbl/sectors/{sector_id}/alarm/cmd` dan publish status/heartbeat MQTT. Backend sekarang punya bridge `python -m app.mqtt_bridge` untuk topic `pbl/devices/+/heartbeat` dan `pbl/sectors/+/alarm/status`.

## Bootstrap Seed Accounts
- User bootstrap awal dibuat dari `BOOTSTRAP_ADMIN_PASSWORD`, `BOOTSTRAP_DEVELOPER_PASSWORD`, `BOOTSTRAP_PIC_PASSWORD`, dan `BOOTSTRAP_AUDITOR_PASSWORD`.
- Device credential awal dibuat dari `BOOTSTRAP_DEVICE_CREDENTIAL`.
- Nilai default repo adalah placeholder local-only `change-local-*`, bukan credential produksi.
- Test suite secara eksplisit mengatur fixture credential lama (`admin123`, `developer123`, `pic123`, `auditor123`, `esp32-prototype-token`) hanya untuk pengujian lokal.

Ganti semua bootstrap value sebelum demo serius, staging, atau production.
