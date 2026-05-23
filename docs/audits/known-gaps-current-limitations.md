# Known Gaps / Current Limitations

## Status Umum
- Repo adalah executable baseline dengan production-hardening awal.
- Belum siap untuk deploy produksi atau uji end-to-end penuh.
- Target aktif sekarang adalah production-ready nyata sesuai `docs/plans/PBL-ProdReady.md` dan `docs/todos/08-production-execution-roadmap.md`.

## Backend Limitations
- `backend/app/worker.py` sudah menjalankan runtime polling dasar dan membaca kamera aktif dari database.
- `backend/app/services/worker_runtime.py` sudah memiliki YOLO analyzer code path, archive materialization, ffmpeg capture, stabilizer, snapshot, dan persistence path.
- Local YOLO smoke sudah berhasil dengan `ultralytics=True`, `torch=True`, dan `best.pt` loaded; real CCTV/frame threshold validation belum production-verified.
- Safe fallback/no-op masih ada untuk dev/test resilience; production-like runtime sekarang memakai YOLO langsung dan config fail-fast jika model/dependency tidak tersedia.
- `backend/app/api/streams.py` sudah menjadi relay MJPEG minimum working berbasis frame store in-memory, tetapi API/worker process terpisah tidak otomatis berbagi frame tanpa shared store/runtime design.
- `backend/app/api/cameras.py` test endpoint sudah melakukan ffmpeg RTSP/frame probe nyata; field validation terhadap CCTV/network production masih pending.
- `backend/app/api/events.py` hanya membuat violation/alarm saat request ditandai `confirmed_violation`, dan worker runtime sudah mengelola state stabilizer dasar.
- `backend/app/services/alarm.py` sudah bisa publish MQTT jika broker/dependency tersedia, tetapi belum ada loop auto-off atau worker device subscriber di repo ini.
- Heartbeat/status device sudah bisa diterima backend; stale sweep tersedia via endpoint admin dan worker maintenance otomatis. Worker health/ops production masih perlu dibuktikan.

## Frontend Limitations
- Login frontend sudah real ke backend via server action + auth cookie.
- Halaman inti dashboard sudah membaca API backend nyata.
- Halaman sekunder `logs/security`, `settings`, dan `users` sekarang juga membaca API backend nyata.
- `frontend/src/lib/dashboard-data.ts` masih ada untuk navigasi UI dan referensi dummy terbatas, jadi belum sepenuhnya bisa dihapus.
- Frontend belum punya lint/test pipeline dan strategi production error/loading state yang matang.

## Flow Limitations
- Flow dasar RTSP -> frame capture -> stabilizer -> detection event -> relay MJPEG sudah ada, serta backend sudah punya publish alarm, ingest heartbeat, dan sweep stale device; namun runtime nyata belum tervalidasi end-to-end.
- `analytics_daily`/job agregasi harian saat ini ditunda resmi; dashboard analytics memakai query summary live dari tabel operasional.
- Auth pattern worker ke API sekarang memakai `X-Worker-Key`; worker runtime lokal saat ini memakai persist langsung ke service internal, bukan HTTP loopback.
- WhatsApp/GOWA status sekarang mencakup `skipped`, `queued`, `retrying`, `failed`, `dead_letter`, dan `sent`; GOWA adalah provider yang dipilih dan server dilaporkan sudah dibuat, tetapi repo masih butuh kontrak endpoint/payload/media final, idempotency key, dan reconciliation provider.

## Testing Limitations
- Backend verification baseline sekarang lebih kuat untuk role matrix, relay safety, worker-confirmed flow, heartbeat ingest, dan stale sweep.
- Banyak skenario integration/E2E fisik masih belum executable karena perangkat/runtime nyata belum tersedia.
- Manual validation CCTV/ESP32/WhatsApp nyata masih blocked oleh environment/perangkat/provider final.

## Documentation Limitations
- Dokumen historis `docs/plans/PBL-Prototype.md`, `docs/todos/00-ringkasan.md`, dan `docs/todos/01-strategy-roadmap.md` masih memakai bahasa prototype karena merekam baseline awal.
- Dokumen aktif production adalah `docs/plans/PBL-ProdReady.md` dan `docs/todos/08-production-execution-roadmap.md`.
- Checklist lama harus dibaca sebagai konteks, bukan klaim production-ready.
