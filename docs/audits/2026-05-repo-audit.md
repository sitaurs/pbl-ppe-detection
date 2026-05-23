# Repo Audit - 2026-05-19

## Status Dokumen
- Dokumen ini adalah audit historis baseline awal.
- Banyak gap yang tercatat di audit awal sudah berubah setelah implementasi berikutnya.
- Untuk status production terbaru, gunakan `docs/audits/production-ready-audit-2026-05.md`, `docs/plans/PBL-ProdReady.md`, dan `docs/todos/08-production-execution-roadmap.md`.

## Scope Audit Awal
- Audit repo baseline vs implementasi nyata saat itu.
- Fokus saat itu: konsistensi docs, placeholder backend/frontend, gap arsitektur, dan kesiapan uji sebelum deploy.

## Ringkasan Historis
- Pada audit awal, repo sudah punya baseline backend, data model, auth, RBAC, dan UI skeleton.
- Pada audit awal, repo belum siap deploy atau uji end-to-end penuh karena worker deteksi, stream relay real, frontend auth real, MQTT publisher real, heartbeat device, dan analytics update pipeline belum selesai.
- Setelah audit ini, sebagian besar baseline tersebut sudah dikerjakan: worker runtime, MJPEG relay minimum, frontend login/API cutover, MQTT publish path, heartbeat, stale sweep, stabilizer, dan test coverage bertambah.

## Status Yang Sekarang Tidak Lagi Akurat Jika Dibaca Mentah
- Worker deteksi tidak lagi sekadar skeleton; worker runtime membaca kamera aktif dari DB dan punya analyzer YOLO code path dengan fallback.
- Stream relay tidak lagi placeholder text response; relay MJPEG minimum berbasis in-memory frame store sudah ada.
- Frontend login tidak lagi dummy; login server action sudah memanggil backend auth dan menyimpan auth cookie.
- MQTT alarm tidak lagi hanya topic/payload/queue log; publish function dasar sudah ada.
- Heartbeat/status device sudah punya endpoint ingest, stale sweep manual, dan worker maintenance otomatis pada implementasi terbaru.

## Gap Yang Masih Relevan Untuk Production
- Local smoke `ultralytics`/`torch`/`best.pt` sudah berhasil, tetapi inferensi frame CCTV nyata belum tervalidasi di runtime production.
- RTSP probe camera test sudah diimplementasikan, tetapi validasi CCTV/network nyata masih belum selesai.
- MQTT broker -> ESP32 speaker belum tervalidasi end-to-end.
- WhatsApp delivery sudah punya retry/backoff/dead-letter, tetapi kontrak GOWA final, idempotency, dan reconciliation belum tervalidasi.
- Stale device sweep sudah otomatis via worker maintenance, tetapi worker health/ops production belum selesai.
- Deploy packaging, CI, observability, backup/restore, rollback, dan staging validation masih belum selesai.

## Recommendation Saat Ini
- Jangan pakai audit historis ini sebagai status akhir.
- Pakai production audit dan roadmap aktif untuk pekerjaan berikutnya.
- Repo saat ini harus diperlakukan sebagai executable baseline dengan production-hardening awal, bukan production-ready.
