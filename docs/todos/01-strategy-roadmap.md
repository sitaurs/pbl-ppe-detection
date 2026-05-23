# Strategy dan Roadmap Implementasi

## Strategy Phase
Strateginya adalah membangun sistem secara bertahap dari fondasi paling aman menuju integrasi hardware. Urutan ini dipilih karena sistem memiliki beberapa bagian yang saling bergantung: data model menentukan konfigurasi node, backend membaca config, worker memakai config kamera, MQTT memakai config alarm, dashboard memakai API/backend, dan notifikasi/analitik bergantung pada event pelanggaran yang sudah valid.

Pendekatan utama:
- Mulai dari kontrak arsitektur dan struktur repo supaya tidak mengulang kesalahan legacy script yang hardcoded.
- Bangun data model dan API minimal sebelum vision worker agar kamera/sektor/alarm bisa dikonfigurasi dari DB.
- Pisahkan worker deteksi dari dashboard/API agar stream dan request UI tidak terganggu proses YOLO.
- Terapkan anti false alarm sejak desain event, bukan setelah alarm berbunyi.
- Integrasikan ESP32/MQTT setelah event pelanggaran sudah terkonfirmasi.
- Dashboard dan UI/UX dibuat mengikuti role dan page map yang jelas.
- Testing dilakukan bertahap: logic, integrasi, hardware, manual UAT, security, performance, dan regression.

## Phase 0 - Baseline Repo dan Keputusan Teknis

### Purpose
Menyiapkan fondasi repo sebelum implementasi agar semua developer paham struktur, command, dependency, dan batasan sistem.

### Rationale
Repo saat ini masih planning/prototype, belum punya manifest dependency, test config, README, atau struktur app. Fase ini mencegah implementasi acak dan hardcoded.

### Tasks
- Tentukan stack final backend, frontend, database, dan tooling berdasarkan kebutuhan prototype.
- Buat struktur folder backend, worker, frontend, firmware, docs, dan scripts bila sudah diputuskan.
- Buat `.env.example` tanpa secret asli.
- Dokumentasikan command setup/dev/run/test yang benar setelah manifest executable dibuat.
- Update `AGENTS.md` setelah command benar-benar ada.
- Tandai `ServiceAPDBackend.py` dan `ServiceAPDBackend (1).py` sebagai reference/legacy, bukan entrypoint final.

### Related Files/Areas
- `AGENTS.md`
- `docs/plans/PBL-Prototype.md`
- `docs/specs/*`
- `ServiceAPDBackend.py`
- `ServiceAPDBackend (1).py`
- `README.md` baru
- `.env.example` baru

### Validation
- Struktur repo bisa dijelaskan dari README.
- Tidak ada secret asli di file contoh env.
- Command yang ditulis di docs benar-benar bisa dijalankan dari manifest/config yang ada.

### Deliverables
- Struktur repo awal.
- README awal.
- `.env.example`.
- Daftar command resmi.
- Catatan legacy/reference YOLO.

### Exit Criteria
- Developer baru bisa tahu folder mana untuk backend, worker, frontend, firmware, dan docs.
- Tidak ada command fiktif di dokumentasi.

## Phase 1 - Data Model dan Database Foundation

### Purpose
Membuat schema data yang mendukung multi-sector dari awal meskipun prototype hanya 1 sektor.

### Rationale
Semua konfigurasi final harus DB-driven: sector, camera, alarm device, user, role, PIC, RTSP, MQTT topic, event, notification, dan logs.

### Tasks
- Implement table sesuai `docs/specs/Data-Model.md`.
- Buat migration/schema untuk `users`, `sectors`, `user_sectors`, `cameras`, `alarm_devices`, `detections`, `violations`, `notifications`, `alarm_logs`, `security_logs`, `system_settings`.
- Simpan credential rahasia sebagai secret/hash, bukan plain text bila memungkinkan.
- Buat seed data minimal: superuser/admin, 1 sektor prototype, 1 camera config placeholder, 1 alarm device placeholder.
- Pastikan `pic_name` dan `pic_phone` tersedia untuk WhatsApp notification.
- Tambahkan index untuk query event berdasarkan waktu, sector, camera, dan violation type.

### Related Files/Areas
- Database schema/migrations baru.
- Seed data baru.
- `docs/specs/Data-Model.md`.

### Validation
- Migration bisa dijalankan dari database kosong.
- Seed menghasilkan 1 sektor prototype yang bisa dipakai API/worker.
- Relasi user-sector membatasi PIC ke sektor assigned.

### Deliverables
- Schema/migration.
- Seed minimal.
- Dokumentasi field penting.

### Exit Criteria
- Tidak ada konfigurasi sektor/camera/alarm yang harus hardcoded di source.

## Phase 2 - Backend API, Auth, RBAC, dan Security Logs

### Purpose
Menyediakan API pusat untuk dashboard, worker, config, logs, dan integrasi.

### Rationale
Backend menjadi boundary keamanan: menyimpan RTSP credential, filter role, menerima event worker, publish alarm, dan menyediakan data dashboard tanpa expose secret.

### Tasks
- Implement login/session/token sesuai stack yang dipilih.
- Implement role `superuser`, `admin/developer`, `pic`, dan `auditor`.
- Implement middleware/guard RBAC.
- Implement API sector/node CRUD untuk superuser/admin.
- Implement API camera CRUD dan test connection tanpa expose RTSP URL ke frontend non-admin.
- Implement API alarm device CRUD, pairing, status, test speaker.
- Implement API violations, detections, notifications, alarm logs, security logs.
- Implement security logging untuk login failure, device auth failure, unknown device, stream test failure, config changes, role access denial.
- Pastikan PIC hanya bisa melihat sector yang ada di `user_sectors`.

### Related Files/Areas
- Backend API.
- Auth/RBAC modules.
- Security logs.
- `docs/specs/Dashboard-RBAC.md`.
- `docs/specs/Network-Security.md`.

### Validation
- Superuser/admin bisa mengelola semua sektor.
- PIC hanya melihat sektor assigned.
- Auditor read-only.
- Raw RTSP credential tidak muncul di response untuk browser.
- Security log tercatat untuk event penting.

### Deliverables
- API backend awal.
- Auth/RBAC.
- Security logging.
- API docs atau OpenAPI bila framework mendukung.

### Exit Criteria
- Dashboard dan worker bisa memakai API/config tanpa hardcoded sector/camera/alarm.

## Phase 3 - Vision Pipeline dan Anti False Alarm

### Purpose
Membangun detection worker YOLOv8 yang stabil dan tidak memicu alarm palsu dari satu frame.

### Rationale
Legacy script kadang mendeteksi lengkap/tidak lengkap secara fluktuatif. Spec mengharuskan temporal confirmation, cooldown, dan matching PPE ke person yang benar.

### Tasks
- Buat worker terpisah dari backend request server.
- Worker membaca active camera config dari DB/API.
- Buka RTSP CCTV via OpenCV/FFmpeg dengan reconnect handling.
- Load YOLOv8 model final dan person model bila dibutuhkan.
- Terapkan class mapping APD: helmet, no_helmet, vest, no_vest sesuai model final.
- Terapkan threshold terpisah untuk person dan PPE.
- Abaikan person detection yang terlalu kecil/jauh.
- Match PPE ke person berdasarkan overlap/region, bukan global frame presence.
- Terapkan temporal confirmation: beberapa frame violation berturut-turut sebelum confirmed violation.
- Terapkan safe-frame hysteresis: beberapa frame aman berturut-turut sebelum status normal.
- Terapkan cooldown alarm/notification agar tidak spam.
- Simpan snapshot hanya setelah event confirmed.
- Kirim event detection/violation confirmed ke backend.
- Buat mode fallback CPU bila GPU tidak tersedia, jika performa masih cukup untuk prototype.

### Related Files/Areas
- Detection worker baru.
- Model YOLOv8 artefact path.
- Backend event ingestion API.
- `docs/specs/Vision-Pipeline.md`.
- `ServiceAPDBackend (1).py` sebagai reference logic/class mapping, bukan source final.

### Validation
- Video test dengan kondisi lengkap APD tidak memicu violation.
- Video test no helmet/no vest memicu violation setelah frame confirmation.
- Occlusion/blur/backlight/partial worker tidak langsung memicu alarm dari 1 frame.
- Snapshot hanya muncul untuk confirmed event.
- Cooldown mencegah alarm/WhatsApp berulang terlalu cepat.

### Deliverables
- Detection worker.
- Anti false alarm configuration.
- Sample test clips/manual scenarios.
- Event ingestion ke backend.

### Exit Criteria
- Worker bisa membaca kamera aktif dari DB/API dan menghasilkan event confirmed tanpa hardcoded `camera_1` atau `sector_1`.

## Phase 4 - Stream Relay Live View dan Detection View

### Purpose
Menyediakan live monitoring di dashboard tanpa expose RTSP URL/credential ke browser.

### Rationale
Spec meminta server-side stream relay. Prototype recommendation adalah MJPEG; HLS/WebRTC baru hardening nanti.

### Tasks
- Implement endpoint relay MJPEG untuk live view berdasarkan camera ID/sector ID authorized.
- Implement detection view dengan frame annotated/bounding box bila worker menyediakan frame annotated.
- Pastikan backend melakukan authorization sebelum membuka stream.
- Jangan kirim raw RTSP URL ke frontend.
- Tambahkan status camera online/offline dan stream test.
- Tambahkan reconnect/backoff saat RTSP putus.

### Related Files/Areas
- Backend stream relay.
- Worker annotated frame output.
- Dashboard live/detection view.
- `docs/specs/Vision-Pipeline.md`.
- `docs/specs/Network-Security.md`.

### Validation
- Dashboard menampilkan live stream authorized.
- PIC tidak bisa membuka stream sektor yang tidak assigned.
- Browser network tab tidak mengandung RTSP URL/credential.
- Stream reconnect setelah CCTV/server network interruption ringan.

### Deliverables
- MJPEG live relay.
- Detection/annotated relay.
- Stream status/test endpoint.

### Exit Criteria
- Live view dan detection view bisa diakses dari dashboard sesuai role tanpa credential leak.

## Phase 5 - MQTT Alarm dan ESP32 Firmware

### Purpose
Menghubungkan confirmed violation ke alarm fisik per sektor melalui MQTT dan ESP32 Dev.

### Rationale
ESP32 adalah alarm controller, bukan camera node. Alarm harus per sektor dan topic harus berasal dari database.

### Tasks
- Siapkan MQTT broker lokal/TLS bila feasible.
- Implement MQTT publisher di backend/service untuk command alarm.
- Implement MQTT subscriber/status handling untuk alarm status dan heartbeat.
- Implement firmware ESP32: Wi-Fi connect, MQTT auth, subscribe command topic, publish status, publish heartbeat.
- Implement command payload `on/off` dengan `event`, `sector_id`, `duration_ms`, `timestamp`.
- Implement pairing device UID ke sector dari dashboard.
- Implement test speaker dari dashboard.
- Pastikan wiring aman: ESP32 GPIO PWM/audio ke PAM input, common ground, 5V ke PAM, speaker ke PAM output, tidak speaker langsung ke ESP32.

### Related Files/Areas
- Backend MQTT integration.
- ESP32 firmware source.
- Alarm device dashboard page.
- `docs/specs/IoT-Alarm.md`.
- `docs/specs/Network-Security.md`.

### Validation
- ESP32 heartbeat memperbarui `last_seen`.
- Unknown/wrong credential device ditolak dan tercatat di security log.
- Confirmed violation sektor A hanya publish ke topic sektor A.
- Test speaker dashboard membunyikan alarm sesuai durasi.
- Jika ESP32 offline, dashboard menampilkan offline dan event tetap tercatat.

### Deliverables
- MQTT integration.
- ESP32 firmware.
- Pairing/test speaker UI/API.
- Wiring documentation.

### Exit Criteria
- Alarm fisik berbunyi hanya untuk confirmed violation sektor terkait dan statusnya tercatat.

## Phase 6 - WhatsApp Notification dan Media Evidence

### Purpose
Mengirim notifikasi pelanggaran ke kontak PIC/responsible sector dengan snapshot atau snippet dan caption.

### Rationale
Dokumen/spec meminta alur notifikasi WhatsApp untuk responsible contact. Provider sekarang diarahkan ke GOWA/go-whatsapp-web-multidevice, tetapi kontrak production endpoint/token/payload/media masih perlu dicatat dan divalidasi.

### Tasks
- Finalisasi kontrak GOWA: endpoint, auth token, payload field, format nomor, media/snapshot, response id/status, timeout, dan failure response.
- Buat caption template berisi sektor, waktu, jenis pelanggaran, status APD, dan instruksi tindak lanjut.
- Gunakan `pic_phone`/responsible contact dari sector DB.
- Kirim snapshot confirmed event sebagai media jika provider mendukung.
- Simpan delivery status, provider message ID, media path, dan sent time di `notifications`.
- Terapkan cooldown/dedup agar PIC tidak spam.
- Implement retry terbatas untuk gagal kirim.

### Related Files/Areas
- Notification service.
- Violations flow.
- `notifications` table.
- Dashboard notifications summary.
- `docs/specs/System-Architecture.md`.
- `docs/specs/Data-Model.md`.

### Validation
- Confirmed violation membuat notification record.
- Nomor tujuan berasal dari DB sektor, bukan hardcoded.
- Gagal kirim tercatat sebagai failed, bukan hilang diam-diam.
- Snapshot path valid dan tidak menyimpan blob besar di DB.

### Deliverables
- WhatsApp adapter/service.
- Caption template.
- Notification logging.

### Exit Criteria
- PIC menerima notifikasi atau status gagal terlihat di dashboard/log.

## Phase 7 - Dashboard UI, RBAC, dan UX Handoff

### Purpose
Membangun dashboard responsive dan menyediakan peta halaman/wireframe untuk desain UI/UX.

### Rationale
Dashboard adalah interface utama untuk monitoring, konfigurasi node, live view, violations, analytics, logs, dan handoff demo PBL.

### Tasks
- Implement layout responsive desktop dan browser Android.
- Implement sidebar/topbar navigation sesuai role.
- Implement page Dashboard Summary.
- Implement page Node/Sector Management.
- Implement page Camera Management.
- Implement page Alarm Device Management.
- Implement page Pelanggaran/Violations.
- Implement page Analitik.
- Implement page Log Keamanan.
- Implement login/logout dan role-aware route guard.
- Pastikan frontend tidak menampilkan RTSP credential untuk non-admin dan tidak menerima raw RTSP URL.

### Related Files/Areas
- Frontend app.
- Backend dashboard API.
- `docs/specs/Dashboard-RBAC.md`.

### Validation
- Semua halaman utama dapat dibuka sesuai role.
- PIC hanya melihat assigned sector.
- Auditor tidak bisa mengubah data.
- Mobile browser tetap usable untuk monitoring dan acknowledge/follow-up.
- UI menampilkan empty/error/loading states.

### Deliverables
- Frontend dashboard.
- Page map dan wireframe.
- Role-based navigation.

### Exit Criteria
- User dapat demo alur: login, lihat live view, lihat detection, lihat violation, test alarm, lihat analytics/logs sesuai role.

## Phase 8 - Analytics dan Reporting

### Purpose
Menyediakan insight operasional, bukan hanya live detection.

### Rationale
Spec dashboard meminta ranking sektor, trend, breakdown jenis pelanggaran, distribusi, alarm ratio, dan notification success/failure.

### Tasks
- Implement aggregation query untuk total violation, trend harian/mingguan, ranking sektor, violation type breakdown.
- Implement alarm-vs-violation ratio.
- Implement notification success/failure summary.
- Pertimbangkan `analytics_daily` bila query event mentah terlalu berat.
- Buat filter by date range, sector, violation type, status follow-up.
- Export sederhana bila dibutuhkan untuk laporan PBL.

### Related Files/Areas
- Backend analytics API.
- Dashboard analytics page.
- `detections`, `violations`, `notifications`, `alarm_logs`, `analytics_daily`.
- `docs/specs/Dashboard-RBAC.md`.

### Validation
- Data chart sama dengan jumlah record event.
- Filter role tetap berlaku.
- Query masih responsif untuk data demo.

### Deliverables
- Analytics API.
- Charts/cards dashboard.
- Optional daily aggregation.

### Exit Criteria
- Dashboard bisa menjawab sektor mana paling sering melanggar, tren waktu, jenis pelanggaran dominan, dan status notifikasi/alarm.

## Phase 9 - End-to-End Integration dan UAT Demo

### Purpose
Memastikan seluruh flow dari CCTV sampai dashboard, alarm, WhatsApp, dan analytics berjalan sebagai satu sistem.

### Rationale
Risiko terbesar prototype ada di integrasi hardware, stream, model, MQTT, RBAC, dan false alarm.

### Tasks
- Jalankan full flow dengan 1 sektor prototype.
- Test scenario APD lengkap.
- Test scenario no helmet.
- Test scenario no vest.
- Test scenario missing both.
- Test camera disconnect/reconnect.
- Test ESP32 offline/online.
- Test MQTT credential salah/unknown device.
- Test PIC role dan auditor role.
- Test WhatsApp success/failure path.
- Test analytics setelah beberapa event.

### Related Files/Areas
- Semua backend/frontend/worker/firmware.
- UAT checklist.
- Demo script.

### Validation
- UAT checklist ditandai pass/fail dengan bukti screenshot/log.
- False alarm threshold/cooldown disesuaikan dari hasil demo lapangan.
- Tidak ada secret muncul di UI/browser response.

### Deliverables
- UAT checklist.
- Demo script.
- Bug list prioritas.
- Tuning parameter detection.

### Exit Criteria
- Prototype siap dipresentasikan dengan alur demo yang repeatable.

## Phase 10 - Deploy, Rollback, dan Handoff

### Purpose
Menyiapkan sistem agar bisa dijalankan ulang dengan prosedur jelas, serta bisa dikembalikan jika deploy gagal.

### Rationale
Saat ini belum ada Docker/CI/deploy config. Deploy plan harus dibuat setelah stack executable tersedia.

### Tasks
- Tentukan target deploy lokal: laptop/server lokal/mini PC.
- Dokumentasikan urutan start service: database, MQTT broker, backend, worker, frontend, stream relay bila terpisah.
- Dokumentasikan env variable dan secret handling.
- Dokumentasikan backup database dan snapshot directory.
- Dokumentasikan rollback ke versi sebelumnya.
- Dokumentasikan post-deploy smoke test.
- Buat handoff docs untuk user/operator/PIC.

### Related Files/Areas
- README/deploy docs.
- Runtime scripts/service manager.
- Database backup.
- Snapshot/media directory.

### Validation
- Sistem bisa di-start dari mesin bersih sesuai docs setelah dependency dipasang.
- Rollback procedure diuji minimal sekali di environment non-production/demo.
- Operator bisa mengikuti handoff tanpa membaca source code.

### Deliverables
- Deploy runbook.
- Rollback runbook.
- Handoff docs.
- Backup/restore notes.

### Exit Criteria
- Prototype dapat dijalankan, diverifikasi, dan dipulihkan dengan prosedur tertulis.
