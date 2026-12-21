from typing import Any


def read_hcsr04(raw_distance_cm: Any, safe_cm: float = 50.0) -> dict[str, Any]:
    #read sensor hcsr04 distance in cm, return dict with status
    try:
        dist = float(raw_distance_cm)
        if not (2.0 <= dist <= 400.0):
            return {"device": "hcsr04", "distance_cm": None, "status": "out_of_range"}
        if dist < safe_cm:
            status = "too_close"
        else:
            status = "ok"
        return {"device": "hcsr04", "distance_cm": round(dist, 2), "status": status}
    except (TypeError, ValueError):
        return {"device": "hcsr04", "distance_cm": None, "status": "invalid_reading"}

def read_buzzer_state(alert_active: bool, pattern: str = "short_beep") -> dict[str, Any]:
    #formulate payload for passive buzzer status/command (GPIO 4)
    if not alert_active:
        return {"device": "buzzer", "action": "off", "pattern": "none"}
    return {"device": "buzzer", "action": "alert", "pattern": pattern}

def read_hcsr04(raw_distance_cm: Any, safe_cm: float = 45.0, warn_margin_cm: float = 10.0) -> dict[str, Any]:
    #Read sensor hcsr04 distance in cm, return dict with status considering safe and warning margins.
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