import json
import os
import base64
from pathlib import Path
from dataclasses import dataclass, field


APP_DIR = Path(os.environ.get("APPDATA", Path.home())) / "DeepSeekMonitor"
CONFIG_FILE = APP_DIR / "config.json"


@dataclass
class AppConfig:
    api_key: str = ""
    refresh_interval_min: int = 30
    low_balance_threshold: float = 1.0
    auto_start: bool = False
    _encrypted_key: str = field(default="", repr=False)

    @property
    def has_api_key(self) -> bool:
        return bool(self.api_key)


def _simple_encrypt(text: str) -> str:
    if not text:
        return ""
    return base64.b64encode(text.encode()).decode()


def _simple_decrypt(text: str) -> str:
    if not text:
        return ""
    return base64.b64decode(text.encode()).decode()


def load_config() -> AppConfig:
    if not CONFIG_FILE.exists():
        return AppConfig()

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return AppConfig()

    config = AppConfig(
        refresh_interval_min=data.get("refresh_interval_min", 30),
        low_balance_threshold=data.get("low_balance_threshold", 1.0),
        auto_start=data.get("auto_start", False),
    )

    encrypted_key = data.get("api_key_encrypted", "")
    if encrypted_key:
        config.api_key = _simple_decrypt(encrypted_key)
    else:
        config.api_key = data.get("api_key", "")

    return config


def save_config(config: AppConfig) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)

    data = {
        "api_key_encrypted": _simple_encrypt(config.api_key),
        "refresh_interval_min": config.refresh_interval_min,
        "low_balance_threshold": config.low_balance_threshold,
        "auto_start": config.auto_start,
    }

    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
