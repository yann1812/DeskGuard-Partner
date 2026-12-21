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

我計畫新增的未來功能是資料庫整合，而沒有將它納入 MVP 的原因是目前對該領域的知識仍有限。我計畫加入 AI 代理（AI Agent），以實現程式的自動化。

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
- Thonny & MicroPython / VS Code (我用VS Code)
- Canva
- Notes

接線表：
![Wiring Table](docs/wiring_table.png)

| 元件 | 元件腳位 / 信號 | ESP32 GPIO / 腳位 | 電壓 | 備註 / 建議 |
| :--- | :--- | :--- | :--- | :--- |
| **HC-SR04 超音波測距感測器** | `VCC` | `VIN (5V)` | `5.0 V` | 由 USB 腳位供電 |
| **HC-SR04 超音波測距感測器** | `ECHO` | `GPIO 25` | `5.0 V → 3.3 V` | 需使用分壓電路（5V 轉 3.3V） |
| **HC-SR04 超音波測距感測器** | `TRIG` | `GPIO 26` | `3.3 V / 5.0 V` | 觸發脈衝輸出 |
| **HC-SR04 超音波測距感測器** | `GND` | `GND` | `0 V (Ground)` | 共地 |
| **被動式蜂鳴器** | `VCC` | `3V3` | `3.3 V` | 3.3V 電源軌 |
| **被動式蜂鳴器** | `I/O (信號)` | `GPIO 4` | `3.3 V` | PWM 音調信號（請確認 active-low 邏輯） |
| **被動式蜂鳴器** | `GND` | `GND` | `0 V (Ground)` | 共地 |
| **RGB LED** | `RED` | `GPIO 34` | `3.3 V` | 警告：GPIO 34 僅支援輸入！（請加電阻） |
| **RGB LED** | `GREEN` | `GPIO 35` | `3.3 V` | 警告：GPIO 35 僅支援輸入！（請加電阻） |
| **RGB LED** | `BLUE` | `GPIO 32` | `3.3 V` | 請使用限流電阻 |
| **RGB LED** | `GND (-)` | `GND` | `0 V (Ground)` | 共陰極接至接地 |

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

8. 人工智慧應用

Gemini:
- 提供更清晰、詳細的專案說明，並協助檢查遺漏的細節。
- 協助制定結構化的專案計畫。
- 生成系統架構圖、主題表（Topics Table）及接線表（Wiring Table）。
- 將 README 翻譯成多種語言（印尼文、英文、中文）。
- 在製作專案影片時，協助生成多語言字幕。
- 協助除錯並解決開發過程中遇到的問題。

Claude:
- 編寫與硬體設備相關的程式碼。
- 解釋所生成程式碼的邏輯與結構。

我的修改與貢獻:
- 調整了設備的安全運作範圍。
- 更新並自訂了程式碼中的變數。
- 調整了程式碼參數以符合專案需求。
- 根據個人的技術知識對程式碼進行了進一步的修改。