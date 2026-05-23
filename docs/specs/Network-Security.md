# Spec: Network-Security

Scope: repo

# Network Security Spec

## Tujuan
Mendefinisikan aspek keamanan jaringan untuk proyek PBL, mencakup autentikasi perangkat, enkripsi komunikasi, role access, logging, dan perlindungan credential.

## Domain Keamanan
- Keamanan komunikasi ESP32 ke server.
- Keamanan akses dashboard.
- Keamanan credential CCTV RTSP.
- Keamanan konfigurasi node dari dashboard.
- Logging kejadian keamanan.

## MQTT Security
- Gunakan MQTT over TLS jika memungkinkan untuk mengenkripsi transport.
- Payload tidak perlu dienkripsi manual jika MQTT over TLS dan broker ACL sudah benar; tambahkan payload signing/encryption hanya jika threat model production membutuhkannya.
- Setiap ESP32 memiliki username/password atau token unik.
- Broker harus menolak device yang tidak terdaftar.
- Topic harus dibatasi sesuai device/sektor.

## Device Authentication
Setiap device memiliki:
- device_uid
- token atau password
- status aktif/nonaktif
- sector_id yang dipasangkan
- last_seen

## RTSP Credential Security
- Credential CCTV tidak boleh muncul di frontend/browser.
- Dashboard hanya meminta backend untuk membuka stream relay.
- Backend menyimpan credential secara aman.
- Untuk production, credential harus disimpan dengan akses terbatas dan tidak boleh muncul di response/log; gunakan secret manager atau field encryption jika risiko deployment menuntut.

## Dashboard Security
- User wajib login.
- Akses dibatasi berdasarkan role.
- Superuser/admin dapat mengelola node dan user.
- PIC hanya dapat melihat sektor yang ditugaskan.
- Auditor bersifat read-only.

## Security Logging
Log keamanan minimal mencatat:
- login berhasil/gagal
- device MQTT connect/disconnect
- token/device credential salah
- node tidak dikenal
- perubahan konfigurasi kamera/alarm
- akses dashboard berdasarkan role
- stream test berhasil/gagal

## Network Topology Security
- Server lokal, CCTV, dan ESP32 berada pada jaringan lokal terkontrol.
- CCTV dan server sebaiknya menggunakan Ethernet untuk stabilitas.
- ESP32 dapat memakai Wi-Fi/AP lokal karena data alarm ringan.
- Untuk area besar, gunakan AP per zona dengan backbone kabel.

## Remote Access
- Untuk akses luar jaringan, gunakan Cloudflare Tunnel Zero Trust.
- Hindari port forwarding langsung ke server lokal.
- Batasi user yang dapat mengakses dashboard dari luar jaringan.

## Prinsip Keamanan
- Jangan hardcode token di source repository publik.
- Jangan tampilkan RTSP URL lengkap di dashboard role non-admin.
- Semua perubahan konfigurasi penting harus tercatat.
- Gunakan least privilege untuk role dan device.
