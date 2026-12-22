import json, os
from pathlib import Path
import paho.mqtt.client as mqtt

try:
    from src.main import ask_safe_distance
    from src.sensor import read_buzzer_state, read_hcsr04, read_rgb_state
    from src.storage import save_logs
except ModuleNotFoundError:
    from main import ask_safe_distance
    from sensor import read_buzzer_state, read_hcsr04, read_rgb_state
    from storage import save_logs

BROKER = os.getenv("MQTT_BROKER", "mqtt.clearsky.idv.tw")
PORT = int(os.getenv("MQTT_PORT", "1883"))
PREFIX = os.getenv("MQTT_PREFIX", "D1529760/aita/esp32")

rows: list[dict] = []
pending_buffer: list[dict] = []
safe_cm = 45.0


def _flush_logs() -> None:
    global pending_buffer
    result = save_logs(rows, Path("data"), pending_buffer=pending_buffer)
    pending_buffer = result.get("buffer", [])
    if result.get("saved"):
        rows.clear()
    print(result)


def on_connect(client, userdata, flags, reason_code, properties=None):
    print("Terhubung ke broker, kode:", reason_code)
    client.subscribe(f"{PREFIX}/hcsr04", qos=1)


def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload)
    except ValueError:
        return

    reading = read_hcsr04(data.get("distance_cm"), safe_cm=safe_cm)
    alert_active = reading["status"] == "too_close"
    buzzer = read_buzzer_state(alert_active=alert_active)
    rgb = read_rgb_state(reading["status"])

    # Kirim perintah balik ke ESP32
    client.publish(f"{PREFIX}/rgb", json.dumps(rgb), qos=1)
    client.publish(f"{PREFIX}/buzzer", json.dumps(buzzer), qos=1)

    rows.append(
        {
            "distance_cm": reading["distance_cm"],
            "status": reading["status"],
            "rgb_color": rgb["color"],
            "buzzer_action": buzzer["action"],
        }
    )
    print(reading["distance_cm"], reading["status"], rgb["color"])

    if len(rows) % 10 == 0:  # Simpan log tiap 10 data
        _flush_logs()


def main() -> None:
    global safe_cm
    safe_cm = ask_safe_distance()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    user, password = os.getenv("MQTT_USER"), os.getenv("MQTT_PASSWORD")
    if user:
        client.username_pw_set(user, password)
    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, keepalive=30)
    try:
        client.loop_forever()  # Otomatis menyambung ulang kalau putus
    except KeyboardInterrupt:
        print("Berhenti. Menyimpan log...")
        _flush_logs()


if __name__ == "__main__":
    main()