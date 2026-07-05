import json
from pathlib import Path

from django.conf import settings


DEFAULT_CONFIDENCE_THRESHOLD = 0.10
MIN_CONFIDENCE_THRESHOLD = 0.10
MAX_CONFIDENCE_THRESHOLD = 1.00


def _settings_path() -> Path:
    return Path(
        getattr(
            settings,
            "AI_RECOGNITION_SETTINGS_FILE",
            settings.BASE_DIR / "work" / "ai_recognition_settings.json",
        )
    )


def default_confidence_threshold() -> float:
    raw_threshold = getattr(settings, "FACE_THRESHOLD", DEFAULT_CONFIDENCE_THRESHOLD)
    threshold = raw_threshold / 100 if raw_threshold > 1 else raw_threshold
    return _clamp_threshold(threshold)


def _clamp_threshold(value: float) -> float:
    return min(MAX_CONFIDENCE_THRESHOLD, max(MIN_CONFIDENCE_THRESHOLD, float(value)))


def get_confidence_threshold() -> float:
    path = _settings_path()
    if not path.exists():
        return default_confidence_threshold()
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        return _clamp_threshold(payload.get("confidence_threshold", default_confidence_threshold()))
    except (OSError, TypeError, ValueError, json.JSONDecodeError):
        return default_confidence_threshold()


def save_confidence_threshold(value: float) -> float:
    threshold = _clamp_threshold(value)
    path = _settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({"confidence_threshold": threshold}, indent=2),
        encoding="utf-8",
    )
    return threshold


def reset_confidence_threshold() -> float:
    path = _settings_path()
    if path.exists():
        path.unlink()
    return default_confidence_threshold()
