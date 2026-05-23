# Deploy, Rollback, dan Post-Deploy

## Status Dokumen Ini
- Ini adalah prosedur start/deploy untuk baseline lokal/internal saat ini, bukan SOP produksi final.
- Cocok untuk environment demo/dev yang menjalankan database, backend, worker, dan frontend secara manual.
- Production deploy belum siap karena real CCTV/device validation, provider reconciliation GOWA, observability/alerting lengkap, backup/rollback drill, reverse proxy/broker final, dan staging evidence belum selesai.
- Work production deploy aktif dilacak di Phase 7-9 `docs/todos/08-production-execution-roadmap.md`.

## Current Start Procedure

### 1. Siapkan Database
Opsi Docker Compose:
```powershell
docker compose up -d db
```

Opsi non-Docker:
- Jalankan PostgreSQL 16 lokal atau Neon PostgreSQL.
- Set `DATABASE_URL` di `backend/.env` atau runtime env.

### 2. Siapkan Backend
```powershell
cd backend
python -m pip install -r requirements.txt
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

### 3. Jalankan Worker
```powershell
cd backend
python -m app.worker
```

Catatan:
- Worker sekarang minimum working dan akan polling kamera aktif dari database.
- Worker default dev/test memakai integrasi YOLO dengan fallback aman; production-like env memakai YOLO langsung tanpa fallback no-op.
- Untuk production, runtime harus fail fast atau marked unhealthy jika model/dependency wajib tidak tersedia.
- Local smoke di `/tmp/opencode/pbl-venv` sudah membuktikan `ultralytics`, `torch`, dan `best.pt` bisa dimuat. Validasi frame CCTV nyata/class threshold tetap belum diklaim.

### 4. Siapkan Frontend
```powershell
cd frontend
npm install
npm run dev
```

### 5. Verification Before Use
```powershell
cd backend
python -m pytest
```

```powershell
cd frontend
npm run typecheck
npm run build
```

## Last Verified Results
- `/tmp/opencode/pbl-venv/bin/python -m pytest` dari `backend/`: `47 passed`.
- `/tmp/opencode/pbl-venv/bin/python -m alembic upgrade head` berhasil di PostgreSQL lokal Docker Compose sampai revision `0002_notification_retry_state`.
- `/tmp/opencode/pbl-venv/bin/python -m app.db.seed` berhasil di PostgreSQL lokal Docker Compose.
- `npm install` dari `frontend/`: berhasil; npm melaporkan 2 moderate vulnerabilities.
- `npm run typecheck` dari `frontend/`: berhasil.
- `npm run build` dari `frontend/`: berhasil dengan Next.js `15.5.18`.
- YOLO dependency/model smoke di `/tmp/opencode/pbl-venv`: `ultralytics=True`, `torch=True version=2.12.0+cu130`, `model_loaded=True`, class `{0: 'helmet', 1: 'vest'}`. Real CCTV inference/threshold validation belum diklaim.
- `docker compose --env-file .env.production.example -f docker-compose.production.example.yml config` berhasil dengan service DB/API/worker/frontend/MQTT.
- `docker build -t pbl-apd-frontend:verify ./frontend` berhasil.
- Image backend verify tersedia lokal; build command backend sempat timeout saat final unpack karena dependency image besar.

## Security Notes
- Connection string PostgreSQL/Neon wajib disimpan di `.env` lokal atau secret manager, bukan di source code atau dokumentasi repo.
- Production/staging wajib override `SECRET_KEY`, `WORKER_API_KEY`, `DATABASE_URL`, `CORS_ORIGINS`, `BOOTSTRAP_*`, dan `BOOTSTRAP_DEVICE_CREDENTIAL`; set `SEED_DEMO_ASSETS=false`.
- RTSP credential tetap backend-side; browser hanya boleh menerima stream relay endpoint.
- Jangan commit `.env`, snapshot lokal, atau credential device.

## Rollback Procedure Saat Ini
- Hentikan proses frontend, backend API, dan worker yang baru dijalankan.
- Restore `backend/.env` atau runtime env ke versi terakhir yang diketahui stabil.
- Jika ada migration/data change berisiko, restore backup database; untuk baseline saat ini, restore backup lebih aman daripada rollback manual yang spekulatif.
- Jalankan kembali versi code terakhir yang stabil.
- Ulangi smoke check minimum:
- login frontend/backend
- daftar sector/camera/alarm
- worker start tanpa crash
- stream relay endpoint tidak expose raw RTSP
- heartbeat/stale sweep path masih berfungsi

Rollback tidak boleh:
- menghapus evidence snapshot tanpa backup
- mengubah MQTT topic/device UID sembarangan
- mengembalikan source ke versi yang menyisipkan secret hardcoded

## Production Deploy Surface Saat Ini
- `backend/Dockerfile` membangun image backend API dengan Python, ffmpeg, `ultralytics`/`torch` dependencies dari `requirements.txt`, Alembic, dan app source.
- Worker memakai image backend yang sama dengan command `python -m app.worker`.
- `frontend/Dockerfile` membangun Next.js production runtime via `npm ci` dan `npm run build`.
- `docker-compose.production.example.yml` menyediakan template DB, API, worker, mqtt-bridge, frontend, volumes snapshot/model, env file `.env.production`, dan healthcheck API/worker.
- Template compose menyertakan Mosquitto MQTT smoke service; hardening production MQTT, contoh auth config, dan ACL dijelaskan di `deploy/README.md`.
- `.env.production.example` menyediakan placeholder env production tanpa secret nyata.
- `.github/workflows/ci.yml` menjalankan backend pytest dan frontend typecheck/build pada push/PR.
- `docs/todos/09-ops-runbook.md` mendokumentasikan health/metrics, alert minimum, backup, restore, dan rollback.
- `scripts/backup-postgres.sh` dan `scripts/restore-postgres.sh` adalah script referensi untuk backup/restore PostgreSQL.

## Production Deploy SOP Yang Masih Harus Dibuat
- Broker MQTT/reverse proxy/TLS/provider checks final di compose/service manifest production nyata.
- Migration/seed release step yang eksplisit dan aman untuk production-mode tanpa demo seed.
- CI tambahan untuk migration smoke, image build, dependency audit, dan lint jika ditambahkan.
- Health checks untuk API readiness dan worker health file sudah ada; `/metrics` dasar sudah ada, tetapi masih perlu checks untuk broker, WhatsApp provider, ffmpeg, model availability, dan frame freshness.
- Backup/restore procedure untuk DB dan snapshot evidence sudah didokumentasikan; local restore drill ke database sementara berhasil, tetapi production drill belum.
- Rollback procedure dengan migration/data compatibility notes sudah didokumentasikan, tetapi belum diuji sebagai drill.
- Monitoring/logging/metrics/alerts runbook dasar sudah ada, tetapi alert routing live belum dikonfigurasi.

## Post-Start Checklist Saat Ini
Sudah executable sekarang:
- Backend `/health` merespons `ok`.
- Backend `/health/ready` mengecek database.
- Worker menulis health snapshot JSON ke `WORKER_HEALTH_PATH` setelah cycle.
- Login admin berhasil.
- Sector baseline tampil active.
- Dashboard utama dan halaman sekunder berbasis API bisa diakses sesuai role.
- Worker runtime start tanpa crash.
- Relay endpoint tetap tidak membocorkan RTSP credential.
- Heartbeat device valid mengubah `last_seen` dan status.
- MQTT bridge menerima heartbeat/status ESP32 dari broker dan mengubah status device di DB pada level unit/integration test.
- Sweep stale device manual dan worker maintenance bisa menandai device menjadi `offline`.
- Security logs menerima event baru seperti login failure dan device auth failure.

Masih butuh runtime/device nyata:
- Camera connection real ke RTSP.
- Live relay tampil dengan frame real dari CCTV.
- Real CCTV/video class mapping dan threshold inferensi YOLO.
- MQTT publish diterima ESP32 firmware, heartbeat/status balik lewat broker, dan speaker PAM8403 benar-benar berbunyi.
- GOWA/WhatsApp status `sent` tervalidasi pada provider nyata untuk text, image URL, dan valid JPEG multipart ke recipient test.
- Confirmed violation real dari inferensi YOLO menghasilkan alarm/notification fisik.

## Decision
- Repo ini `belum layak disebut production deploy ready`.
- Repo ini `layak disebut executable internal baseline` untuk backend/frontend verification, smoke check lokal, dan validasi integrasi dasar tanpa device/inferensi nyata.
- Target aktif berikutnya adalah menyelesaikan Phase 0-9 production roadmap sampai semua logic utama berjalan nyata.
