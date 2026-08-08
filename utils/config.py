from __future__ import annotations

from dataclasses import dataclass
import os

DEFAULT_BASE_URL = "https://qae-assignment-tau.vercel.app"
DEFAULT_USER_ID = "candidate-G9usJXBC4Z"


def _as_bool(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _optional(value: str | None) -> str | None:
    """Treat a blank or whitespace-only env var as unset."""
    if value is None:
        return None
    return value.strip() or None


@dataclass(frozen=True, slots=True)
class AppConfig:
    base_url: str
    user_id: str
    headless: bool
    api_timeout: float
    ui_timeout: float
    chrome_binary: str | None = None

    @classmethod
    def from_env(cls) -> "AppConfig":
        return cls(
            base_url=os.getenv("BETTING_APP_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
            user_id=os.getenv("BETTING_APP_USER_ID", DEFAULT_USER_ID),
            headless=_as_bool(os.getenv("BETTING_HEADLESS"), default=True),
            api_timeout=float(os.getenv("BETTING_API_TIMEOUT", "15")),
            # The app delays placement by 1-4s on purpose before the receipt
            # resolves, so the UI timeout has to comfortably clear that.
            ui_timeout=float(os.getenv("BETTING_UI_TIMEOUT", "20")),
            # None on purpose. Selenium locates Chrome itself on macOS, Linux and
            # CI images; only set BETTING_CHROME_BINARY when Chrome is installed
            # somewhere non-standard.
            chrome_binary=_optional(os.getenv("BETTING_CHROME_BINARY")),
        )

    @property
    def app_url(self) -> str:
        return f"{self.base_url}/?user-id={self.user_id}"
