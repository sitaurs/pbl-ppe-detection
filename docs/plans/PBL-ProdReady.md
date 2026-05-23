---
plan name: PBL-ProdReady
plan description: Production execution roadmap
plan status: active
---

## Idea
Menjadikan baseline PBL Monitoring APD ini benar-benar production-ready, bukan sekadar prototype/demo. Production-ready berarti semua jalur utama berjalan nyata dan tervalidasi: backend/API, frontend dashboard, worker YOLO dengan model APD asli, RTSP CCTV asli, MJPEG/relay aman, MQTT ke ESP32 alarm asli, heartbeat dan scheduler otomatis, WhatsApp REST delivery via GOWA/`go-whatsapp-web-multidevice` dengan retry, deploy reproducible, observability, backup/rollback, serta staging validation berbasis bukti.

## Current Baseline
- Prototype roadmap Phase 0-7 sudah menjadi baseline executable.
- Backend/API, DB model, Alembic, seed, RBAC, security logs, MQTT publish path, heartbeat ingest, stale sweep endpoint, worker runtime, frontend API cutover, dan automated tests sudah ada.
- Secret/config hardening dan YOLO analyzer integration sudah selesai secara code-level.
- Real production belum boleh diklaim sampai real model-load/inference, RTSP CCTV, MQTT/ESP32, WhatsApp provider, scheduler, deploy surface, observability, dan staging validation selesai.

## Production Definition Of Done
- Production runtime tidak boleh diam-diam fallback ke demo/no-op untuk fungsi utama.
- Worker production harus memakai YOLO model APD nyata dan menghasilkan detection event dari frame CCTV nyata.
- Camera test harus benar-benar memvalidasi RTSP/frame capture, bukan hanya mengubah status konfigurasi.
- Alarm harus benar-benar publish ke broker dan diterima ESP32 yang menyalakan speaker.
- WhatsApp harus benar-benar terkirim atau masuk retry/dead-letter yang terobservasi.
- Device offline detection harus otomatis, bukan endpoint manual admin.
- Browser tidak pernah menerima raw RTSP URL, password CCTV, secret, token, atau credential device.
- Backend, worker, frontend, database, broker, dan dependency runtime punya packaging/deploy/rollback yang reproducible.
- Observability minimum tersedia untuk API, worker, stream, MQTT, heartbeat, notification, dan storage/snapshot.
- Status `production-ready` hanya boleh diberikan setelah staging validation gate dan release gate punya evidence.

## Production Phases

### Phase 0 - Baseline Reconciliation
- Selaraskan semua dokumen, checklist, audit, dan AGENTS agar tidak ada klaim lama yang bertentangan dengan kode saat ini.
- Tandai jelas mana yang sudah code-level done, mana yang perlu runtime validation, dan mana yang belum diimplementasikan.
- Exit criteria: future agent tidak salah mengira prototype baseline sudah production-ready.

### Phase 1 - Production Guardrails
- Pertahankan validasi `APP_ENV=staging|production` yang menolak default insecure.
- Tambahkan production fail-fast untuk jalur kritikal: YOLO model/dependency, database, broker, WhatsApp config, storage path, dan required env.
- Matikan atau lock demo bootstrap path untuk staging/production; seed demo tidak boleh aktif di production.
- Pastikan cookie/session, CORS, JWT secret, worker key, DB URL, MQTT credential, WhatsApp token, dan RTSP credential tidak memakai placeholder.
- Exit criteria: production service tidak bisa start dengan config demo atau fallback kritikal yang menyembunyikan kegagalan.

### Phase 2 - Real YOLO And Vision Runtime
- Jalankan smoke test `ultralytics`, `torch`, dan `best.pt.zip` sampai model benar-benar load.
- Validasi class mapping model produksi ke person/helmet/vest/no_helmet/no_vest dengan frame uji nyata.
- Pastikan fallback no-op hanya dev/test; production harus fail fast atau mark worker unhealthy jika inference tidak tersedia.
- Simpan snapshot bukti dari frame yang sudah lolos stabilizer, bukan frame acak.
- Exit criteria: worker menghasilkan detection/violation nyata dari CCTV/video test dengan model produksi.

### Phase 3 - Real RTSP, Stream, And Worker Hardening
- Pertahankan camera test endpoint sebagai RTSP probe/frame capture nyata dengan timeout dan security log; validasi terhadap CCTV production.
- Tambahkan reconnect/backoff, failure counters, graceful shutdown, dan health state untuk worker.
- Pastikan MJPEG relay bisa melayani dashboard tanpa membocorkan credential dan punya behavior jelas saat frame stale/offline.
- Tambahkan snapshot retention/storage policy agar disk tidak tumbuh tanpa batas.
- Exit criteria: stream CCTV nyata stabil di dashboard dan worker tetap robust saat kamera putus/timeout/frame kosong.

### Phase 4 - Device, Alarm, And Maintenance Automation
- Pertahankan stale-device sweep otomatis via worker maintenance loop; validasi worker health agar automation benar-benar berjalan di production.
- Validasi MQTT publish ke broker nyata dan ESP32 subscriber hingga speaker PAM berbunyi.
- Tambahkan broker lifecycle logging, publish failure logging, alarm auto-off/state normalization, dan reconnect behavior.
- Validasi heartbeat online/offline/recovery dengan device nyata.
- Exit criteria: device lifecycle dan alarm fisik berjalan otomatis tanpa intervensi admin rutin.

### Phase 5 - GOWA / WhatsApp Delivery Production Flow
- Gunakan GOWA/`go-whatsapp-web-multidevice` sebagai provider WhatsApp production.
- Ambil detail dari server GOWA yang sudah dibuat dan dokumentasi root `document_text.txt`, lalu finalisasi kontrak REST sesuai VPS/API production.
- Validasi endpoint, auth token, payload field, format nomor, media/snapshot delivery, response id/status, timeout, dan failure response.
- Pertahankan retry/backoff/dead-letter untuk notification delivery dan lengkapi idempotency key sesuai kontrak provider.
- Pastikan media/snapshot bisa diakses provider dengan aman atau dikirim sesuai kontrak provider.
- Tambahkan reconciliation/status update agar operator tahu sent/failed/retryable/permanent failure.
- Exit criteria: pelanggaran terkonfirmasi mengirim WhatsApp nyata atau tercatat dalam retry/dead-letter yang bisa ditindaklanjuti.

### Phase 6 - Product Operations Completeness
- Lengkapi user admin lifecycle: create/update/deactivate, role change, sector assignment.
- Lengkapi violation follow-up/ack workflow untuk PIC/admin/auditor sesuai RBAC.
- Pastikan analytics dashboard memakai data operasional nyata dan tidak bergantung pada dummy runtime.
- Tambahkan frontend error/loading/empty states production untuk API failure, stream unavailable, dan unauthorized state.
- Exit criteria: operator bisa menjalankan sistem harian tanpa edit DB/source manual.

### Phase 7 - Deploy Surface, CI, And Observability
- Tambahkan Dockerfile/runtime packaging untuk backend API, worker, dan frontend.
- Tambahkan compose/service manifest production-like untuk API, worker, frontend, DB/broker dependency, env, volume snapshot, dan healthcheck.
- Tambahkan CI untuk backend tests, frontend typecheck/build, dan minimal smoke checks.
- Tambahkan metrics/health/logging strategy untuk API, worker, stream failures, MQTT failures, heartbeat timeout, notification delivery, DB, and storage.
- Tambahkan backup/restore dan rollback docs yang sesuai artifact deploy nyata.
- Exit criteria: repo punya deploy surface reproducible dan operator bisa mendeteksi/mendiagnosis failure utama.

### Phase 8 - Staging Validation Gate
- Jalankan backend automated verification dan frontend typecheck/build di environment clean.
- Jalankan migration/seed production-mode tanpa demo seed.
- Validasi RBAC, relay secrecy, camera RTSP, YOLO detection, confirmed violation, MQTT alarm, heartbeat lifecycle, WhatsApp delivery, scheduler, and rollback drill.
- Catat evidence, env, device, model hash/path, broker/provider endpoint, dan hasil uji.
- Exit criteria: status boleh naik ke `staging-ready` jika semua jalur utama lulus dengan evidence.

### Phase 9 - Production Release Gate
- Freeze env contract, deployment procedure, migration plan, backup/restore, rollback, and monitoring/alert routing.
- Rotasi semua secret dari demo/dev; pastikan tidak ada credential di repo/docs/chat.
- Lakukan go/no-go review dengan residual risk yang eksplisit.
- Production-ready hanya boleh diklaim jika Phase 8 lulus dan blocker Phase 9 ditutup.
- Exit criteria: sistem bisa disebut `production-ready` berbasis bukti, bukan asumsi.

## Immediate Order
1. Phase 0 - Baseline Reconciliation
2. Phase 1 - Production Guardrails
3. Phase 2 - Real YOLO And Vision Runtime
4. Phase 3 - Real RTSP, Stream, And Worker Hardening
5. Phase 4 - Device, Alarm, And Maintenance Automation
6. Phase 5 - GOWA / WhatsApp Delivery Production Flow
7. Phase 6 - Product Operations Completeness
8. Phase 7 - Deploy Surface, CI, And Observability
9. Phase 8 - Staging Validation Gate
10. Phase 9 - Production Release Gate

## Required Specs
<!-- SPECS_START -->
- Dashboard-RBAC
- Data-Model
- IoT-Alarm
- Network-Security
- System-Architecture
- Vision-Pipeline
<!-- SPECS_END -->
