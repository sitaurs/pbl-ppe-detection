from app.core.config import get_settings
from app.db.session import get_sessionmaker
from app.services.alarm_bridge import MqttAlarmBridge


def main() -> None:
    settings = get_settings()
    bridge = MqttAlarmBridge(get_sessionmaker(), settings=settings)
    print("MQTT alarm bridge started")
    print("Subscribing to pbl/devices/+/heartbeat and pbl/sectors/+/alarm/status")
    bridge.serve_forever()


if __name__ == "__main__":
    main()
