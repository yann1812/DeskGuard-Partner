# MQTT Topics — DeskGuard Partner

- **Course / Term:** `115-1`
- **Student ID:** `D1529760`
- **Broker Host:** `mqtt.clearsky.idv.tw` (port `1883`)
- **Topic Pattern:** `D1529760/aita/esp32/<device>` (wildcard subscription: `D1529760/aita/esp32/#`)

## Topic Table

| Topic | Direction | QoS | Retain | Description & Function |
| :--- | :--- | :---: | :---: | :--- |
| `D1529760/aita/esp32/hcsr04` | ESP32 → Broker → Python backend & Node-RED | `0` | `false` | Ultrasonic distance (cm) every second, with the status, LED color, and buzzer action decided by the ESP32, and the session elapsed time. |
| `D1529760/aita/esp32/esp32` | ESP32 (and its LWT) → Broker → Python & Node-RED | `1` | `true` | Node online/offline state. The ESP32 publishes `online: true` after connecting, and the broker publishes `online: false` (Last Will) when the ESP32 disconnects unexpectedly. |

There are no command topics for the buzzer or the RGB LED. The ESP32 decides the status and drives the LED and buzzer itself (see the design decision below).

## Example JSON Payloads

### 1. `D1529760/aita/esp32/hcsr04` (Publish from ESP32)
```json
{
  "device": "hcsr04",
  "distance_cm": 34.5,
  "status": "too_close",
  "rgb_color": "red",
  "buzzer_action": "alert",
  "elapsed_sec": 12
}
```
If the sensor returns no echo, `distance_cm` is `null` and `status` is `invalid_reading`.

### 2. `D1529760/aita/esp32/esp32` (Publish / Retain status & Last Will)
```json
{
  "device": "esp32",
  "online": true
}
```
The Last Will message has the same shape with `"online": false`.

## Status Rules (decided on the ESP32, safe distance = 45 cm)

| Distance | `status` | RGB LED | Buzzer |
| :--- | :--- | :--- | :--- |
| above 55 cm | `ok` | green | off |
| 45 to 55 cm | `near` | blue | off |
| below 45 cm | `too_close` | red (blinking) | beeps |
| outside 2 to 400 cm | `out_of_range` | off | off |
| no reading (`None`) | `invalid_reading` | off | off |

## Why These QoS and Retain Settings

- `hcsr04` uses **QoS 0** and **no retain**: a reading is sent every second, so losing one reading is harmless, and an old reading must never be replayed to a client that connects later.
- `esp32` uses **QoS 1** and **retain**: the latest online/offline state must always reach a new client, so the broker keeps it and delivers it on subscribe.
- The Python backend subscribes to `hcsr04` with QoS 1, but the effective QoS of a message is the lower of the publish and subscribe levels, so readings are delivered at QoS 0.

## Design Decision: No Command Topics

The course broker only forwards messages from a client whose Client ID equals the student ID (`D1529760`), and one Client ID can have only one connection at a time. Messages from any other Client ID are accepted but silently dropped. Reading (subscribing) is open to every Client ID. Therefore the ESP32 is the only publisher: it measures, decides the status, drives the LED and buzzer locally, and publishes the result. The Python backend and Node-RED only subscribe.

## Failure Handling

| Situation | What happens |
| :--- | :--- |
| Wi-Fi drops or the broker is unreachable | The ESP32 catches the error, prints it, and retries with a growing delay (1, 2, 4 ... up to 30 seconds). While it is offline, the broker publishes the Last Will (`online: false`) so dashboards can show the node as offline. |
| Sensor returns no echo (`None`) | The status becomes `invalid_reading`, the LED and buzzer turn off, and the program keeps running. |
| Reading outside 2 to 400 cm | The status becomes `out_of_range`, and the program keeps running. |
| Log file cannot be saved | The Python side returns the unsaved rows in a buffer instead of crashing. |

## Visual References
- Architecture diagram: `docs/architecture.png`
- Compact topic table: `docs/mqtt_topics.png`