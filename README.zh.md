# 115-1_FinalProject_D1529760_-郭彥均 

[Bahasa Indonesia](README.md) | [English](README.en.md) | [繁體中文](README.zh.md)

# DeskGuard Partner

DeskGuard Partner 是一個偵測使用筆電時的動作、螢幕使用時間與活動狀態的程式，能辨識可能對我們造成負面影響的動作，並發出提醒。

1. 為什麼

（使用者故事）
身為一名[資訊工程系學生]，特別是 AI 領域，我意識到自己花了大量時間待在電腦螢幕前。許多作業、考試與練習都要求我們持續留在螢幕前。[然而，長時間待在螢幕前的副作用可能非常有害，從姿勢不良、視力疲勞到持續盯著螢幕帶來的壓力都有。] 因此，我想製作一個裝置，[能偵測螢幕與眼睛之間的安全觀看距離、提醒螢幕使用時長，並提供額外功能，例如偵測眼球移動、使用者姿勢與使用者活動的專注模式]。

2. 如何做

當然，我們需要清楚的流程與階段，工作才不會亂。我想製作的裝置工作流程如下：


    HC-SR04 (5V) → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker (deskguard/115-1/D1529760/...) → Python Backend (src/: sessions, screen time, CSV/JSON logs) & Node-RED Dashboard + Software-Only Features (eye movement detection, focus mode, posture/activity)


為了完成這個專案，我將過程拆分為幾個里程碑：

- M1：設計計畫、資料流、裝置接線與程式架構。
- M2：依據專案需求列出必備功能、條件與必要元件。
- M3：組裝硬體並連接電腦，先用簡單程式測試。
- M4：在已連接硬體的同時撰寫程式、實作邏輯，並連接 MQTT 與 Node-RED。
- M5：測試程式並除錯任何問題。

本專案的 MVP（最小可行性產品）是確保程式能偵測所有必要功能（例如距離、活動與使用者姿勢），產生提醒與蜂鳴器聲響等輸出，並在單次工作階段內記錄資料。

我計畫新增的未來功能是資料庫整合，而沒有將它納入 MVP 的原因是目前對該領域的知識仍有限。

3. 什麼

所需硬體與工具：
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
- Thonny & MicroPython
- Canva
- Notes

接線表：
![Wiring Table](docs/wiring_table.png)

| Component | Component Pin / Signal | ESP32 Pin / Power | Notes / Direction |
| :--- | :--- | :--- | :--- |
| **HC-SR04 Ultrasonic** | `VCC` | `5V` | 感測器供電 |
| **HC-SR04 Ultrasonic** | `TRIG` / `ECHO` | `GPIO 25`, `GPIO 26` | 測距線路（請在 `esp32/main.py` 確認腳位順序） |
| **HC-SR04 Ultrasonic** | `GND` | `GND` | 共地 |
| **Passive Buzzer** | `+` / Signal | `GPIO 4` | PWM 音效提醒 |
| **Passive Buzzer** | `-` / `GND` | `GND` | 共地 |
| **RGB LED (Red)** | `R` | `GPIO 32` | 經由限流電阻 |
| **RGB LED (Green)** | `G` | `GPIO 33` | 經由限流電阻 |
| **RGB LED (Blue)** | `B` | `GPIO 27` | 經由限流電阻 |
| **RGB LED** | Common (`CA` / `CC`) | `3V3` (CA) or `GND` (CC) | 依共陽極／共陰極類型搭配 |

4. 在哪裡

架構與 MQTT 主題表：

![Architecture](docs/architecture.png)
![MQTT Topics](docs/mqtt_topics.png)
[docs/topics.md](docs/topics.md)

- MQTT Broker: mqtt.clearsky.idv.tw
- Topic format: deskguard/115-1/D1529760/<device>

在 `hcsr04` 使用 QoS 0/1 可在週期性超音波讀取延遲與傳遞可靠性之間取得平衡，而 `esp32` 使用 QoS 1 與 retain 可讓新連線的用戶端取得最新狀態；`buzzer` 與 `rgb` 指令使用 QoS 1 且不設 retain，避免重新連線後自動重播短暫動作。

當 Wi-Fi 或 `clearsky.idv.tw` broker 斷線時，ESP32 與 Python 後端會進行漸進式重新連線，並仰賴 LWT／保留狀態標示離線；同時過濾無效或超出範圍的感測器讀值，並透過例外處理與本機緩衝保護 CSV/JSON 日誌，避免程式凍結。

5. 證明

文件與測試案例：
- [video/demo.mp4](video/demo.mp4)
- ![Case Study](docs/studycase.png)