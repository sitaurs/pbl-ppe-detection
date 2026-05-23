# TODOS - PBL Monitoring APD

Dokumen ini adalah indeks utama. Detail rencana dipisah agar tidak menumpuk dalam satu file.

## Urutan Baca
- `docs/todos/00-ringkasan.md` - konteks awal dan scope baseline.
- `docs/todos/01-strategy-roadmap.md` - roadmap historis baseline dari nol sampai handoff internal.
- `docs/plans/PBL-ProdReady.md` - plan aktif untuk production-ready.
- `docs/todos/08-production-execution-roadmap.md` - checklist eksekusi production aktif Phase 0-9.
- `docs/todos/03-testing-uat.md` - testing plan dan checklist UAT/manual verification.
- `docs/todos/04-deploy-rollback.md` - current deploy commands dan gap production deploy.
- `docs/todos/05-risiko-open-questions.md` - risiko, konflik, open questions, catatan implementasi.

## Status Saat Ini
- Repo sudah memiliki executable baseline dengan production-hardening awal, tetapi belum app final/production.
- Stack yang dipilih: FastAPI, PostgreSQL, Next.js, integrasi WhatsApp via GOWA/`go-whatsapp-web-multidevice`, MQTT alarm ESP32, CCTV RTSP, dan YOLO model path configurable lewat env.
- Backend baseline sudah dibuat: API, model DB, Alembic migration, seed, RBAC, security log, detection event, notification/alarm record, worker runtime, stabilizer anti-false-alarm, HTTP heartbeat, MQTT heartbeat/status bridge, stale sweep manual+worker maintenance, dan MQTT publish path.
- Backend test terakhir: `/tmp/opencode/pbl-venv/bin/python -m pytest` dari `backend/` menghasilkan 47 passed.
- Frontend dashboard sudah terkoneksi ke backend untuk halaman utama dan halaman sekunder utama.
- Frontend verification terakhir: `npm install`, `npm run typecheck`, dan `npm run build` dari `frontend/` berhasil.
- Worker default memakai integrasi YOLO; fallback aman hanya untuk dev/test, sementara production mode fail-fast tanpa no-op fallback. Smoke test venv sementara berhasil load `ultralytics`, `torch`, dan `best.pt`, tetapi real CCTV/frame validation belum selesai.
- Database PostgreSQL lokal Docker Compose sudah diuji dengan `/tmp/opencode/pbl-venv/bin/python -m alembic upgrade head` sampai revision `0002_notification_retry_state` dan `/tmp/opencode/pbl-venv/bin/python -m app.db.seed`.
- Firmware ESP32 MQTT untuk alarm PAM8403 tersedia di `firmware/esp32-alarm-mqtt/`; validasi fisik masih menunggu device.
- `ServiceAPDBackend.py` kosong.
- `ServiceAPDBackend (1).py` hanya reference/legacy YOLO, bukan arsitektur final.
- Implementasi production harus mengikuti plan/spec di `docs/plans/PBL-ProdReady.md`, `docs/todos/08-production-execution-roadmap.md`, dan `docs/specs/`.

## Prinsip Penting
- Jangan hardcode `camera_1`, `sector_1`, IP, RTSP URL, MQTT topic, credential, atau nomor WhatsApp di source final.
- 1 node berarti 1 sektor monitoring.
- Kamera final adalah CCTV IP Camera via RTSP.
- ESP32 Dev adalah alarm controller, bukan camera node.
- Browser/dashboard tidak boleh menerima raw RTSP URL atau credential CCTV.
- Detection worker harus terpisah dari backend/dashboard request normal.
- Alarm/notification hanya boleh aktif setelah violation confirmed, bukan dari satu frame.
- Jangan klaim production-ready tanpa evidence staging dari real YOLO, real CCTV RTSP, real MQTT/ESP32 speaker, real WhatsApp provider plus reconciliation, scheduler, deploy, observability, backup, dan rollback.

## Next Work
- Jalankan Phase 0-9 di `docs/todos/08-production-execution-roadmap.md`; production readiness adalah target aktif, bukan sekadar demo/prototype.
- Validasi runtime nyata berikutnya: uji class/threshold YOLO dengan frame CCTV nyata, uji RTSP CCTV target, MQTT publish/heartbeat ESP32, dan adapter GOWA sesuai endpoint VPS/server final.
- Pastikan class mapping final model YOLOv8 cocok dengan label produksi sebelum field validation.
- Lanjutkan production gaps: provider message polling/webhook GOWA, frontend UX polish/UAT penuh, validasi fisik MQTT ESP32/PAM8403, reverse proxy production wiring, metrics/alerting live, rollback drill, dan staging validation.
- Rotasi/ganti credential Neon bila pernah terlanjur dibagikan di chat publik; simpan hanya di `.env` lokal atau secret manager.
