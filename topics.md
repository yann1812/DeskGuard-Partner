# MQTT Topics — DeskGuard Partner

- **Course / Term:** `115-1`
- **Student ID:** `D1529760`
- **Broker Host:** `clearsky.idv.tw`
- **Topic Pattern:** `D1529760/aita/esp32/<device>` (wildcard subscription: `D1529760/aita/esp32/#`)

> Security note: store the broker *port*/TLS, *username*, and *password* in `.env` (local) or `esp32/wifi_config.py` (do not *commit* real credentials to the repository).

## Topic Table

| Topic | Direction | QoS | Retain | Description & Function |
| :--- | :--- | :---: | :---: | :--- |
| `D1529760/aita/esp32/hcsr04` | ESP32 → Broker → Python & Node-RED | `0` / `1` | `false` | Ultrasonic distance telemetry (cm), session elapsed time, and timestamp. |
| `D1529760/aita/esp32/esp32` | ESP32 / Python ↔ Broker ↔ Node-RED | `1` | `true` | Node heartbeat, focus/screen-time state, and alert status. |
| `D1529760/aita/esp32/buzzer` | Node-RED / Python → Broker → ESP32 | `1` | `false` | Buzzer alert commands, snooze, and audio feedback. |
| `D1529760/aita/esp32/rgb` | Node-RED / Python → Broker → ESP32 | `1` | `false` | RGB LED color/mode commands and status indicator. |
| `D1529760/aita/esp32/camera` | Python (camera) → Broker → Node-RED | `0` | `false` | Laptop camera status: presence, eye visibility, posture, focus mode, screen time, and alert. |

## Example JSON Payloads

### 1. `D1529760/aita/esp32/hcsr04` (Publish from ESP32)
```json
{
  "device": "hcsr04",
  "distance_cm": 58.4,
  "status": "ok",
  "elapsed_sec": 1240,
  "timestamp": "2026-12-21T14:30:00+08:00"
}