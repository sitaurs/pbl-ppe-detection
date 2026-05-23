# Execution Roadmap - Structured TODO

## Phase 0 - Doc Alignment
- [x] Selaraskan `AGENTS.md` dengan kondisi implementasi nyata.
- [x] Catat audit repo, checklist gap, known limitations, dan backend placeholder review di `docs/audits/`.
- [x] Selaraskan `docs/specs/Data-Model.md` ke baseline PostgreSQL aktif.
- [x] Pisahkan `docs/todos/03-testing-uat.md` antara yang executable sekarang vs blocked.
- [x] Tegaskan `docs/todos/04-deploy-rollback.md` mana command nyata vs target masa depan.

## Phase 1 - Backend Minimum Test-Ready
- [x] Tentukan auth strategy worker ke backend API.
- [x] Implement worker real yang membaca kamera aktif dari DB/API.
- [x] Integrasikan stabilizer anti-false-alarm ke flow deteksi nyata.
- [x] Pastikan event ke backend hanya dikirim saat violation confirmed atau state penting lain yang dibutuhkan.
- [x] Rapikan `events.py` agar tidak menjadi jalur bypass anti-false-alarm.
- [x] Tambahkan/rapikan test backend untuk flow deteksi-konfirmasi-cooldown.

## Phase 2 - Stream Relay Minimum Working
- [x] Ganti placeholder `backend/app/api/streams.py` dengan relay MJPEG minimum working.
- [x] Pastikan endpoint relay tetap role-aware dan tidak mengekspos RTSP mentah.
- [x] Definisikan perbedaan Live View vs Detection View pada implementasi awal.
- [x] Tambahkan smoke check untuk endpoint relay.

## Phase 3 - MQTT / IoT Alarm Real Flow
- [x] Implement publisher MQTT untuk alarm command dari backend.
- [x] Implement jalur ingest heartbeat/status device.
- [x] Update `AlarmDevice.last_seen` dan status offline/online.
- [x] Buat `alarm test` benar-benar publish ke broker, bukan hanya queue log.
- [x] Tambahkan logging untuk device auth failure dan heartbeat timeout.

## Phase 4 - Frontend API Cutover
- [x] Implement login real di `frontend/src/app/login/page.tsx` ke `/api/v1/auth/login`.
- [x] Tambahkan token/session handling frontend.
- [x] Ganti dependency utama ke `frontend/src/lib/dashboard-data.ts` dengan fetch API backend.
- [x] Sambungkan halaman prioritas: login, dashboard, sectors, cameras, alarms, violations, analytics, notifications.
- [x] Terapkan role-gated UI sesuai backend RBAC.
- [x] Cutover halaman sekunder `logs/security`, `settings`, dan `users` ke API backend nyata.

## Phase 5 - Analytics and Notification Hardening
- [x] Putuskan apakah `analytics_daily` dipakai sekarang atau ditunda resmi.
- [x] Jika dipakai, buat update path/job yang konsisten.
- [x] Rapikan status delivery WhatsApp dan kebijakan retry/failure.
- [x] Pastikan dashboard analytics memakai data real, bukan dummy.

## Phase 6 - Test Readiness Gate
- [x] Backend: `python -m pytest` hijau setelah perubahan.
- [x] Frontend: `npm run typecheck` hijau.
- [x] Frontend: `npm run build` hijau.
- [x] Verifikasi auth role: superuser/admin/developer/pic/auditor.
- [x] Verifikasi worker -> event -> violation -> notification -> alarm command.
- [x] Verifikasi relay tidak membocorkan RTSP credential.
- [x] Verifikasi heartbeat/status device masuk dan terlihat di dashboard/API.

## Phase 7 - Pre-Deploy Review
- [x] Review semua `Known Gaps` dan hapus yang sudah selesai.
- [x] Update `03-testing-uat.md` menjadi checklist final executable.
- [x] Update `04-deploy-rollback.md` menjadi prosedur deploy nyata.
- [x] Putuskan apakah repo sudah layak disebut "test-ready before deploy".
