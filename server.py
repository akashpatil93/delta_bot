import logging
import os
import sys

from flask import Flask, request, jsonify

from config import WEBHOOK_SECRET
from main import handle_signal

# Force logs to stdout, unbuffered per-record, so they show up in Render's
# log stream regardless of how many gunicorn workers are running.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
    force=True,
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route('/', methods=['GET'])
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint for Render / uptime monitors."""
    return jsonify({"status": "ok"})


def _check_secret(provided: str) -> bool:
    """Constant-ish check; if no secret is configured, allow (with a warning
    already logged at startup in config.py)."""
    if not WEBHOOK_SECRET:
        return True
    return provided == WEBHOOK_SECRET


@app.route('/webhook', methods=['POST'])
@app.route('/webhook/<secret>', methods=['POST'])
def webhook(secret=None):
    # ----------------- WEBHOOK AUTH -----------------
    # The secret lives in the URL path, e.g.:
    #   https://your-service.onrender.com/webhook/<WEBHOOK_SECRET>
    # This is set once when you configure the TradingView alert's webhook
    # URL, so it can't drift out of sync with the alert's Message text.
    # A ?secret=... query param is also accepted as a fallback.
    provided = secret or request.args.get("secret", "")
    if not _check_secret(provided):
        logger.warning("Rejected webhook call: missing/invalid secret in URL")
        return jsonify({"status": "error", "message": "unauthorized"}), 401

    # TradingView Pine v5 alert() sends plain text, e.g. "BUY" or "SELL"
    raw_signal = request.data.decode("utf-8").strip()

    logger.info("Alert received: %s", raw_signal)

    if not raw_signal:
        return jsonify({"status": "error", "message": "empty payload"}), 400

    handle_signal(raw_signal)

    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
