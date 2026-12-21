# 115-1_FinalProject_D1529760_-郭彥均 

[Bahasa Indonesia](README.md) | [English](README.en.md) | [繁體中文](README.zh.md)

# DeskGuard Partner

DeskGuard Partner is a program that detects movement, screen time, and activity while using a laptop, identifies movements that could negatively affect us, and issues alerts.

1. Why

(User Story)
As a [computer science student], specifically in AI, I realize that I spend a lot of time in front of a computer screen. Many assignments, exams, and practice sessions require us to stay in front of the screen. [However, the side effects of spending time in front of a screen can be very harmful, ranging from posture issues and vision strain to stress from staring at the screen continuously.] Therefore, I want to build a device that [can detect a safe viewing distance between the screen and the eyes, remind me of screen time duration, and offer extra features such as a focus mode that detects eye movement, user posture, and user activity].

2. How

Of course, we need a clear flow and stages so our work does not become messy. The workflow of the device I want to build is as follows:


    HC-SR04 (5V) → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker (deskguard/115-1/D1529760/...) → Python Backend (src/: sessions, screen time, CSV/JSON logs) & Node-RED Dashboard + Software-Only Features (eye movement detection, focus mode, posture/activity)


To complete this project, I broke the process down into several milestones:

- M1: Design the plan, data flow, device wiring, and code structure.
- M2: List the required features, criteria, and mandatory components according to the project requirements.
- M3: Assemble the hardware, connect it to the computer, and test with simple code first.
- M4: Build the code alongside the connected hardware, implement the logic, and connect to MQTT and Node-RED.
- M5: Test the program and debug any issues.

The MVP (Minimum Viable Product) for this project is ensuring the program can detect all required features—such as distance, activity, and user posture produce outputs like alerts and buzzer sounds, and log data within a single session.

The future feature I plan to add is database integration, and the reason I excluded it from the MVP is my limited knowledge of that topic so far. I have a plan to add AI Agent to automatation the program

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

7. Problem and Future Development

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