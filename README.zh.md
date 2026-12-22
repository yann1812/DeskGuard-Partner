# 115-1_FinalProject_D1529760_-郭彥均 

[English](README.md) | [Bahasa Indonesia](README.id.md) | [繁體中文](README.zh.md)

# DeskGuard Partner

DeskGuard Partner 是一個偵測使用筆電時的動作、螢幕使用時間與活動狀態的程式，能辨識可能對我們造成負面影響的動作，並發出提醒。

1. 為什麼

（使用者故事）
身為一名[資訊工程系學生]，特別是 AI 領域，我意識到自己花了大量時間待在電腦螢幕前。許多作業、考試與練習都要求我們持續留在螢幕前。[然而，長時間待在螢幕前的副作用可能非常有害，從姿勢不良、視力疲勞到持續盯著螢幕帶來的壓力都有。] 因此，我想製作一個裝置，[能偵測螢幕與眼睛之間的安全觀看距離、提醒螢幕使用時長，並提供額外功能，例如偵測眼球移動、使用者姿勢與使用者活動的專注模式]。

2. 如何做

當然，我們需要清楚的流程與階段，工作才不會亂。我想製作的裝置工作流程如下：


    HC-SR04 (5V) → ESP32 (MicroPython, Buzzer & RGB LED) → MQTT Broker (deskguard/115-1/D1529760/...) → Python Backend (src/: sessions, CSV/JSON logs) & Camera Program (src/camera_main.py: presence, eye visibility, posture, screen time) & Node-RED Dashboard


為了完成這個專案，我將過程拆分為幾個里程碑：

- M1：設計計畫、資料流、裝置接線與程式架構。
- M2：依據專案需求列出必備功能、條件與必要元件。
- M3：組裝硬體並連接電腦，先用簡單程式測試。
- M4：在已連接硬體的同時撰寫程式、實作邏輯，並連接 MQTT 與 Node-RED。
- M5：測試程式並除錯任何問題。

此 MVP（最小可行性產品）利用超音波感測器偵測螢幕距離，透過 LED 燈與蜂鳴器發出警示，並記錄單次使用期間的數據。此外，另設有一套攝影機程式，負責偵測使用者是否在場、眼睛是否可見、姿勢狀態以及螢幕使用時間。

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
- Laptop webcam
- OpenCV (opencv-python)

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
| **RGB LED** | `RED` | `GPIO 27` | `3.3 V` | 請使用限流電阻 |
| **RGB LED** | `GREEN` | `GPIO 14` | `3.3 V` | 請使用限流電阻 |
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

6. 使用與執行指南

環境需求
- Python 3.11 以上與 [uv](https://docs.astral.sh/uv/)
- 已安裝 MicroPython 與 `umqtt.simple` 的 ESP32（若尚未安裝，請在開發板上執行 `import mip; mip.install("umqtt.simple")`）
- Thonny（用於將檔案上傳到 ESP32）
- 已安裝 Dashboard 節點的 Node-RED

步驟

**1. 下載專案並安裝相依套件**
```
git clone https://github.com/<你的使用者名稱>/<儲存庫名稱>.git
cd <儲存庫名稱>
uv sync
```

**2. 依照第 3 節的接線表組裝硬體。**

**3. 設定並上傳 ESP32 程式**
```
cp esp32/wifi_config.example.py esp32/wifi_config.py     (Windows: copy)
```
將 `esp32/wifi_config.py` 改成你自己的 Wi-Fi 名稱與密碼（此檔案已列入 `.gitignore`，請勿提交）。接著用 Thonny 將 `esp32/main.py` 與 `esp32/wifi_config.py` 上傳到開發板並執行。Thonny 主控台會顯示 `WiFi OK` 與 `MQTT OK`。

**4. 執行 Python 後端**
```
uv run src/mqtt_backend.py
```
程式會詢問安全距離（直接按 Enter 使用預設的 45 公分），然後讀取 ESP32 傳來的每一筆距離、判斷狀態，並將 LED 與蜂鳴器的指令傳回。日誌會每 10 筆資料儲存一次到 `data/log.csv` 與 `data/log.json`，並在按下 `Ctrl + C` 停止時再儲存一次。

若想在完全沒有硬體的情況下測試邏輯（模擬資料）：
```
uv run src/main.py
```

**5. 匯入 Node-RED 流程**
開啟 Node-RED，選擇 Menu → Import，選取 `node-red/flow.json`，按下 Deploy，然後在 `http://localhost:1880/ui` 開啟儀表板。

**6. （選用）執行攝影機程式**
```
uv run src/camera_main.py
```
此程式會開啟筆電的網路攝影機，偵測人臉、眼睛是否可見、姿勢以及螢幕使用時間；它會每秒輸出狀態，並將資料發布至 `deskguard/115-1/D1529760/camera`。在攝影機視窗中按下 `q` 鍵即可停止執行。若想快速測試休息提醒功能，可設定 `BREAK_AFTER_SEC` 參數（預設為 1200 秒）；例如在 PowerShell 中可執行：`$env:BREAK_AFTER_SEC="20"`。攝影機程式與 ESP32 相互獨立：即使沒有開發板，程式也能運作；反之，開發板運作時也不需依賴攝影機。

**7. 進行測試**
將手移向感測器，觀察 LED 燈的變化。

| 距離（安全距離 = 45 公分） | 狀態 | RGB LED | 蜂鳴器 |
| :--- | :--- | :--- | :--- |
| 大於 55 公分 | `ok` | 綠色 | 關閉 |
| 45 到 55 公分 | `near` | 藍色 | 關閉 |
| 小於 45 公分 | `too_close` | 紅色（閃爍） | 鳴叫 |
| 超出 2 到 400 公分，或沒有讀數 | `out_of_range` / `invalid_reading` | 熄滅 | 關閉 |

環境變數（選用）
| 變數 | 預設值 |
| :--- | :--- |
| `MQTT_BROKER` | `mqtt.clearsky.idv.tw` |
| `MQTT_PORT` | `1883` |
| `MQTT_PREFIX` | `deskguard/115-1/D1529760` |
| `MQTT_USER`、`MQTT_PASSWORD` | 未設定 |

7. 問題與進一步發展

已知問題：
- 規格繁多，需仔細研讀專案簡報。
- 程式碼較為複雜，需借助 AI 協助理解。
- 專案規格細節有缺漏，需透過 AI 協助搜尋遺漏資訊。
- 時間緊迫，必須專注執行。
- 攝影機程式採用 OpenCV 的 Haar 特徵級聯（Haar cascades）技術，因此僅能判斷眼睛是否可見，無法偵測使用者的視線方向。若環境光線昏暗、使用者配戴眼鏡或臉部呈現傾斜角度，皆會降低偵測準確度。
- 系統是根據臉部的大小與位置來推估姿勢，並採用固定的閾值（thresholds）；這些閾值可能需針對不同的桌面環境與網路攝影機進行調整。
- 目前攝影機的狀態尚未與 LED 燈及蜂鳴器連動；這些元件目前僅會根據超音波測距的結果做出反應。
- `opencv-python` 的版本被鎖定在 5.0 以下，因為 5.0 版並未包含臉部偵測的模型檔案。

未來開發方向：
- 導入 AI 代理（AI Agent）以實現程式自動化。
- 加入電池與充電系統。
- 整合儲存功能。
- 建置網站。
- 讓相機狀態控制 LED 燈與蜂鳴器（例如在「休息提醒」時亮起黃色 LED 燈）。
- 將 Haar 特徵分類器（Haar cascades）替換為基於特徵點（landmark）的偵測方式，以實現真正的視線追蹤。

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