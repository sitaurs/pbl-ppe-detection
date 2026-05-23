# Ringkasan Rencana PBL Monitoring APD

> Catatan status: dokumen ini adalah ringkasan awal perencanaan. Untuk status produksi terkini gunakan `docs/plans/PBL-ProdReady.md` dan `docs/todos/08-production-execution-roadmap.md`.

## Goal
Membangun prototype sistem monitoring kepatuhan APD per sektor dari nol sampai siap diuji/didemokan, dengan CCTV IP Camera RTSP, YOLOv8, backend/database, stream relay dashboard, ESP32 Dev sebagai alarm sektoral via MQTT, WhatsApp notification, RBAC, dan dashboard analitik.

## Scope
- Prototype awal mendukung 1 node/sektor, tetapi desain data dan konfigurasi harus scalable untuk multi-node.
- 1 node berarti 1 sektor monitoring, bukan 1 perangkat fisik.
- Setiap sektor/node berisi CCTV IP Camera, ESP32 alarm device, metadata sektor, PIC/kontak penanggung jawab, dan status operasional.
- Kamera adalah CCTV IP Camera via RTSP ke server lokal/laptop.
- ESP32 Dev hanya menjadi alarm controller untuk PAM 5V amplifier/speaker.
- Konfigurasi kamera, sektor, alarm, user, topic MQTT, dan kontak tidak boleh hardcoded di source final; server membaca config aktif dari database.
- Browser/dashboard tidak boleh menerima raw RTSP URL atau credential CCTV.
- Detection worker harus terpisah dari request normal backend/dashboard.
- Dashboard harus responsive untuk desktop dan browser Android.

## Non-Goals
- Tidak membuat app Android native terlebih dahulu; Capacitor hanya opsi setelah web dashboard stabil.
- Tidak memprioritaskan Electron/Windows app kecuali diminta dosen/user.
- Tidak memakai ESP32-CAM, kamera HP, atau webcam generic sebagai arah final.
- Tidak menyalin langsung legacy script YOLO sebagai arsitektur production.
- Tidak membuat custom payload encryption MQTT kecuali ada kebutuhan eksplisit; prefer MQTT over TLS bila feasible.

## Dokumen yang Direview
- `AGENTS.md`
- `docs/plans/PBL-Prototype.md`
- `docs/specs/System-Architecture.md`
- `docs/specs/Vision-Pipeline.md`
- `docs/specs/IoT-Alarm.md`
- `docs/specs/Network-Security.md`
- `docs/specs/Dashboard-RBAC.md`
- `docs/specs/Data-Model.md`
- `document_text.txt`
- `ServiceAPDBackend.py`
- `ServiceAPDBackend (1).py`

## File/Area yang Terdampak Nantinya
- Backend API dan database schema/migration.
- Detection worker YOLOv8.
- Stream relay untuk live/detection view.
- MQTT broker/client integration.
- ESP32 firmware alarm controller.
- Frontend dashboard responsive.
- Notification service WhatsApp.
- Security/RBAC/logging.
- Dokumentasi setup, run, test, deploy, rollback, dan handoff.

## Asumsi Awal Dan Status Terkini
- Asumsi awal SQLite sudah bergeser: baseline saat ini memakai PostgreSQL untuk runtime, sementara SQLite hanya dipakai test otomatis.
- Server lokal/laptop menjadi host backend, detection worker, stream relay, database, dan integrasi MQTT/GOWA selama baseline lokal; production wajib punya deploy surface yang jelas.
- CCTV dan server idealnya wired Ethernet ke MikroTik/switch; ESP32 via Wi-Fi/AP pada LAN yang sama.
- YOLOv8 model dari teman digunakan sebagai artefak model/reference; kode analyzer sudah ada, tetapi produksi masih perlu smoke test real `ultralytics`/`torch`/`best.pt`.
- Provider WhatsApp sudah diarahkan ke GOWA/go-whatsapp-web-multidevice; server GOWA dilaporkan sudah dibuat, tetapi repo masih perlu kontrak endpoint/token/payload/media dan bukti staging.

## Open Questions Ringkas Terkini
- Kontrak final GOWA: endpoint, auth token, payload field, format nomor, media/snapshot, response id/status, timeout, dan failure response.
- Smoke test model YOLOv8 final dengan dependency produksi dan class mapping APD.
- Mekanisme deploy final belum ada di repo.
- Target hardware server final belum dikunci: laptop CPU-only, laptop GPU, mini PC, atau server lain.

## Catatan Dokumen/File Awal
- Bagian "tidak ditemukan" pada versi awal sudah tidak akurat untuk beberapa item: repo sekarang memiliki `README.md`, frontend `package.json`/lockfile, backend `requirements.txt`, `.env.example`, Alembic migration, test otomatis, dan `docker-compose.yml` untuk Postgres.
- Yang masih belum tersedia sebagai production surface: CI/CD workflow, Dockerfile/service manifest backend-worker-frontend, ESP32 firmware source final di repo, API contract eksplisit, dan deploy/runbook final.
