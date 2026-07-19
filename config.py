"""
Centralized configuration for the Delta Exchange TradingView bot.

All secrets and tunables are read from environment variables so the same
code can run locally (with a .env file) or on a server like Render
(with env vars set in the dashboard) without ever hardcoding keys.
"""

import os
import logging

logger = logging.getLogger(__name__)

# Load a local .env file if present (no-op in production if the file
# doesn't exist / python-dotenv isn't needed there since Render injects
# real env vars directly).
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable: {name}. "
            f"Set it in your .env file (local) or in your Render service's "
            f"Environment settings (production)."
        )
    return value


def _get_env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    try:
        return int(raw)
    except ValueError:
        raise RuntimeError(f"Environment variable {name} must be an integer, got: {raw!r}")


# ----------------- DELTA EXCHANGE CREDENTIALS -----------------
DELTA_API_KEY = _require_env("DELTA_API_KEY")
DELTA_API_SECRET = _require_env("DELTA_API_SECRET")
DELTA_BASE_URL = os.environ.get("DELTA_BASE_URL", "https://cdn-ind.testnet.deltaex.org")

# ----------------- TRADING PARAMETERS -----------------
PRODUCT_ID = _get_env_int("PRODUCT_ID", 84)
ORDER_SIZE = _get_env_int("ORDER_SIZE", 1)

# ----------------- WEBHOOK SECURITY -----------------
# TradingView alerts must include this token somewhere in the alert message
# (e.g. "BUY mysecret123") or the webhook will reject the request.
# Set this in your environment - do not hardcode it.
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")

if not WEBHOOK_SECRET:
    logger.warning(
        "WEBHOOK_SECRET is not set. Your /webhook endpoint will accept "
        "unauthenticated requests from anyone who finds the URL. "
        "Set WEBHOOK_SECRET before deploying publicly."
    )
