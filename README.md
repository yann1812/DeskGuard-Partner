# 115-1_FinalProject_D1529760_-郭彥均 

[English](README.md) | [Bahasa Indonesia](README.id.md) | [繁體中文](README.zh.md)

# DeskGuard Partner

DeskGuard Partner is a program that detects movement, screen time, and activity while using a laptop, identifies movements that could negatively affect us, and issues alerts.

1. Why

(User Story)
As a [computer science student], specifically in AI, I realize that I spend a lot of time in front of a computer screen. Many assignments, exams, and practice sessions require us to stay in front of the screen. [However, the side effects of spending time in front of a screen can be very harmful, ranging from posture issues and vision strain to stress from staring at the screen continuously.] Therefore, I want to build a device that [can detect a safe viewing distance between the screen and the eyes, remind me of screen time duration, and offer extra features such as a focus mode that detects eye movement, user posture, and user activity].

2. How

Of course, we need a clear flow and stages so our work does not become messy. The workflow of the device I want to build is as follows:


    HC-SR04 (5V) → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker (deskguard/115-1/D1529760/...) → Python Backend (src/: sessions, CSV/JSON logs) & Camera Program (src/camera_main.py: presence, eye visibility, posture, screen time) & Node-RED Dashboard

To complete this project, I broke the process down into several milestones:

- M1: Design the plan, data flow, device wiring, and code structure.
- M2: List the required features, criteria, and mandatory components according to the project requirements.
- M3: Assemble the hardware, connect it to the computer, and test with simple code first.
- M4: Build the code alongside the connected hardware, implement the logic, and connect to MQTT and Node-RED.
- M5: Test the program and debug any issues.

The MVP (Minimum Viable Product) detects the screen distance with the ultrasonic sensor, gives LED and buzzer alerts, and logs data within a single session. A separate camera program adds presence, eye visibility, posture, and screen-time detection.

3. What

Required hardware and tools:
![Exploded View](docs/exploded_view.png)
- ESP32
- HC-SR04
- Buzzer
- Breadboard
- Jumper Wires
- USB Cable
- RGB LED
- Resistors
- MQTT Client
- Node-RED Dashboard
- Thonny & MicroPython / VS Code (I'm using VS Code)
- Canva
- Notes
- Laptop webcam
- OpenCV (opencv-python)

Wiring Table:
![Wiring Table](docs/wiring_table.png)

| Component | Pin (Component) | ESP32 GPIO / Pin | Voltage | Notes & Recommendations |
| :--- | :--- | :--- | :--- | :--- |
| **HC-SR04 Ultrasonic Sensor** | `VCC` | `VIN (5V)` | `5.0 V` | Power supply from USB pin |
| **HC-SR04 Ultrasonic Sensor** | `ECHO` | `GPIO 25` | `5.0 V -> 3.3 V` | Voltage divider required (5V to 3.3V) |
| **HC-SR04 Ultrasonic Sensor** | `TRIG` | `GPIO 26` | `3.3 V / 5.0 V` | Trigger pulse output |
| **HC-SR04 Ultrasonic Sensor** | `GND` | `GND` | `0 V (Ground)` | Common ground |
| **Passive Buzzer** | `VCC` | `3V3` | `3.3 V` | 3.3V power rail |
| **Passive Buzzer** | `I/O (Signal)` | `GPIO 4` | `3.3 V` | PWM tone signal (check active-low logic) |
| **Passive Buzzer** | `GND` | `GND` | `0 V (Ground)` | Common ground |
| **RGB LED Indicator** | `RED` | `GPIO 27` | `3.3 V` | Current-limiting resistor required |
| **RGB LED Indicator** | `GREEN` | `GPIO 14` | `3.3 V` | Current-limiting resistor required |
| **RGB LED Indicator** | `BLUE` | `GPIO 32` | `3.3 V` | Current-limiting resistor required |
| **RGB LED Indicator** | `GND (-)` | `GND` | `0 V (Ground)` | Common cathode tied to ground |

4. Where

Architecture and MQTT topic table:

![Architecture](docs/architecture.png)
![MQTT Topics](docs/mqtt_topics.png)
[docs/topics.md](docs/topics.md)

- MQTT Broker: mqtt.clearsky.idv.tw
- Topic format: deskguard/115-1/D1529760/<device>

Using QoS 0/1 on `hcsr04` balances periodic ultrasonic reading latency with delivery reliability, while QoS 1 and retain on `esp32` keep the latest state available when a new client connects; `buzzer` and `rgb` commands use QoS 1 without retain so transient actions do not replay automatically after reconnection.

When Wi-Fi or the `clearsky.idv.tw` broker disconnects, the ESP32 and Python backend perform progressive reconnection and rely on LWT/retained status to indicate offline state, while invalid or out-of-range sensor readings are filtered and CSV/JSON logs are protected with exception handling and a local buffer so the program does not freeze.

5. Proof

Documentation and test cases:
- [video/demo.mp4](video/demo.mp4)
- ![Case Study](docs/studycase.png)

6. Use & Run Guide

Requirements
- Python 3.11+ and [uv](https://docs.astral.sh/uv/)
- ESP32 with MicroPython and `umqtt.simple` (if missing, run `import mip; mip.install("umqtt.simple")` on the board)
- Thonny (to upload files to the ESP32)
- Node-RED with the Dashboard nodes installed

Steps

**1. Clone the project and install dependencies**
```
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
uv sync
```

**2. Wire the hardware** following the wiring table in section 3.

**3. Configure and upload the ESP32 program**
```
cp esp32/wifi_config.example.py esp32/wifi_config.py     (Windows: copy)
```
Edit `esp32/wifi_config.py` with your own Wi-Fi name and password (this file is git-ignored, never commit it). Then upload `esp32/main.py` and `esp32/wifi_config.py` to the board with Thonny and run it. The Thonny console should print `WiFi OK` and `MQTT OK`.

**4. Run the Python backend**
```
uv run src/mqtt_backend.py
```
It asks for the safe distance (press Enter for the default 45 cm), then reads each distance sent by the ESP32, decides the status, and sends LED and buzzer commands back. Logs are saved to `data/log.csv` and `data/log.json` every 10 readings and when you stop with `Ctrl + C`.

To try the logic without any hardware (simulated data):
```
uv run src/main.py
```

**5. Import the Node-RED flow**
Open Node-RED, go to Menu → Import, select `node-red/flow.json`, click Deploy, then open the dashboard at `http://localhost:1880/ui`.

**6. (Optional) Run the camera program**
```
uv run src/camera_main.py
```
It opens the laptop webcam, detects face presence, eye visibility, posture, and screen time, prints the status every second, and publishes it to `deskguard/115-1/D1529760/camera`. Press `q` in the camera window to stop. To test the break reminder quickly, set `BREAK_AFTER_SEC` (default 1200 seconds), for example in PowerShell: `$env:BREAK_AFTER_SEC="20"`. The camera program is independent from the ESP32: it runs without the board, and the board runs without the camera.

**7. Test it**
Move your hand toward the sensor and watch the LED change.

| Distance (safe = 45 cm) | Status | RGB LED | Buzzer |
| :--- | :--- | :--- | :--- |
| above 55 cm | `ok` | green | off |
| 45 to 55 cm | `near` | blue | off |
| below 45 cm | `too_close` | red (blinking) | beeps |
| outside 2 to 400 cm, or no reading | `out_of_range` / `invalid_reading` | off | off |

Optional environment variables
| Variable | Default |
| :--- | :--- |
| `MQTT_BROKER` | `mqtt.clearsky.idv.tw` |
| `MQTT_PORT` | `1883` |
| `MQTT_PREFIX` | `deskguard/115-1/D1529760` |
| `MQTT_USER`, `MQTT_PASSWORD` | not set |


7. Problem and Future Development

Known issues:
- A lots of specification, need to read the project's slide carefully.
- The code a little bit hard, let AI help me to understand the code.
- Missing project specs detail, let AI search a missing information for me.
- Lack of time, need to focus. 
- The camera program uses OpenCV Haar cascades, so it only tells whether the eyes are visible, not where the user is looking. Dim light, glasses, or a tilted face reduce accuracy.
- Posture is estimated from face size and position with fixed thresholds that may need tuning for each desk and webcam.
- The camera status is not yet connected to the LED and buzzer, which still react only to the ultrasonic distance.
- opencv-python is pinned below version 5 because version 5.0 does not ship the face detection model files.

Future development:
- Add a AI Agent to autommation the programs.
- Add a battery and charge system.
- Add a storage integrations
- Add a website
- Let the camera status control the LED and buzzer (for example, a yellow LED on break_reminder).
- Replace the Haar cascades with landmark-based detection for real gaze tracking.

8. Use of AI

Gemini:
- Provided clear, detailed explanations of the project and helped review overlooked details.
- Assisted in creating a structured project plan.
- Generated visual diagrams for the system architecture, topic tables, and wiring tables.
- Translated the README into multiple languages (Indonesian, English, and Chinese).
- Assisted in generating multilingual subtitles for the project video.
- Helped debug and resolve errors encountered during development.

Claude:
- Generated the device-related code.
- Explained the logic and structure of the generated code.

My Modifications & Contributions:
- Adjusted the safe operating range for the device.
- Updated and customized code variables.
- Fine-tuned code parameters to fit project requirements.
- Implemented further code modifications based on my own technical knowledge.