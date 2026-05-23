# Spec: System-Architecture

Scope: repo

# System Architecture Spec

## Tujuan
Mendefinisikan arsitektur proyek PBL monitoring kepatuhan APD berbasis CCTV IP Camera, YOLOv8, dashboard web, ESP32 alarm, MQTT, dan keamanan jaringan.

## Konsep Utama
- Sistem dimulai dari baseline 1 node, tetapi harus scalable ke multi node tanpa mengubah kode server.
- Satu node didefinisikan sebagai satu sektor monitoring, bukan satu perangkat.
- Satu node/sektor dapat berisi satu CCTV IP Camera, satu ESP32 alarm, metadata sektor, PIC, dan status operasional.
- Penambahan node baru dilakukan dari dashboard admin melalui konfigurasi database.
- Server tidak boleh bergantung pada konfigurasi hardcoded seperti camera_1 atau sector_1 di source code.

## Komponen Sistem
- CCTV IP Camera sebagai sumber stream video RTSP.
- Server lokal sebagai pusat backend, detection worker, database, dan stream relay.
- YOLOv8 sebagai model deteksi APD.
- Dashboard web responsif sebagai monitoring dan administrasi.
- MQTT broker sebagai penghubung backend dengan ESP32 alarm.
- ESP32 Dev sebagai node alarm sektoral.
- PAM amplifier 5V dan speaker sebagai output alarm.
- Layanan notifikasi WhatsApp sebagai pengirim snapshot pelanggaran ke penanggung jawab sektor/proyek.
- MikroTik/switch/AP sebagai infrastruktur jaringan lokal.

## Topologi Baseline 1 Node
```text
CCTV IP Cam --Ethernet--> MikroTik/Switch <--Ethernet-- Server Lokal
ESP32 Alarm --Wi-Fi/AP--> MikroTik/Switch
```

## Topologi Pengembangan Multi Node
```text
CCTV IP Cam 1 --Ethernet--> Switch/MikroTik
CCTV IP Cam 2 --Ethernet--> Switch/MikroTik
ESP32 Alarm 1 --Wi-Fi/AP Zona--> Switch/MikroTik
ESP32 Alarm 2 --Wi-Fi/AP Zona--> Switch/MikroTik
Server Lokal --Ethernet--> Switch/MikroTik
```

## Alur End-to-End
1. Admin menambahkan sektor/node dari dashboard.
2. Admin mengisi konfigurasi CCTV IP Camera dan ESP32 alarm.
3. Detection worker membaca node aktif dari database.
4. Worker membuka stream RTSP dari CCTV.
5. YOLOv8 memproses frame dan menghasilkan status APD.
6. Backend menyimpan hasil deteksi dan snapshot ke database/storage.
7. Jika terjadi pelanggaran, backend mengirim perintah alarm melalui MQTT.
8. Backend mengirim notifikasi WhatsApp berisi snapshot pelanggaran dan caption ke PIC/penanggung jawab sektor yang terkait.
9. ESP32 menerima perintah dan membunyikan speaker melalui PAM amplifier.
10. Dashboard menerima update realtime dan menampilkan status sektor serta analitik pelanggaran.

## Prinsip Skalabilitas
- Semua konfigurasi perangkat disimpan di database.
- Worker melakukan refresh konfigurasi secara berkala atau melalui trigger reload.
- Setiap kamera dan alarm device memiliki identitas unik.
- Satu sektor dapat diaktifkan/dinonaktifkan tanpa mematikan server.
- Sistem dirancang agar penambahan kamera/ESP32 cukup melalui dashboard admin.

## Catatan Implementasi Ulang
- Script/backend YOLO yang sudah pernah dibuat anggota tim bukan sumber arsitektur final; gunakan hanya sebagai referensi eksperimen model dan integrasi awal.
- Implementasi production harus mengikuti pemisahan layanan repo ini: detection worker, backend/API, stream relay, MQTT alarm, dan dashboard.
