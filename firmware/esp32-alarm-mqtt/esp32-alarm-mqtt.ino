#include <Arduino.h>
#include <ArduinoJson.h>
#include <PubSubClient.h>
#include <WiFi.h>

// Fill these values before flashing. Do not commit real credentials.
const char *WIFI_SSID = "YOUR_WIFI_SSID";
const char *WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char *MQTT_HOST = "192.168.1.10";
const uint16_t MQTT_PORT = 1883;
const char *MQTT_USERNAME = "";
const char *MQTT_PASSWORD = "";

const char *DEVICE_UID = "esp32-sector-1-alarm";
const char *DEVICE_CREDENTIAL = "replace-with-device-credential";
const int SECTOR_ID = 1;

const int DAC_PIN = 25; // ESP32 DAC1. Use capacitor coupling to PAM8403 input.
const int HEARTBEAT_INTERVAL_MS = 30000;

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

String cmdTopic() {
  return String("pbl/sectors/") + SECTOR_ID + "/alarm/cmd";
}

String statusTopic() {
  return String("pbl/sectors/") + SECTOR_ID + "/alarm/status";
}

String heartbeatTopic() {
  return String("pbl/devices/") + DEVICE_UID + "/heartbeat";
}

bool alarmActive = false;
unsigned long alarmUntil = 0;
unsigned long lastHeartbeat = 0;
uint8_t tonePhase = 0;

void publishStatus(const char *status, const char *eventName = "") {
  StaticJsonDocument<256> doc;
  doc["device_uid"] = DEVICE_UID;
  doc["sector_id"] = SECTOR_ID;
  doc["status"] = status;
  doc["event"] = eventName;
  doc["uptime_ms"] = millis();
  char payload[256];
  serializeJson(doc, payload);
  mqtt.publish(statusTopic().c_str(), payload, true);
}

void publishHeartbeat() {
  StaticJsonDocument<256> doc;
  doc["device_uid"] = DEVICE_UID;
  doc["credential"] = DEVICE_CREDENTIAL;
  doc["sector_id"] = SECTOR_ID;
  doc["status"] = alarmActive ? "alarm_on" : "online";
  doc["wifi_rssi"] = WiFi.RSSI();
  doc["uptime_ms"] = millis();
  char payload[256];
  serializeJson(doc, payload);
  mqtt.publish(heartbeatTopic().c_str(), payload, false);
}

void stopAlarm() {
  alarmActive = false;
  alarmUntil = 0;
  dacWrite(DAC_PIN, 128);
  publishStatus("alarm_off");
}

void startAlarm(unsigned long durationMs, const char *eventName) {
  alarmActive = true;
  alarmUntil = millis() + durationMs;
  publishStatus("alarm_on", eventName);
}

void onMqttMessage(char *topic, byte *payload, unsigned int length) {
  StaticJsonDocument<384> doc;
  DeserializationError error = deserializeJson(doc, payload, length);
  if (error) {
    publishStatus("invalid_payload");
    return;
  }

  const char *state = doc["state"] | "off";
  const char *eventName = doc["event"] | "manual";
  unsigned long durationMs = doc["duration_ms"] | 5000;
  durationMs = constrain(durationMs, 500, 30000);

  if (strcmp(state, "on") == 0) {
    startAlarm(durationMs, eventName);
  } else {
    stopAlarm();
  }
}

void connectWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }
}

void connectMqtt() {
  while (!mqtt.connected()) {
    String clientId = String("pbl-alarm-") + DEVICE_UID;
    bool connected;
    if (strlen(MQTT_USERNAME) > 0) {
      connected = mqtt.connect(clientId.c_str(), MQTT_USERNAME, MQTT_PASSWORD, statusTopic().c_str(), 1, true, "offline");
    } else {
      connected = mqtt.connect(clientId.c_str(), statusTopic().c_str(), 1, true, "offline");
    }
    if (connected) {
      mqtt.subscribe(cmdTopic().c_str(), 1);
      publishStatus("online");
      publishHeartbeat();
    } else {
      delay(2000);
    }
  }
}

void driveAlarmTone() {
  if (!alarmActive) {
    return;
  }
  if (millis() > alarmUntil) {
    stopAlarm();
    return;
  }

  // Simple siren-like DAC waveform. PAM8403 input must be capacitor-coupled.
  tonePhase += 8;
  uint8_t sample = (tonePhase < 128) ? 220 : 36;
  dacWrite(DAC_PIN, sample);
  delayMicroseconds(450);
}

void setup() {
  dacWrite(DAC_PIN, 128);
  connectWifi();
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setCallback(onMqttMessage);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    connectWifi();
  }
  if (!mqtt.connected()) {
    connectMqtt();
  }

  mqtt.loop();
  driveAlarmTone();

  if (millis() - lastHeartbeat > HEARTBEAT_INTERVAL_MS) {
    publishHeartbeat();
    lastHeartbeat = millis();
  }
}
