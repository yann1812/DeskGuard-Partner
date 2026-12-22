import json
import os
import shutil
import tempfile
import time
from pathlib import Path

import cv2

try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None

BROKER = os.getenv("MQTT_BROKER", "mqtt.clearsky.idv.tw")
PORT = int(os.getenv("MQTT_PORT", "1883"))
PREFIX = os.getenv("MQTT_PREFIX", "deskguard/115-1/D1529760")
BREAK_AFTER_SEC = int(os.getenv("BREAK_AFTER_SEC", "1200"))  # break reminder after 20 minutes

TOO_CLOSE_RATIO = 0.45   # face wider than 45% of the frame = too close to the screen
SLOUCH_RATIO = 0.60      # face center lower than 60% of the frame height = slouching
PRESENCE_TIMEOUT = 3.0   # seconds without a face before the user counts as away
EYES_TIMEOUT = 2.0       # seconds without eyes before the user counts as distracted


def load_cascade(name):
    # Load one OpenCV cascade; copy it to the temp folder first if the path has non-ASCII characters (OpenCV cannot open those on Windows)
    source = Path(cv2.data.haarcascades) / name
    if not source.exists():
        raise RuntimeError(f"Cascade file not found: {source}")
    path = source
    if not str(source).isascii():
        path = Path(tempfile.gettempdir()) / name
        shutil.copyfile(source, path)
    if not str(path).isascii():
        raise RuntimeError("Move the project to a folder whose path has only English letters and digits.")
    cascade = cv2.CascadeClassifier(str(path))
    if cascade.empty():
        raise RuntimeError(f"OpenCV could not load {name}.")
    return cascade


def load_detectors():
    # Load the face and eye Haar cascades that ship with OpenCV
    return load_cascade("haarcascade_frontalface_default.xml"), load_cascade("haarcascade_eye.xml")


def detect_face(gray, face_cascade):
    # Return the largest face as (x, y, w, h), or None if no face is found
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return int(x), int(y), int(w), int(h)


def count_eyes(gray, face_box, eye_cascade):
    # Count the eyes found in the upper half of the face
    x, y, w, h = face_box
    roi = gray[y : y + h // 2, x : x + w]
    eyes = eye_cascade.detectMultiScale(roi, scaleFactor=1.1, minNeighbors=5, minSize=(w // 8, w // 8))
    return len(eyes)


def classify_posture(face_box, frame_shape):
    # Classify posture as too_close, slouching, or good from the face size and position
    x, y, w, h = face_box
    frame_h, frame_w = frame_shape[:2]
    if w / frame_w > TOO_CLOSE_RATIO:
        return "too_close"
    if (y + h / 2) / frame_h > SLOUCH_RATIO:
        return "slouching"
    return "good"


def build_status(present, eyes_open, posture, screen_time_sec):
    # Build the status payload: focus mode, posture, and the alert to raise
    if not present:
        focus_mode = "away"
    elif not eyes_open:
        focus_mode = "distracted"
    else:
        focus_mode = "active"

    if screen_time_sec >= BREAK_AFTER_SEC:
        alert = "break_reminder"
    elif present and posture in ("too_close", "slouching"):
        alert = "bad_posture"
    else:
        alert = "none"

    return {
        "device": "camera",
        "present": present,
        "posture": posture if present else "unknown",
        "eyes_open": eyes_open,
        "focus_mode": focus_mode,
        "screen_time_sec": int(screen_time_sec),
        "alert": alert,
    }


def connect_mqtt():
    # Connect to the broker, or return None so the camera still works without MQTT
    if mqtt is None:
        print("paho-mqtt is not installed, running without MQTT.")
        return None
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.connect(BROKER, PORT, keepalive=30)
        client.loop_start()
        return client
    except OSError as exc:
        print(f"MQTT unavailable ({exc}), running without it.")
        return None


def main() -> None:
    # Read the webcam, update the status every second, print it, and publish it to MQTT
    try:
        face_cascade, eye_cascade = load_detectors()
    except RuntimeError as exc:
        print(exc)
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not found. Check that no other app is using it.")
        return

    client = connect_mqtt()
    last_face = last_eyes = float("-inf")
    posture = "unknown"
    screen_time = 0.0
    last_tick = last_publish = time.monotonic()
    show_window = True

    while True:
        ok, frame = cap.read()
        if not ok:
            print("Cannot read a frame from the camera.")
            break

        now = time.monotonic()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        face = detect_face(gray, face_cascade)
        if face is not None:
            last_face = now
            posture = classify_posture(face, frame.shape)
            if count_eyes(gray, face, eye_cascade) > 0:
                last_eyes = now

        present = now - last_face < PRESENCE_TIMEOUT
        eyes_open = now - last_eyes < EYES_TIMEOUT
        if present:
            screen_time += now - last_tick
        last_tick = now

        if now - last_publish >= 1.0:
            last_publish = now
            status = build_status(present, eyes_open, posture, screen_time)
            print(f"Focus: {status['focus_mode']} | Posture: {status['posture']} | "
                  f"Screen time: {status['screen_time_sec']} s | Alert: {status['alert']}")
            if client is not None:
                client.publish(f"{PREFIX}/camera", json.dumps(status), qos=0)

        if show_window:
            if face is not None:
                x, y, w, h = face
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            try:
                cv2.imshow("DeskGuard camera (press q to quit)", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            except cv2.error:
                print("No display available, running without a window (Ctrl + C to stop).")
                show_window = False

    cap.release()
    cv2.destroyAllWindows()
    if client is not None:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()