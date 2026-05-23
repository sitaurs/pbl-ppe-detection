# Spec: IoT-Alarm

Scope: repo

# IoT Alarm Spec

## Tujuan
Mendefinisikan penggunaan ESP32 Dev sebagai node alarm sektoral yang menerima perintah dari server melalui MQTT dan mengaktifkan speaker melalui PAM amplifier 5V.

## Peran Perangkat
- ESP32 Dev: kontroler node alarm.
- PAM amplifier 5V: penguat sinyal audio.
- Speaker: output suara alarm.
- Server/MQTT broker: pengirim perintah alarm.

## Wiring Dasar
```text
ESP32 DAC GPIO25 -> kapasitor seri 1uF-10uF -> Input PAM8403
ESP32 GND -> GND PAM
Power 5V -> VCC PAM
Power GND -> GND PAM
Speaker -> Output PAM
```

## Catatan Hardware
- Speaker tidak boleh disambungkan langsung ke ESP32.
- Output ESP32 3.3V hanya menjadi sinyal kontrol/audio ke amplifier.
- PAM amplifier membutuhkan suplai 5V yang sesuai.
- Ground ESP32 dan ground PAM harus common ground.
- Jangan memasukkan 5V ke GPIO ESP32.
- Kapasitor seri di jalur DAC ke input PAM8403 wajib dipakai untuk coupling audio dan mengurangi DC offset.
- Firmware referensi tersedia di `firmware/esp32-alarm-mqtt/esp32-alarm-mqtt.ino`.

## Komunikasi
- ESP32 terhubung ke jaringan melalui Wi-Fi/AP lokal.
- ESP32 tidak wajib memiliki akses internet publik.
- ESP32 harus dapat menjangkau MQTT broker/server lokal.
- MQTT broker direkomendasikan berjalan di server lokal.
- Jalur kontrol ESP32 ke server tetap menggunakan MQTT, bukan HTTP polling sebagai arsitektur utama.

## Topic MQTT
Format topic direkomendasikan:
```text
pbl/sectors/{sector_id}/alarm/cmd
pbl/sectors/{sector_id}/alarm/status
pbl/devices/{device_uid}/heartbeat
```

## Payload Alarm
```json
{
  "state": "on",
  "event": "no_helmet",
  "sector_id": 1,
  "duration_ms": 5000,
  "timestamp": "2026-05-18T16:00:00"
}
```

Payload off:
```json
{
  "state": "off",
  "sector_id": 1,
  "timestamp": "2026-05-18T16:00:05"
}
```

## State Alarm
- idle: ESP32 tersambung tetapi alarm mati.
- alarm_on: speaker aktif.
- alarm_off: alarm dimatikan oleh server atau timeout.
- offline: ESP32 tidak mengirim heartbeat.

## Heartbeat
- ESP32 mengirim heartbeat berkala ke server melalui MQTT.
- Backend memperbarui `last_seen` device.
- Jika heartbeat hilang melewati timeout, device ditandai offline.
- Backend saat ini menerima heartbeat via HTTP endpoint; jika heartbeat ESP32 memakai MQTT, deployment perlu MQTT consumer/bridge ke HTTP endpoint backend atau consumer backend khusus.

## Pairing Device
- ESP32 memiliki `device_uid` unik.
- Admin melakukan pairing ESP32 ke sektor melalui dashboard.
- Token/device credential harus cocok dengan data di database.

## Pengembangan Multi Node
- Setiap sektor memiliki ESP32 alarm sendiri.
- Server mengirim alarm ke topic sektor terkait saja.
- Penambahan ESP32 baru dilakukan melalui dashboard admin tanpa mengubah kode server.
