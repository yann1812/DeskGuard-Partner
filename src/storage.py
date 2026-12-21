import csv, json
from pathlib import Path
from typing import Any

FIELDNAMES = ["distance_cm", "status", "rgb_color", "buzzer_action"]

def backoff_sec(attempt: int, max_attempt: int, base_sec: float = 1.0, cap_sec: float = 30.0) -> list[float]:
    #Count exponential backoff delays in seconds, capped at cap_sec, for a given attempt number.
    if max_attempt <= 0 or attempt > max_attempt:
        return []
    delay = min(cap_sec, base_sec * (2 ** (attempt - 1)))
    return [delay] + backoff_sec(attempt + 1, max_attempt, base_sec, cap_sec)


def save_logs(
    rows: list[dict[str, Any]],
    out_dir: Path = Path("data"),
    pending_buffer: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    #Save logs to CSV and JSON files, merging with any pending buffer if provided.
    combined = list(pending_buffer or []) + list(rows)

    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        csv_path = out_dir / "log.csv"
        json_path = out_dir / "log.json"

        with csv_path.open("w", newline="", encoding="utf-8") as f_csv:
            writer = csv.DictWriter(f_csv, fieldnames=FIELDNAMES, extrasaction="ignore")
            writer.writeheader()
            for row in combined:
                writer.writerow(row)

        json_path.write_text(json.dumps(combined, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"saved": True, "count": len(combined), "buffer": []}
    except OSError as exc:
        return {"saved": False, "count": 0, "error": str(exc), "buffer": combined}