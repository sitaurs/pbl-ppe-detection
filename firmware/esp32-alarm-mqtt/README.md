# ESP32 Alarm MQTT Firmware

Firmware ini membuat ESP32 menjadi node alarm sektor. Server/backend mengirim command lewat MQTT ke topic `pbl/sectors/{sector_id}/alarm/cmd`, lalu ESP32 menghasilkan tone alarm dari DAC internal ke input PAM8403.

## Wiring PAM8403
- ESP32 DAC GPIO25 -> kapasitor seri 1uF sampai 10uF -> input L PAM8403.
- ESP32 GND -> GND PAM8403.
- Supply 5V stabil -> VCC PAM8403.
- Speaker -> output PAM8403.
- Jangan hubungkan speaker langsung ke ESP32.
- Jangan masukkan 5V ke GPIO ESP32.
- Common ground wajib antara ESP32 dan PAM8403.

## Library Arduino
- `PubSubClient`
- `ArduinoJson`

## Payload Command
```json
{"state":"on","event":"no_helmet","sector_id":1,"duration_ms":5000}
```

Payload off:
```json
{"state":"off","sector_id":1}
```

## Heartbeat MQTT
Firmware publish heartbeat ke `pbl/devices/{device_uid}/heartbeat` dengan payload JSON berisi `device_uid`, `credential`, `status`, `wifi_rssi`, dan `uptime_ms`.

Backend saat ini punya HTTP heartbeat endpoint; agar heartbeat MQTT otomatis masuk DB, tambahkan bridge MQTT->HTTP atau consumer backend khusus pada deployment broker.
