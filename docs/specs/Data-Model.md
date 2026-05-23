# Spec: Data-Model

Scope: repo

# Data Model Spec

## Tujuan
Mendefinisikan struktur data utama agar sistem dapat dimulai dari 1 node dan berkembang menjadi multi node tanpa perubahan kode server.

## Database
- Baseline repo ini memakai PostgreSQL melalui psycopg, Alembic, dan Docker Compose/Neon runtime.
- SQLite tidak lagi menjadi baseline aktif repo; jika dipakai untuk eksperimen lokal, perlakukan sebagai dev-only dan jangan ubah asumsi model/migration utama.
- Struktur tabel harus mendukung multi sektor, multi kamera, multi alarm, multi user, dan role access.

## Tabel Utama
### users
Menyimpan akun dashboard.
Field utama:
- id
- name
- username
- password_hash
- role
- status
- created_at

### sectors
Menyimpan sektor/node monitoring.
Field utama:
- id
- name
- location
- pic_name
- pic_phone
- status
- created_at

### user_sectors
Mapping user ke sektor yang boleh diakses.
Field utama:
- id
- user_id
- sector_id

### cameras
Menyimpan konfigurasi CCTV IP Camera.
Field utama:
- id
- sector_id
- name
- ip_address
- rtsp_url
- username
- password_secret
- status
- last_seen
- created_at

### alarm_devices
Menyimpan data ESP32 alarm.
Field utama:
- id
- sector_id
- device_uid
- name
- mqtt_topic_cmd
- mqtt_topic_status
- credential_hash
- status
- last_seen
- created_at

### detections
Menyimpan hasil deteksi YOLOv8.
Field utama:
- id
- sector_id
- camera_id
- detected_at
- person_count
- helmet_detected
- vest_detected
- status_apd
- confidence
- snapshot_path

### violations
Menyimpan data pelanggaran.
Field utama:
- id
- detection_id
- sector_id
- violation_type
- severity
- caption_text
- status_followup
- created_at

### notifications
Menyimpan riwayat notifikasi WhatsApp atau kanal lain.
Field utama:
- id
- violation_id
- sector_id
- recipient_name
- recipient_role
- recipient_phone
- channel
- message_caption
- media_path
- delivery_status
- provider_message_id
- sent_at

### alarm_logs
Menyimpan riwayat alarm.
Field utama:
- id
- sector_id
- alarm_device_id
- violation_id
- state
- start_time
- end_time
- duration_ms

### security_logs
Menyimpan log keamanan.
Field utama:
- id
- actor_type
- actor_id
- event_type
- description
- ip_address
- status
- created_at

### system_settings
Menyimpan konfigurasi runtime.
Field utama:
- key
- value
- updated_at

### analytics_daily
Opsional untuk agregasi dashboard jika query histori mulai berat.
Field utama:
- id
- sector_id
- date
- total_violations
- no_helmet_count
- no_vest_count
- severe_count
- notifications_sent

## Relasi Utama
- sectors memiliki banyak cameras.
- sectors memiliki banyak alarm_devices.
- sectors memiliki banyak detections.
- detections dapat memiliki satu violation.
- violations dapat memicu alarm_logs.
- violations dapat memiliki banyak notifications.
- users terhubung ke sectors melalui user_sectors.

## Prinsip Data
- Tidak ada konfigurasi kamera/alarm yang hardcoded.
- Semua node aktif dibaca dari database.
- Status online/offline ditentukan dari last_seen atau hasil koneksi terakhir.
- Snapshot disimpan sebagai file path, bukan blob database; production harus menambahkan storage path, retention, backup, dan access-control policy yang jelas.
- Nomor PIC/auditor untuk notifikasi harus tersimpan per sektor atau per penerima yang ditetapkan.
