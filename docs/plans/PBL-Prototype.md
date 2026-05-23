---
plan name: PBL-Prototype
plan description: Prototype scalable monitoring APD
plan status: active
---

## Idea
Menyusun rencana implementasi proyek PBL monitoring kepatuhan APD yang dimulai dari prototype 1 node/sektor menggunakan CCTV IP Camera RTSP, YOLOv8 untuk deteksi APD, dashboard web responsif dengan role superuser/admin/PIC/auditor, ESP32 Dev sebagai node alarm sektoral melalui MQTT, serta desain database dan keamanan jaringan yang memungkinkan penambahan node baru dari dashboard tanpa mengubah kode server.

## Implementation
- Tetapkan arsitektur final prototype: 1 sektor/node berisi CCTV IP Camera, ESP32 alarm, metadata sektor, dan status operasional dengan desain scalable ke multi node.
- Rancang data model dan ERD untuk users, sectors, cameras, alarm_devices, detections, violations, alarm_logs, security_logs, user_sectors, dan system_settings.
- Bangun backend Python berbasis FastAPI untuk autentikasi, role access, CRUD sektor, CRUD kamera, CRUD alarm device, event deteksi, log keamanan, dan endpoint stream relay.
- Bangun detection worker Python terpisah yang membaca konfigurasi kamera aktif dari database, membuka RTSP CCTV, menjalankan YOLOv8, menyimpan snapshot/event, dan mengirim update realtime.
- Perlakukan `ServiceAPDBackend.py` atau varian file backend YOLO yang dibuat sebelumnya oleh anggota tim hanya sebagai referensi eksplorasi; implementasi final harus dibangun ulang dari nol mengikuti arsitektur plan ini.
- Bangun live stream service agar dashboard dapat menampilkan Live View dan Detection View tanpa mengekspos RTSP URL langsung ke browser.
- Integrasikan MQTT broker untuk komunikasi backend dengan ESP32 alarm, termasuk topic per sektor, command alarm on/off, heartbeat, dan status online/offline.
- Buat firmware ESP32 untuk koneksi Wi-Fi/AP lokal, autentikasi MQTT, subscribe command alarm, publish heartbeat, dan menghasilkan sinyal alarm ke PAM amplifier/speaker.
- Bangun dashboard web responsif untuk superuser/admin/PIC/auditor dengan halaman ringkasan, live camera, node/sektor, kamera, alarm device, pelanggaran, dan log keamanan.
- Terapkan keamanan jaringan dasar: login, RBAC, mapping user-sector, penyembunyian credential RTSP, MQTT credential/TLS bila memungkinkan, whitelist device, dan audit log.
- Lakukan pengujian end-to-end prototype: RTSP camera terbaca, YOLOv8 mendeteksi APD, dashboard menampilkan live/detection view, pelanggaran tersimpan, MQTT mengaktifkan ESP32 speaker, dan role access berjalan.
- Uji khusus false alarm dan stabilitas deteksi: objek jauh, pekerja bergerak cepat, occlusion, pencahayaan berubah, dan frame tunggal yang salah klasifikasi tidak boleh langsung memicu alarm/notifikasi.
- Siapkan dokumentasi PBL: arsitektur sistem, topologi jaringan, flowchart, ERD, pembagian mata kuliah pengolahan citra/keamanan jaringan/IoT WSN, skenario uji, dan rencana pengembangan multi node.

## Required Specs
<!-- SPECS_START -->
- Dashboard-RBAC
- Data-Model
- IoT-Alarm
- Network-Security
- System-Architecture
- Vision-Pipeline
<!-- SPECS_END -->
