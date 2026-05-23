# Spec: Vision-Pipeline

Scope: repo

# Vision Pipeline Spec

## Tujuan
Mendefinisikan alur pengolahan citra dari CCTV IP Camera menuju YOLOv8, penyimpanan event, dan tampilan live stream pada dashboard.

## Sumber Video
- Kamera menggunakan CCTV IP Camera, bukan ESP32-CAM dan bukan kamera HP.
- Stream utama diakses server melalui RTSP.
- Format umum RTSP: `rtsp://username:password@ip-camera:554/path`.
- Credential kamera disimpan di backend/database dan tidak boleh diekspos langsung ke browser.

## Pembagian Jalur Video
Satu sumber RTSP digunakan untuk dua kebutuhan:
- Detection pipeline untuk YOLOv8.
- Live monitoring untuk dashboard.

```text
CCTV RTSP
  -> Video Service
     -> YOLOv8 Detection Worker
     -> Stream Relay Dashboard
```

## Detection Worker
- Worker berjalan terpisah dari request dashboard agar proses deteksi tidak membebani API utama.
- Worker membaca daftar kamera aktif dari database.
- Worker membuka stream RTSP menggunakan OpenCV atau FFmpeg.
- Worker mengambil frame berkala sesuai konfigurasi FPS deteksi.
- Worker menjalankan YOLOv8 untuk mendeteksi person, helmet, safety vest, no helmet, atau no vest sesuai model yang tersedia.
- Worker menentukan status APD berdasarkan hasil deteksi.
- File backend YOLO lama dari anggota tim dapat dipakai sebagai referensi logika awal, tetapi worker final harus diimplementasikan ulang agar sesuai arsitektur repo ini.

## Live Stream Dashboard
- Browser tidak langsung membuka RTSP CCTV.
- Server menyediakan stream relay untuk dashboard.
- Baseline repo saat ini memakai MJPEG karena sederhana dan sudah minimum working.
- Untuk production, MJPEG hanya boleh dipakai jika frame freshness, access control, resource usage, dan process sharing tervalidasi; HLS/WebRTC dapat dipilih jika kebutuhan operasional menuntut.

## Mode Tampilan Kamera
- Live View: menampilkan video asli dari CCTV.
- Detection View: menampilkan frame/video dengan bounding box dan label YOLOv8.

## Event Deteksi
Setiap hasil deteksi penting harus mencatat:
- id_detection
- id_node/sector
- id_camera
- waktu
- status APD
- jenis pelanggaran jika ada
- confidence score
- path snapshot
- status alarm

## Aturan Pelanggaran
- APD lengkap: status aman.
- Tidak memakai helm: pelanggaran helm.
- Tidak memakai rompi: pelanggaran rompi.
- Tidak memakai helm dan rompi: pelanggaran berat.

## Optimasi Runtime
- Tidak semua frame harus disimpan.
- Snapshot disimpan hanya saat pelanggaran atau interval tertentu.
- Tambahkan cooldown alarm agar speaker tidak terus-menerus aktif pada frame berulang.
- Gunakan threshold confidence yang dapat diatur dari dashboard/admin config.

## Anti False Alarm
- Jangan memicu alarm/notifikasi dari satu frame saja; gunakan konfirmasi pelanggaran beberapa frame berturut-turut.
- Gunakan reset aman beberapa frame sebelum status kembali normal agar hasil tidak berkedip antara aman dan pelanggaran.
- Abaikan person detection yang terlalu kecil/jauh untuk dinilai kepatuhan APD jika bounding box belum cukup representatif.
- Cocokkan helmet/vest ke person yang benar dengan aturan overlap/region yang konsisten; jangan hanya berdasarkan keberadaan objek APD di frame global.
- Pisahkan threshold untuk person model dan PPE model; hindari threshold terlalu rendah yang memicu deteksi liar.
- Simpan snapshot bukti dari frame yang sudah lolos konfirmasi, bukan frame pertama yang mencurigakan.
- Tambahkan cooldown alarm/notifikasi agar satu kejadian tidak mengirim spam berulang.
- Siapkan skenario uji khusus untuk occlusion, blur, backlight, pekerja parsial, dan APD tertutup objek lain.
