# Testing Plan dan UAT

## Automated Verification Baseline
- Backend automated verification terakhir: `/tmp/opencode/pbl-venv/bin/python -m pytest` dari `backend/` -> `47 passed`.
- Frontend static verification terakhir: `npm run typecheck` -> success, `npm run build` -> success dengan Next.js `15.5.18`.
- Database verification terakhir: `/tmp/opencode/pbl-venv/bin/python -m alembic upgrade head` berhasil pada PostgreSQL lokal Docker Compose sampai revision `0002_notification_retry_state`, lalu `/tmp/opencode/pbl-venv/bin/python -m app.db.seed` berhasil.
- YOLO smoke terbaru di venv sementara `/tmp/opencode/pbl-venv`: `ultralytics=True`, `torch=True version=2.12.0+cu130`, `model_loaded=True`, class model `{0: 'helmet', 1: 'vest'}`; real CCTV/frame validation belum diklaim.

## Coverage Yang Sudah Executable Sekarang
- RBAC backend per role: `superuser`, `admin/developer`, `pic`, `auditor`.
- APD status decision: `complete`, `no_helmet`, `no_vest`, `missing_both`.
- Temporal confirmation logic dan recovery stabilizer.
- Worker-confirmed flow: detection -> violation -> notification record -> alarm log.
- YOLO analyzer path diuji dengan mocked model/dependency dan smoke model-load nyata; field inference dengan CCTV nyata belum tervalidasi.
- Relay safety: response kamera tidak mengekspos `rtsp_url`; stream endpoint tetap lewat relay `/api/v1/streams/...`.
- Heartbeat device valid/invalid, security log `device_auth_failure`, dan stale sweep `heartbeat_timeout`.
- Security log login failure/login success dan config change baseline.

## Smoke Checks Yang Bisa Dijalankan Sekarang
Prasyarat:
- PostgreSQL aktif.
- Backend API berjalan.
- Frontend berjalan.
- Worker runtime berjalan.
- MQTT broker opsional untuk uji publish nyata.

Checklist:
- Login frontend sebagai `admin` berhasil.
- Dashboard utama memuat data backend nyata.
- Halaman `sectors`, `cameras`, `alarms`, `violations`, `analytics`, `notifications`, `logs/security`, `settings`, `users` bisa dibuka sesuai role.
- `PIC` hanya melihat sektor assigned.
- `Auditor` tetap read-only pada endpoint admin-protected.
- `POST /api/v1/alarm-devices/heartbeat` mengubah `last_seen` dan status device.
- `POST /api/v1/alarm-devices/sweep-stale` menandai device lama menjadi `offline`.
- Endpoint MJPEG relay menolak saat frame belum ada (`503`) dan tidak pernah mengembalikan raw RTSP credential.

## Production Validation Yang Wajib Sebelum Klaim Ready
- Real `ultralytics` dan `torch` terpasang di runtime target.
- `best.pt.zip` berhasil dimaterialisasi menjadi model yang bisa diload.
- Worker menjalankan inference nyata pada frame CCTV dan label mapping cocok dengan model APD final.
- `POST /api/v1/cameras/{id}/test` melakukan probe RTSP/frame capture nyata.
- MJPEG relay tampil stabil di browser desktop dan Android dari CCTV nyata.
- MQTT publish benar-benar diterima ESP32 dan speaker berbunyi.
- Heartbeat/offline detection berjalan otomatis via worker maintenance job dan MQTT bridge di runtime production.
- GOWA/WhatsApp message benar-benar terkirim dengan caption/media yang sesuai, plus retry/backoff/dead-letter/reconciliation untuk failure.
- Production deploy surface, health checks, logs/metrics/alerts, backup/restore, dan rollback terbukti.

## Manual Validation Yang Masih Butuh Runtime Nyata
- CCTV RTSP connection test end-to-end.
- Worker behavior di kondisi lighting change, blur, occlusion, partial body, person kecil/jauh, dan APD tertutup objek lain.
- Real RTSP -> YOLO -> confirmed violation -> snapshot -> MQTT alarm -> ESP32 speaker -> WhatsApp notification.

## Masih Blocked Oleh Gap Implementasi/Environment
- Inferensi YOLO/APD nyata sudah punya code path dan model-load smoke, tetapi belum divalidasi dengan frame CCTV nyata dan class/threshold final.
- Production fail-fast untuk model/dependency/provider/storage/ffmpeg sudah ada; API readiness, `/metrics` dasar, worker health file dengan failure counters, stale-frame handling, dan snapshot retention dasar sudah ada, alerting production masih belum.
- Scheduler/background job otomatis untuk stale device sweep sudah ada via worker maintenance cycle.
- GOWA server di VPS sudah tervalidasi reachable/logged-in dan kontrak endpoint/payload/media sudah dicatat/diimplementasikan; text, image URL, dan valid JPEG multipart delivery berhasil ke recipient test yang diberikan user. Recipient check reconciliation ada; provider message polling/webhook masih pending.
- Belum ada E2E otomatis untuk browser + worker + broker + device nyata.
- Dockerfile, compose template dengan MQTT smoke service dan mqtt-bridge, CI, `.env.production.example`, `/metrics`, runbook ops, backup/restore scripts, dan local restore drill sudah ada; rollback drill production masih belum tervalidasi.

## Security Checklist
- [x] Browser/API response tidak mengekspos RTSP URL/password.
- [x] Login failure tercatat di security log.
- [x] PIC tidak bisa akses sektor lain.
- [x] Auditor tidak bisa memakai endpoint admin.
- [x] Unknown device / credential salah ditolak dan logged.
- [x] Secret tidak disimpan di repo.
- [x] Production runtime fail-fast jika critical secret/config/model/provider masih placeholder atau kosong.

## UAT Decision
- Repo ini sudah punya baseline testable untuk backend, frontend static checks, dan smoke checks internal.
- Repo ini belum lulus UAT perangkat nyata karena CCTV/ESP32/WhatsApp/YOLO runtime belum tervalidasi end-to-end.
- Production UAT harus mengikuti Phase 8 dan Phase 9 di `docs/todos/08-production-execution-roadmap.md`.
