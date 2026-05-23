import json

from app.models import AlarmDevice


def build_alarm_payload(*, sector_id: int, event: str, duration_ms: int = 5000) -> dict[str, object]:
    return {
        "state": "on",
        "event": event,
        "sector_id": sector_id,
        "duration_ms": duration_ms,
    }


def get_alarm_command_topic(device: AlarmDevice) -> str:
    return device.mqtt_topic_cmd


def build_alarm_off_payload(*, sector_id: int) -> dict[str, object]:
    return {
        "state": "off",
        "sector_id": sector_id,
    }


def publish_mqtt_payload(
    *,
    host: str,
    port: int,
    username: str,
    password: str,
    use_tls: bool,
    topic: str,
    payload: dict[str, object],
) -> bool:
    try:
        import paho.mqtt.client as mqtt
    except ImportError:
        return False

    published = False

    def on_connect(client, userdata, flags, reason_code, properties=None):
        nonlocal published
        if reason_code == 0:
            info = client.publish(topic, json.dumps(payload), qos=1)
            info.wait_for_publish(timeout=5)
            published = info.is_published()
        client.disconnect()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    if username:
        client.username_pw_set(username=username, password=password or None)
    if use_tls:
        client.tls_set()

    try:
        client.connect(host, port, keepalive=30)
        client.loop_forever(timeout=5)
    except Exception:
        return False
    return published
