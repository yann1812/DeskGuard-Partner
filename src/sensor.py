from typing import Any


def read_hcsr04(raw_distance_cm: Any, safe_cm: float = 45.0, warn_margin_cm: float = 10.0) -> dict[str, Any]:
    # Validate HC-SR04 distance (cm) and return its status: too_close, near, ok, out_of_range, or invalid_reading
    try:
        dist = float(raw_distance_cm)
        if not (2.0 <= dist <= 400.0):
            return {"device": "hcsr04", "distance_cm": None, "status": "out_of_range"}

        if dist < safe_cm:
            status = "too_close"
        elif dist <= safe_cm + warn_margin_cm:
            status = "near"
        else:
            status = "ok"

        return {"device": "hcsr04", "distance_cm": round(dist, 2), "status": status}
    except (TypeError, ValueError):
        return {"device": "hcsr04", "distance_cm": None, "status": "invalid_reading"}


def read_buzzer_state(alert_active: bool, pattern: str = "short_beep") -> dict[str, Any]:
    # Build the passive buzzer command payload (alert or off)
    if not alert_active:
        return {"device": "buzzer", "action": "off", "pattern": "none"}
    return {"device": "buzzer", "action": "alert", "pattern": pattern}


def read_rgb_state(status: str, brightness: float = 0.9) -> dict[str, Any]:
    # Build the RGB LED payload: red = too close, blue = near, green = ok
    level = max(0.0, min(1.0, float(brightness)))
    palette = {
        "too_close": ("solid", "red"),
        "near": ("solid", "blue"),
        "ok": ("solid", "green"),
        "break_reminder": ("solid", "yellow"),
    }
    mode, color = palette.get(status, ("solid", "off"))
    return {"device": "rgb", "mode": mode, "color": color, "brightness": level}