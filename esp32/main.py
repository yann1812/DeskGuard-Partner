import json, time, network
from machine import PWM, Pin, time_pulse_us
from umqtt.simple import MQTTClient

import wifi_config as cfg

PREFIX = "D1529760/aita/esp32"
T_SENSOR = PREFIX + "/sensor"
T_ESP32 = PREFIX + "/esp32"

SAFE_CM = 45.0         # closer than this = too_close
WARN_MARGIN_CM = 10.0  # from SAFE_CM up to SAFE_CM + this = near

REST_INTERVAL_SEC = 60 * 60  
REST_ALERT_SEC = 4         # total durasi peringatan istirahat
REST_BEEP_SEC = 0.10          # durasi bunyi buzzer sekali
PUBLISH_INTERVAL_MS = 1000   # kirim payload MQTT tiap 1 detik

# status -> (LED mode, LED color, buzzer_action)
STATUS_STYLE = {
    "too_close": ("solid", "red", "alert"),
    "near": ("solid", "blue", "off"),
    "ok": ("solid", "green", "off"),
}

# ---- Pin ----
TRIG = Pin(26, Pin.OUT)
ECHO = Pin(25, Pin.IN)
BUZZER = PWM(Pin(4), freq=2000, duty_u16=0)
RGB_PINS = {"r": 27, "g": 14, "b": 32}
RGB = {k: PWM(Pin(p), freq=1000, duty_u16=0) for k, p in RGB_PINS.items()}

COLORS = {
    "red": (1, 0, 0),
    "green": (0, 1, 0),
    "blue": (0, 0, 1),
    "yellow": (1, 1, 0),
    "off": (0, 0, 0),
}

rgb_mode = "solid"
rgb_color = "off"
rgb_brightness = 0.9


def measure_cm():
    """Return distance in cm, or None if timeout"""
    TRIG.value(0)
    time.sleep_us(2)
    TRIG.value(1)
    time.sleep_us(10)
    TRIG.value(0)
    t = time_pulse_us(ECHO, 1, 30000)
    if t < 0:
        return None
    return round(t * 0.0343 / 2, 2)


def classify_distance(distance):
    """Return too_close, near, ok, out_of_range, or invalid_reading for a distance in cm."""
    if distance is None:
        return "invalid_reading"
    if not (2.0 <= distance <= 400.0):
        return "out_of_range"
    if distance < SAFE_CM:
        return "too_close"
    if distance <= SAFE_CM + WARN_MARGIN_CM:
        return "near"
    return "ok"


def apply_rgb():
    """Set the RGB LED from the current color, mode, and brightness."""
    r, g, b = COLORS.get(rgb_color, (0, 0, 0))
    scale = rgb_brightness if rgb_mode == "solid" else 0
    for key, val in zip("rgb", (r, g, b)):
        RGB[key].duty_u16(int(val * scale * 65535))


def hsv_to_rgb(h, s=1.0, v=1.0):
    """Convert HSV (0.0-1.0) to RGB tuple (0.0-1.0)."""
    h = h % 1.0
    i = int(h * 6.0)
    f = (h * 6.0) - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    i %= 6
    if i == 0:
        return (v, t, p)
    if i == 1:
        return (q, v, p)
    if i == 2:
        return (p, v, t)
    if i == 3:
        return (p, q, v)
    if i == 4:
        return (t, p, v)
    return (v, p, q)


def step_rgb_rainbow(now_ms, start_ms):
    """Smooth rainbow cycle synced to buzzer beep intervals."""
    elapsed_ms = time.ticks_diff(now_ms, start_ms)
    hue = (elapsed_ms / 1000.0) / REST_BEEP_SEC
    r, g, b = hsv_to_rgb(hue, 1.0, rgb_brightness)
    for key, val in zip("rgb", (r, g, b)):
        RGB[key].duty_u16(int(val * 65535))


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to WiFi...")
        wlan.connect(cfg.WIFI_SSID, cfg.WIFI_PASSWORD)
        t0 = time.ticks_ms()
        while not wlan.isconnected():
            if time.ticks_diff(time.ticks_ms(), t0) > 15000:
                raise OSError("WiFi timeout")
            time.sleep(0.5)
    print("WiFi OK:", wlan.ifconfig()[0])


def connect_mqtt():
    client = MQTTClient(
        "D1529760",
        cfg.BROKER,
        port=cfg.PORT,
        user=cfg.MQTT_USER,
        password=cfg.MQTT_PASSWORD,
        keepalive=30,
    )
    # LWT
    client.set_last_will(T_ESP32, json.dumps({"device": "esp32", "online": False}), retain=True, qos=1)
    client.connect()
    client.publish(T_ESP32, json.dumps({"device": "esp32", "online": True}), retain=True, qos=1)
    print("MQTT OK")
    return client


def run():
    global rgb_mode, rgb_color
    delay = 1
    while True:
        try:
            connect_wifi()
            client = connect_mqtt()
            delay = 1
            start = time.ticks_ms()
            last_publish_ms = None
            last_rest_trigger_sec = 0
            rest_until_ms = None
            rest_start_ms = None
            next_rest_beep_ms = None
            continuous_alert = False

            while True:
                now_ms = time.ticks_ms()

                if rest_until_ms is not None:
                    if time.ticks_diff(rest_until_ms, now_ms) <= 0:
                        BUZZER.duty_u16(32768 if continuous_alert else 0)
                        rest_until_ms = None
                        rest_start_ms = None
                        next_rest_beep_ms = None
                        apply_rgb()
                    else:
                        step_rgb_rainbow(now_ms, rest_start_ms)
                        if next_rest_beep_ms is not None and time.ticks_diff(now_ms, next_rest_beep_ms) >= 0:
                            BUZZER.duty_u16(32768)
                            time.sleep(REST_BEEP_SEC)
                            BUZZER.duty_u16(0)
                            next_rest_beep_ms = time.ticks_add(now_ms, int(REST_BEEP_SEC * 1000))

                if last_publish_ms is None or time.ticks_diff(now_ms, last_publish_ms) >= PUBLISH_INTERVAL_MS:
                    last_publish_ms = now_ms
                    elapsed_sec = time.ticks_diff(now_ms, start) // 1000
                    if (
                        elapsed_sec > 0
                        and elapsed_sec % REST_INTERVAL_SEC == 0
                        and elapsed_sec != last_rest_trigger_sec
                    ):
                        last_rest_trigger_sec = elapsed_sec
                        rest_start_ms = now_ms
                        rest_until_ms = time.ticks_add(now_ms, REST_ALERT_SEC * 1000)
                        next_rest_beep_ms = now_ms

                    distance = measure_cm()
                    status = classify_distance(distance)
                    rgb_mode, rgb_color, base_action = STATUS_STYLE.get(status, ("solid", "off", "off"))
                    continuous_alert = base_action == "alert"

                    if rest_until_ms is None:
                        apply_rgb()
                        BUZZER.duty_u16(32768 if continuous_alert else 0)

                    is_rest_time = rest_until_ms is not None
                    buzzer_action = "rest_time" if is_rest_time else base_action

                    payload = {
                        "device": "hcsr04",
                        "distance_cm": distance,
                        "status": status,
                        "rgb_color": rgb_color,
                        "buzzer_action": buzzer_action,
                        "elapsed_sec": elapsed_sec,
                    }
                    client.publish(T_SENSOR, json.dumps(payload), qos=0)
                    print(payload)

                time.sleep(0.05)
        except Exception as e:
            BUZZER.duty_u16(0)
            print("Unconnected:", e, "| try in", delay, "sec")
            time.sleep(delay)
            delay = min(delay * 2, 30)


run()
