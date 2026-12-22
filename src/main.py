import json, os
from pathlib import Path

from sensor import read_buzzer_state, read_hcsr04, read_rgb_state
from storage import backoff_sec, save_logs


def ask_safe_distance(default_cm: float = 45.0) -> float:
    """Read safe distance from CLI with fallback."""
    raw = input(f"Safe distance [default {default_cm}]: ").strip()
    if not raw:
        return default_cm
    try:
        value = float(raw)
        if value > 0:
            return value
        else:
            return default_cm
    except ValueError:
        print(f"Input not a valid number. Using default ({default_cm}cm).")
    return default_cm


def build_mqtt_payloads(prefix: str, reading: dict, buzzer: dict, rgb: dict) -> dict[str, str]:
    """Build JSON payloads for each MQTT topic."""
    return {
        f"{prefix}/hcsr04": json.dumps(reading),
        f"{prefix}/buzzer": json.dumps(buzzer),
        f"{prefix}/rgb": json.dumps(rgb),
    }


def main() -> None:
    """Run a brief session, prepare MQTT payloads, and save logs."""
    broker = os.getenv("MQTT_BROKER", "mqtt.clearsky.idv.tw")
    prefix = os.getenv("MQTT_PREFIX", "D1529760/aita/esp32")
    safe_cm = ask_safe_distance()

    raw_distances = [56.0, 50.0, 45.0, 34.5, 420.0, None, 28.0]
    rows: list[dict] = []
    last_payloads: dict[str, str] = {}

    for idx, raw in enumerate(raw_distances):
        reading = read_hcsr04(raw, safe_cm=safe_cm)
        alert_active = reading["status"] == "too_close"
        buzzer = read_buzzer_state(alert_active=alert_active)
        rgb = read_rgb_state(reading["status"])
        distance = reading["distance_cm"]

        if distance is not None:
            print(f"Distance: {distance:.1f} cm | Status: {reading['status']} | LED: {rgb['color']}")
        else:
            print(f"Distance: invalid | Status: {reading['status']} | LED: {rgb['color']}")

        rows.append(
            {
                "distance_cm": reading["distance_cm"],
                "status": reading["status"],
                "rgb_color": rgb["color"],
                "buzzer_action": buzzer["action"],
            }
        )

        reading_payload = {
            **reading,
            "status": reading["status"],
            "rgb_color": rgb["color"],
            "buzzer_action": buzzer["action"],
            "elapsed_sec": idx * 2,
        }
        last_payloads = build_mqtt_payloads(prefix, reading_payload, buzzer, rgb)

    saved = save_logs(rows, Path("data"))
    retry_schedule = backoff_sec(1, 3)

    print(f"Broker={broker} | Saved={saved} | Retry={retry_schedule}")
    print("Last payloads:", last_payloads)


if __name__ == "__main__":
    main()