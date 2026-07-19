import logging

from delta_rest_client import DeltaRestClient, OrderType

from config import DELTA_API_KEY, DELTA_API_SECRET, DELTA_BASE_URL, PRODUCT_ID, ORDER_SIZE

logger = logging.getLogger(__name__)

# ----------------- DELTA CLIENT -----------------
delta_client = DeltaRestClient(
    base_url=DELTA_BASE_URL,
    api_key=DELTA_API_KEY,
    api_secret=DELTA_API_SECRET,
)

# Position state (VERY IMPORTANT)
current_position = None  # None | "LONG" | "SHORT"


# ----------------- FUNCTIONS -----------------

def buy():
    global current_position

    if current_position == "LONG":
        logger.info("Already in BUY position")
        return

    if current_position == "SHORT":
        close_position()

    logger.info("Placing BUY order")
    try:
        delta_client.place_order(
            product_id=PRODUCT_ID,
            size=ORDER_SIZE,
            side='buy',
            order_type=OrderType.MARKET
        )
    except Exception:
        logger.exception("Failed to place BUY order")
        return

    current_position = "LONG"


def sell():
    global current_position

    if current_position == "SHORT":
        logger.info("Already in SELL position")
        return

    if current_position == "LONG":
        close_position()

    logger.info("Placing SELL order")
    try:
        delta_client.place_order(
            product_id=PRODUCT_ID,
            size=ORDER_SIZE,
            side='sell',
            order_type=OrderType.MARKET
        )
    except Exception:
        logger.exception("Failed to place SELL order")
        return

    current_position = "SHORT"


def close_position():
    global current_position

    if current_position is None:
        return

    side = 'sell' if current_position == "LONG" else 'buy'
    logger.info("Closing position")

    try:
        delta_client.place_order(
            product_id=PRODUCT_ID,
            size=ORDER_SIZE,
            side=side,
            order_type=OrderType.MARKET
        )
    except Exception:
        logger.exception("Failed to close position")
        return

    current_position = None


# ----------------- SIGNAL HANDLER -----------------

def handle_signal(signal):
    signal = signal.upper()
    logger.info("Signal received: %s", signal)

    if "BUY" in signal:
        buy()
    elif "SELL" in signal:
        sell()
    else:
        logger.warning("Unrecognized signal, ignoring: %s", signal)
