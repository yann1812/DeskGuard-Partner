import json, os
from pathlib import Path

import paho.mqtt.client as mqtt

from storage import save_logs

BROKER = os.getenv("MQTT_BROKER", "mqtt.clearsky.idv.tw")
PORT = int(os.getenv("MQTT_PORT", "1883"))
PREFIX = os.getenv("MQTT_PREFIX", "D1529760/aita/esp32")

rows: list[dict] = []


def on_connect(client, userdata, flags, reason_code, properties=None):
    """Subscribe to the ESP32 readings once the broker accepts the connection."""
    if reason_code.is_failure:
        print(f"MQTT connection refused: {reason_code}")
        return
    print("MQTT connected.")
    client.subscribe(f"{PREFIX}/sensor", qos=1)


def on_message(client, userdata, msg):
    """Log each reading sent by the ESP32 (the ESP32 already decided the LED and buzzer)."""
    try:
        data = json.loads(msg.payload)
    except ValueError:
        return

    rows.append(
        {
            "distance_cm": data.get("distance_cm"),
            "status": data.get("status", "invalid_reading"),
            "rgb_color": data.get("rgb_color", "off"),
            "buzzer_action": data.get("buzzer_action", "off"),
        }
    )
    distance = data.get("distance_cm")
    shown = f"{distance:.1f} cm" if distance is not None else "invalid"
    print(f"Distance: {shown} | Status: {rows[-1]['status']} | LED: {rows[-1]['rgb_color']}")

    if len(rows) % 10 == 0:
        print(save_logs(rows, Path("data")))


def main() -> None:
    """Connect to the broker, log every reading, and save the logs when stopped."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="deskguard-logger-D1529760")
    user, password = os.getenv("MQTT_USER"), os.getenv("MQTT_PASSWORD")
    if user:
        client.username_pw_set(user, password)
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, keepalive=30)
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("Stopped. Saving logs...")
        print(save_logs(rows, Path("data")))


if __name__ == "__main__":
    main()