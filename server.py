import logging
import os

from flask import Flask, request, jsonify

from config import WEBHOOK_SECRET
from main import handle_signal

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route('/', methods=['GET'])
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint for Render / uptime monitors."""
    return jsonify({"status": "ok"})


@app.route('/webhook', methods=['POST'])
def webhook():
    # TradingView Pine v5 alert() sends plain text
    raw_signal = request.data.decode("utf-8").strip()

    logger.info("Alert received: %s", raw_signal)

    if not raw_signal:
        return jsonify({"status": "error", "message": "empty payload"}), 400

    # ----------------- WEBHOOK AUTH -----------------
    # If WEBHOOK_SECRET is configured, the alert message must contain it,
    # e.g. TradingView alert message set to: "BUY mysecret123"
    if WEBHOOK_SECRET:
        if WEBHOOK_SECRET not in raw_signal:
            logger.warning("Rejected webhook call: missing/invalid secret")
            return jsonify({"status": "error", "message": "unauthorized"}), 401
        raw_signal = raw_signal.replace(WEBHOOK_SECRET, "").strip()

    handle_signal(raw_signal)

    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
