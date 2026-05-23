# Deploy Support Files

## MQTT Broker
`mosquitto.conf` is intentionally runnable for staging smoke tests. Before production:

- Change `allow_anonymous true` to `allow_anonymous false`.
- Generate a password file on the host with `mosquitto_passwd`.
- Mount that password file as `/mosquitto/config/passwords`.
- Use `mosquitto.production.conf.example` and `mosquitto.acl.example` as the starting point for authenticated broker config.
- Keep ACLs narrow: backend can publish command topics and read status/heartbeat; each ESP32 should only read its sector command topic and write its own status/heartbeat topics.
- Set backend `MQTT_USERNAME`, `MQTT_PASSWORD`, and `MQTT_TLS` according to the broker configuration.

`app.mqtt_bridge` subscribes to:
- `pbl/devices/+/heartbeat`
- `pbl/sectors/+/alarm/status`

Run it as a separate process/container from the API and detection worker. It updates `alarm_devices.status`, `last_seen`, and security logs from MQTT payloads.

Do not commit real MQTT passwords.
