# Dashboard Page Map dan Wireframe UI/UX

Wireframe ini bukan desain visual final. Tujuannya memberi struktur informasi supaya UI/UX bisa dibuat rapi.

## Global Navigation
- Login
- Dashboard Summary
- Live Monitoring
- Node/Sector
- Camera
- Alarm Device
- Pelanggaran
- Analitik
- Log Keamanan
- User & Role Management
- Settings

## Role Visibility
- `superuser`: semua halaman, semua aksi.
- `admin/developer`: semua halaman teknis/config/test, kecuali aksi superuser khusus bila nanti dibedakan.
- `pic`: Dashboard Summary terbatas, Live Monitoring sektor assigned, Pelanggaran sektor assigned, follow-up/acknowledge, notifikasi terkait.
- `auditor`: read-only dashboard, pelanggaran, analitik, log yang diizinkan.

## Referensi Desain Kasar AI

Desain di ZIP adalah referensi kasar/moodboard, bukan desain final yang wajib diikuti 1:1. Karena dibuat dari AI dan beberapa batch terpisah, kemungkinan ada perbedaan style, spacing, warna, naming menu, dummy data, dan struktur komponen.

File referensi yang sudah diinventarisasi:

| File ZIP | Halaman/Artefak di Dalamnya | Catatan |
| --- | --- | --- |
| `stitch_ppe_monitoring_analytics_dashboard.zip` | `login_page`, `dashboard_summary`, `live_monitoring`, `daftar_pelanggaran`, `industrial_monitoring_system/DESIGN.md` | Batch awal untuk login, ringkasan, live/detection view, dan tabel pelanggaran. |
| `stitch_ppe_monitoring_analytics_dashboard (1).zip` | `node_sector_management`, `camera_management`, `alarm_device_management`, `analitik_terperinci`, `security_logs`, `industrial_monitoring_system/DESIGN.md` | Menutup gap halaman konfigurasi sektor/kamera/alarm, analitik detail, dan log keamanan. |
| `stitch_ppe_monitoring_analytics_dashboard (2).zip` | `user_role_management`, `violation_detail`, `system_settings`, `notification_logs`, `industrial_monitoring_system/DESIGN.md` | Menutup gap user/role, detail pelanggaran, settings, dan log WhatsApp/notifikasi. |

Status cakupan desain kasar:

| Kebutuhan Halaman Final | Referensi Desain yang Ada | Status |
| --- | --- | --- |
| Login | `login_page` | Ada rough design. |
| Dashboard Summary | `dashboard_summary` | Ada rough design. |
| Live Monitoring | `live_monitoring` | Ada rough design. |
| Node/Sector Management | `node_sector_management` | Ada rough design. |
| Camera Management | `camera_management` | Ada rough design. |
| Alarm Device Management | `alarm_device_management` | Ada rough design. |
| Pelanggaran List | `daftar_pelanggaran` | Ada rough design. |
| Violation Detail | `violation_detail` | Ada rough design. |
| Analitik | `analitik_terperinci` | Ada rough design. |
| Log Keamanan | `security_logs` | Ada rough design. |
| User & Role Management | `user_role_management` | Ada rough design. |
| Settings/System Config | `system_settings` | Ada rough design. |
| Notification/WhatsApp Log | `notification_logs` | Ada rough design, boleh jadi halaman sendiri atau bagian dari Pelanggaran/Analitik. |

Catatan konsolidasi UI/UX final:

- Gunakan desain ZIP sebagai arah visual kasar, bukan source of truth final.
- Satukan nama menu agar konsisten dengan spec: Dashboard, Live Monitoring, Node/Sector, Camera, Alarm Device, Pelanggaran, Analitik, Log Keamanan, User & Role, Settings.
- Satukan design system dari `industrial_monitoring_system/DESIGN.md`, terutama warna status, typography, spacing, border radius, table style, card style, dan status chip.
- Samakan layout global: sidebar, topbar, breadcrumb/title, filter area, content grid, modal/drawer, empty state, loading state, dan error state.
- Pastikan semua halaman punya versi responsive desktop dan browser Android.
- Jangan mengikuti dummy data AI jika bertentangan dengan spec; data final harus mengikuti DB model sektor, kamera, alarm, violations, notifications, logs, dan users.
- Pastikan desain tidak pernah menampilkan raw RTSP URL/credential CCTV untuk role non-admin.
- Pastikan action sensitif hanya muncul sesuai role, misalnya test stream/test speaker hanya untuk superuser/admin.
- PIC harus melihat data sektor assigned saja; auditor harus read-only.
- Notification logs boleh dibuat halaman terpisah jika dibutuhkan, tetapi minimal status WhatsApp success/failed harus terlihat dari halaman Pelanggaran atau Analitik.

## 1. Login

```text
+--------------------------------------------------+
|                 Sistem Monitoring APD            |
|--------------------------------------------------|
|  [Logo/Ilustrasi CCTV + Safety Helmet]           |
|                                                  |
|  Username                                        |
|  [____________________________________]          |
|  Password                                        |
|  [____________________________________]          |
|                                                  |
|  [ Masuk ]                                       |
|                                                  |
|  Status kecil: koneksi server / versi prototype  |
+--------------------------------------------------+
```

## 2. Dashboard Summary

```text
+--------------------------------------------------------------------------------+
| Topbar: Project APD | Search | Role | User | Logout                            |
| Sidebar: Dashboard, Live, Sector, Camera, Alarm, Pelanggaran, Analitik, Logs    |
|--------------------------------------------------------------------------------|
| Cards: [Total Sektor] [Kamera Online] [Alarm Online] [Pelanggaran Hari Ini]     |
|--------------------------------------------------------------------------------|
| Live Card Sektor Utama              | Event Feed Terbaru                       |
| [MJPEG/Detection Preview]           | - 10:01 No Helmet Sektor A               |
| Status: Camera OK, Worker OK        | - 09:45 Complete APD                     |
| Alarm: Idle                         | - 09:30 Alarm sent                       |
|--------------------------------------------------------------------------------|
| Chart Trend Pelanggaran             | Ranking Sektor / Violation Type          |
+--------------------------------------------------------------------------------+
```

## 3. Live Monitoring

```text
+--------------------------------------------------------------------------------+
| Filter: Sector [v] | View Mode: [Live] [Detection] | Status Camera/Worker       |
|--------------------------------------------------------------------------------|
|                            Stream Area                                          |
|                   [Live MJPEG / Annotated Detection]                            |
|--------------------------------------------------------------------------------|
| Panel Kanan:                                                                    |
| - Sector metadata                                                               |
| - PIC/contact                                                                   |
| - Last detection                                                                |
| - Current APD status                                                            |
| - Alarm state                                                                   |
| - Button admin: Test stream                                                     |
+--------------------------------------------------------------------------------+
```

## 4. Node/Sector Management

```text
+--------------------------------------------------------------------------------+
| Header: Node/Sector                                                             |
| [Tambah Sektor] [Filter status]                                                 |
|--------------------------------------------------------------------------------|
| Table: Name | Location | PIC | Phone | Camera | Alarm | Status | Actions        |
| Sektor A | Area Produksi | Budi | 08xx | Online | Idle | Active | Detail/Edit    |
|--------------------------------------------------------------------------------|
| Detail Drawer/Form:                                                             |
| - Nama sektor                                                                   |
| - Lokasi                                                                        |
| - PIC name                                                                      |
| - PIC phone                                                                     |
| - Status                                                                        |
+--------------------------------------------------------------------------------+
```

## 5. Camera Management

```text
+--------------------------------------------------------------------------------+
| Header: Camera                                                                  |
| [Tambah CCTV] [Test Connection]                                                 |
|--------------------------------------------------------------------------------|
| Table: Sector | Camera Name | IP | Status | Last Seen | Actions                |
| Sektor A | CCTV Gate 1 | 192.168.x.x | Online | 10:01 | Edit/Test/View        |
|--------------------------------------------------------------------------------|
| Form Admin:                                                                     |
| - Sector                                                                        |
| - Camera name                                                                   |
| - IP address                                                                    |
| - RTSP URL input                                                                |
| - Username/password secret                                                      |
| - Active status                                                                 |
| Note: RTSP credential tidak ditampilkan ke non-admin                            |
+--------------------------------------------------------------------------------+
```

## 6. Alarm Device Management

```text
+--------------------------------------------------------------------------------+
| Header: Alarm Device                                                            |
| [Pair ESP32] [Test Speaker]                                                     |
|--------------------------------------------------------------------------------|
| Table: Sector | Device UID | Topic Cmd | Status | Last Heartbeat | Actions      |
| Sektor A | esp32-001 | pbl/sectors/1/alarm/cmd | Online | 10:01 | Test/Edit    |
|--------------------------------------------------------------------------------|
| Detail Panel:                                                                   |
| - MQTT status                                                                   |
| - Heartbeat timeline                                                            |
| - Last alarm event                                                              |
| - Credential status                                                             |
+--------------------------------------------------------------------------------+
```

## 7. Pelanggaran

```text
+--------------------------------------------------------------------------------+
| Header: Pelanggaran                                                             |
| Filter: Date range | Sector | Type | Follow-up status | Notification status     |
|--------------------------------------------------------------------------------|
| Table/List:                                                                     |
| Time | Sector | Type | Confidence | Snapshot | Alarm | WhatsApp | Follow-up      |
| 10:01 | A | No Helmet | 0.86 | [View] | Sent | Sent | Pending                  |
|--------------------------------------------------------------------------------|
| Detail Modal:                                                                   |
| - Snapshot/video snippet                                                        |
| - Caption WhatsApp                                                              |
| - Recipient                                                                     |
| - Alarm log                                                                     |
| - PIC acknowledge/follow-up note                                                |
+--------------------------------------------------------------------------------+
```

## 8. Analitik

```text
+--------------------------------------------------------------------------------+
| Header: Analitik                                                                |
| Filter: Date range | Sector                                                     |
|--------------------------------------------------------------------------------|
| [Trend Pelanggaran]                      [Violation Type Breakdown]             |
| [Line/Bar Chart]                         [Donut/Bar Chart]                     |
|--------------------------------------------------------------------------------|
| [Ranking Sektor]                         [Alarm vs Violation Ratio]             |
| [Table/Bar]                              [Ratio Card/Chart]                    |
|--------------------------------------------------------------------------------|
| [Notification Success/Failure]           [Export/Report Area optional]          |
+--------------------------------------------------------------------------------+
```

## 9. Log Keamanan

```text
+--------------------------------------------------------------------------------+
| Header: Log Keamanan                                                            |
| Filter: Time | Actor | Event Type | Status                                      |
|--------------------------------------------------------------------------------|
| Table: Time | Actor | Event | Description | IP | Status                         |
| 10:01 | device esp32-001 | heartbeat | OK | 192.168.x.x | success              |
| 09:59 | user admin | stream_test | CCTV Gate 1 | 192.168.x.x | failed             |
+--------------------------------------------------------------------------------+
```

## 10. User & Role Management

```text
+--------------------------------------------------------------------------------+
| Header: User & Role                                                             |
| [Tambah User]                                                                   |
|--------------------------------------------------------------------------------|
| Table: Name | Username | Role | Assigned Sectors | Status | Actions             |
| Budi | budi.pic | pic | Sektor A | Active | Edit                                  |
|--------------------------------------------------------------------------------|
| Form:                                                                           |
| - Name                                                                          |
| - Username                                                                      |
| - Role                                                                          |
| - Assigned sectors for PIC                                                      |
| - Status                                                                        |
+--------------------------------------------------------------------------------+
```

## 11. Settings

```text
+--------------------------------------------------------------------------------+
| Header: Settings                                                                |
| Sections:                                                                       |
| - Detection threshold                                                           |
| - Violation confirmation frames                                                 |
| - Safe confirmation frames                                                      |
| - Alarm cooldown                                                                |
| - Notification cooldown                                                         |
| - WhatsApp provider config status                                               |
| - MQTT broker config status                                                     |
+--------------------------------------------------------------------------------+
```
