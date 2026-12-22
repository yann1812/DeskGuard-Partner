import json, time, network
from machine import PWM, Pin, time_pulse_us
from umqtt.simple import MQTTClient

import wifi_config as cfg

PREFIX = "D1529760/aita/esp32"
T_HCSR04 = PREFIX + "/hcsr04"
T_ESP32 = PREFIX + "/esp32"

SAFE_CM = 45.0         # closer than this = too_close
WARN_MARGIN_CM = 10.0  # from SAFE_CM up to SAFE_CM + this = near

# status -> (LED mode, LED color, buzzer pattern or None)
STATUS_STYLE = {
    "too_close": ("blink", "red", "short_beep"),
    "near": ("solid", "blue", None),
    "ok": ("solid", "green", None),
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
BEEPS = {
    "short_beep": [0.15],
    "long_beep": [0.6],
    "double_beep": [0.15, 0.15],
}

rgb_mode = "solid"
rgb_color = "off"
rgb_brightness = 0.9
blink_on = True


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
    on = rgb_mode != "blink" or blink_on
    scale = rgb_brightness if on else 0
    for key, val in zip("rgb", (r, g, b)):
        RGB[key].duty_u16(int(val * scale * 65535))


def beep(pattern):
    """Sound the buzzer with the given pattern."""
    for length in BEEPS.get(pattern, BEEPS["short_beep"]):
        BUZZER.duty_u16(32768)
        time.sleep(length)
        BUZZER.duty_u16(0)
        time.sleep(0.1)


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
    global blink_on, rgb_mode, rgb_color
    delay = 1
    while True:
        try:
            connect_wifi()
            client = connect_mqtt()
            delay = 1
            start = time.ticks_ms()
            tick = 0
            while True:
                blink_on = not blink_on
                apply_rgb()
                if tick % 4 == 0:
                    distance = measure_cm()
                    status = classify_distance(distance)
                    rgb_mode, rgb_color, pattern = STATUS_STYLE.get(status, ("solid", "off", None))
                    payload = {
                        "device": "hcsr04",
                        "distance_cm": distance,
                        "status": status,
                        "rgb_color": rgb_color,
                        "buzzer_action": "alert" if pattern else "off",
                        "elapsed_sec": time.ticks_diff(time.ticks_ms(), start) // 1000,
                    }
                    client.publish(T_HCSR04, json.dumps(payload), qos=0)
                    print(payload)
                    if pattern:
                        beep(pattern)
                tick += 1
                time.sleep(0.25)
        except Exception as e:
            print("Unconnected:", e, "| try in", delay, "sec")
            time.sleep(delay)
            delay = min(delay * 2, 30)
run()