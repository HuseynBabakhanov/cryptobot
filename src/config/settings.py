"""Application settings and environment helpers."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import os


def _load_env_file(env_file: Path) -> None:
    """Load key=value pairs from *env_file* into ``os.environ``.

    The function is intentionally lightweight to avoid introducing an extra
    dependency on ``python-dotenv`` while still supporting local development
    workflows.
    """
    if not env_file.exists():
        return

    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


@dataclass(frozen=True)
class Settings:
    """Simple settings container with sane defaults for the bot."""

    binance_api_key: Optional[str] = None
    binance_api_secret: Optional[str] = None
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    poll_interval_seconds: int = 60
    min_liquidity_usdt: float = 300_000_000.0

    @classmethod
    def from_env(cls, env_file: Optional[Path] = None) -> "Settings":
        """Instantiate settings using environment variables and optional ``.env``."""
        if env_file is None:
            env_file = Path.cwd() / ".env"
        _load_env_file(env_file)

        return cls(
            binance_api_key=os.environ.get("BINANCE_API_KEY"),
            binance_api_secret=os.environ.get("BINANCE_API_SECRET"),
            telegram_bot_token=os.environ.get("TELEGRAM_BOT_TOKEN"),
            telegram_chat_id=os.environ.get("TELEGRAM_CHAT_ID"),
            poll_interval_seconds=int(os.environ.get("POLL_INTERVAL_SECONDS", "60")),
            min_liquidity_usdt=float(os.environ.get("MIN_LIQUIDITY_USDT", "300000000")),
        )


settings = Settings.from_env()
