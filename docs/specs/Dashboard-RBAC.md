# Spec: Dashboard-RBAC

Scope: repo

# Dashboard RBAC Spec

## Tujuan
Mendefinisikan fitur dashboard web, pembagian role, dan kontrol akses kamera/sektor untuk sistem monitoring APD.

## Platform Dashboard
- Dashboard utama berupa web app responsif.
- Harus dapat dibuka dari desktop dan Android browser.
- Jika diperlukan, web app dapat dibungkus menjadi aplikasi Android menggunakan Capacitor.
- Electron/Windows app tidak menjadi prioritas awal kecuali diminta dosen.

## Role User
### Superuser
- Akses penuh ke seluruh sistem.
- Kelola user, role, node, kamera, alarm device, konfigurasi, dan log.

### Admin/Developer
- Kelola konfigurasi teknis.
- Test koneksi kamera.
- Test alarm ESP32.
- Lihat semua sektor dan log.

### PIC
- Melihat sektor yang ditugaskan.
- Melihat live stream sektor sendiri.
- Melihat pelanggaran sektor sendiri.
- Menerima notifikasi WhatsApp untuk pelanggaran sektor yang ditugaskan.
- Acknowledge atau memberi status tindak lanjut pelanggaran jika fitur disediakan.

### Auditor
- Read-only.
- Melihat histori, snapshot, laporan, dan stream sesuai izin.
- Dapat menerima notifikasi WhatsApp jika memang ditetapkan sebagai penerima laporan/pelanggaran.
- Tidak boleh mengubah konfigurasi.

## Halaman Dashboard
- Ringkasan status sektor.
- Live camera card.
- Detection view dengan bounding box.
- Total pelanggaran hari ini.
- Status alarm.
- Status camera online/offline.
- Status ESP32 online/offline.
- Event terbaru.
- Ringkasan notifikasi terkirim/gagal.
- Kartu analitik sektor paling sering melanggar.
- Grafik tren pelanggaran per hari, minggu, atau bulan.
- Analitik jenis pelanggaran paling dominan.

## Halaman Node/Sektor
- Tambah/edit sektor.
- Assign camera ke sektor.
- Assign ESP32 alarm ke sektor.
- Aktif/nonaktif sektor.
- Lihat status node.

## Halaman Kamera
- Tambah/edit CCTV IP Camera.
- Input RTSP URL dan credential.
- Test koneksi kamera.
- Lihat status online/offline.
- Pilih mode live/detection view.

## Halaman Alarm Device
- Daftar ESP32 alarm.
- Pairing device ke sektor.
- Test bunyi speaker.
- Lihat heartbeat dan last_seen.
- Aktif/nonaktif device.

## Halaman Pelanggaran
- Tabel histori pelanggaran.
- Filter tanggal, sektor, jenis pelanggaran, status tindak lanjut.
- Snapshot bukti.
- Confidence score.
- Status alarm/notifikasi.
- Caption notifikasi yang dikirim ke WhatsApp.
- Nomor penerima dan status pengiriman WhatsApp.

## Halaman Analitik
- Ranking sektor dengan pelanggaran terbanyak.
- Tren pelanggaran berdasarkan waktu.
- Breakdown pelanggaran per jenis APD.
- Distribusi pelanggaran per sektor.
- Rasio alarm aktif vs pelanggaran terdeteksi.
- Rekap notifikasi WhatsApp berhasil/gagal.

## Halaman Log Keamanan
- Login log.
- Device auth log.
- MQTT connect/disconnect.
- RTSP test log.
- Perubahan konfigurasi.

## Hak Akses Kamera
- Frontend meminta daftar kamera yang boleh dilihat user.
- Backend memfilter berdasarkan role dan mapping user-sector.
- Browser tidak menerima RTSP URL asli.
- Browser hanya menerima endpoint stream relay yang sudah diautorisasi.

## Prinsip UX
- Dashboard harus sederhana untuk demo PBL.
- Fokus utama: live camera, status APD, pelanggaran, dan alarm.
- Form tambah node harus jelas agar penambahan perangkat tidak perlu edit server.
- Analitik harus membaca data histori; dashboard tidak berhenti di live detection saja.
