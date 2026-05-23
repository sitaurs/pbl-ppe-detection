# Risiko, Konflik, dan Open Questions

## Risiko, Dampak, dan Mitigasi

| Risiko | Dampak | Mitigasi |
| --- | --- | --- |
| Model YOLO fluktuatif antara lengkap/tidak lengkap | Alarm palsu dan spam WhatsApp | Temporal confirmation, safe-frame hysteresis, cooldown, threshold terpisah, minimum box size, PPE-person matching |
| Hardware server tidak kuat menjalankan YOLO realtime | FPS rendah dan delay alarm | Sampling frame, resize, model ringan, GPU jika tersedia, fallback CPU dengan ekspektasi FPS jelas |
| RTSP CCTV putus-putus | Live view/worker gagal | Reconnect/backoff, status camera, stream test, network wired untuk CCTV/server |
| RTSP credential bocor ke frontend | Risiko keamanan CCTV | Server-side relay, response filtering, security review browser network tab |
| MQTT/device credential salah atau unknown device | Alarm tidak berbunyi atau device palsu | Device UID, token/hash, active status, security log, whitelist pairing |
| ESP32 Wi-Fi tidak stabil | Alarm offline | AP dekat zona, heartbeat/last_seen, status dashboard, wired backbone untuk server/CCTV |
| Kontrak GOWA belum tervalidasi di repo | Notifikasi tertunda atau payload salah | Catat endpoint/token/payload/media contract, env validation, retry/dead-letter, notification log, fallback manual follow-up |
| Hardcoded config dari legacy script terbawa | Sulit scale dan raw secret risk | Treat legacy as reference only, DB-driven config, `.env.example`, no secret in repo |
| Role PIC/auditor salah filter | Data sektor bocor atau akses edit tidak sah | RBAC tests, API authorization per endpoint, UAT role matrix |
| Tidak ada deploy/runbook | Demo sulit diulang | Phase 10 wajib menghasilkan deploy/rollback/handoff docs |

## Konflik dan Pendekatan Teraman
- Legacy `ServiceAPDBackend (1).py` memakai hardcoded HiveMQ credential/topic, AES key/IV, camera default, model path lokal, dan GPU-only. Spec final meminta DB-driven config, no hardcoded secret, MQTT over TLS preferred, dan worker terpisah. Pendekatan teraman: jangan copy sebagai source final; ambil hanya pembelajaran class mapping/flow YOLO bila relevan.
- `ServiceAPDBackend.py` kosong, sedangkan user menyebut file itu untuk YOLO. Pendekatan teraman: catat bahwa file kosong dan logic reference ada di `ServiceAPDBackend (1).py`.
- Dokumen awal menyebut opsi kamera lebih luas, tetapi klarifikasi user menetapkan CCTV IP Camera RTSP. Pendekatan teraman: ikuti klarifikasi user dan spec terbaru.

## Open Questions
- Stack final backend apa yang akan dipakai?
- Stack final frontend apa yang akan dipakai?
- Database awal pasti SQLite atau langsung PostgreSQL?
- Apakah MQTT broker lokal akan dipakai, atau tetap broker cloud selama prototype?
- Detail final GOWA apa yang dipakai: endpoint, token, payload field, format nomor, media/snapshot, response id/status, timeout, dan failure response?
- Model YOLOv8 final disimpan di mana dan class mapping pastinya apa?
- Hardware server target punya GPU atau CPU-only?
- Berapa nilai awal threshold, confirmation frames, safe frames, dan cooldown yang diinginkan untuk demo?
- Apakah snapshot saja cukup, atau wajib short video snippet untuk notifikasi?
- Apakah Cloudflare Tunnel Zero Trust wajib untuk demo atau hanya optional remote access?

## Catatan Implementasi
- Jangan implement code sebelum rencana ini disepakati jika user masih ingin planning first.
- Setelah implementasi dimulai, update docs di `docs/todos/` bila ada keputusan stack atau command baru.
- Jangan commit secret, RTSP URL asli, password MQTT, token WhatsApp, atau nomor pribadi yang tidak boleh dipublikasikan.
- Semua config sektor/camera/alarm/topic harus berasal dari DB atau env yang aman, bukan string hardcoded.
- Worker detection, backend API, stream relay, MQTT integration, dashboard, dan firmware harus punya boundary jelas.
- Anti false alarm harus dianggap requirement utama, bukan nice-to-have.
- Untuk UI/UX, gunakan `docs/todos/02-dashboard-wireframes.md` sebagai struktur informasi; visual style bebas mengikuti desain yang akan dibuat user.
