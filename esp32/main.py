import json, time, network
from machine import PWM, Pin, time_pulse_us
from umqtt.simple import MQTTClient

import wifi_config as cfg

PREFIX = "deskguard/115-1/D1529760"
T_HCSR04 = PREFIX + "/hcsr04"
T_ESP32 = PREFIX + "/esp32"
T_BUZZER = PREFIX + "/buzzer"
T_RGB = PREFIX + "/rgb"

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

# ---- Status LED (diubah oleh perintah MQTT) ----
rgb_mode = "solid"
rgb_color = "off"
rgb_brightness = 0.6
blink_on = True


def measure_cm():
    """Ukur jarak HC-SR04 (cm). None kalau gagal/timeout."""
    TRIG.value(0)
    time.sleep_us(2)
    TRIG.value(1)
    time.sleep_us(10)
    TRIG.value(0)
    t = time_pulse_us(ECHO, 1, 30000)  # -1/-2 kalau timeout
    if t < 0:
        return None
    return round(t * 0.0343 / 2, 2)


def apply_rgb():
    r, g, b = COLORS.get(rgb_color, (0, 0, 0))
    on = rgb_mode != "blink" or blink_on
    scale = rgb_brightness if on else 0
    for key, val in zip("rgb", (r, g, b)):
        RGB[key].duty_u16(int(val * scale * 65535))


def beep(pattern):
    for length in BEEPS.get(pattern, BEEPS["short_beep"]):
        BUZZER.duty_u16(32768)
        time.sleep(length)
        BUZZER.duty_u16(0)
        time.sleep(0.1)


def on_message(topic, msg):
    """Dipanggil otomatis saat ada pesan di topik yang di-subscribe."""
    global rgb_mode, rgb_color, rgb_brightness
    try:
        data = json.loads(msg)
    except ValueError:
        return
    topic = topic.decode()

    if topic == T_RGB:
        rgb_mode = data.get("mode", "solid")
        rgb_color = data.get("color", "off")
        rgb_brightness = max(0.0, min(1.0, float(data.get("brightness", 0.6))))
    elif topic == T_BUZZER and data.get("action") == "alert":
        beep(data.get("pattern", "short_beep"))


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Menyambung WiFi...")
        wlan.connect(cfg.WIFI_SSID, cfg.WIFI_PASSWORD)
        t0 = time.ticks_ms()
        while not wlan.isconnected():
            if time.ticks_diff(time.ticks_ms(), t0) > 15000:
                raise OSError("WiFi timeout")
            time.sleep(0.5)
    print("WiFi OK:", wlan.ifconfig()[0])


def connect_mqtt():
    client = MQTTClient(
        "deskguard-D1529760",
        cfg.BROKER,
        port=cfg.PORT,
        user=cfg.MQTT_USER,
        password=cfg.MQTT_PASSWORD,
        keepalive=30,
    )
    # LWT: kalau ESP32 mati mendadak, broker otomatis mengumumkan offline
    client.set_last_will(T_ESP32, json.dumps({"device": "esp32", "online": False}), retain=True, qos=1)
    client.set_callback(on_message)
    client.connect()
    client.subscribe(T_BUZZER, qos=1)
    client.subscribe(T_RGB, qos=1)
    client.publish(T_ESP32, json.dumps({"device": "esp32", "online": True}), retain=True, qos=1)
    print("MQTT OK")
    return client


def run():
    global blink_on
    delay = 1  # jeda coba ulang, 1 -> 2 -> 4 ... maks 30 detik (seperti backoff_sec)
    while True:
        try:
            connect_wifi()
            client = connect_mqtt()
            delay = 1
            start = time.ticks_ms()
            tick = 0
            while True:
                client.check_msg()          # cek pesan masuk (tidak menunggu)
                blink_on = not blink_on
                apply_rgb()
                if tick % 4 == 0:           # kirim jarak tiap 1 detik
                    payload = {
                        "device": "hcsr04",
                        "distance_cm": measure_cm(),
                        "elapsed_sec": time.ticks_diff(time.ticks_ms(), start) // 1000,
                    }
                    client.publish(T_HCSR04, json.dumps(payload), qos=0)
                tick += 1
                time.sleep(0.25)
        except Exception as e:
            print("Terputus:", e, "| coba lagi dalam", delay, "detik")
            time.sleep(delay)
            delay = min(delay * 2, 30)


run()