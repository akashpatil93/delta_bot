# TradingView → Delta Exchange webhook bot

Flask app that receives TradingView alerts on `/webhook` and places BUY/SELL
market orders on Delta Exchange via `delta-rest-client`.

## Before you deploy anywhere

The API key/secret that were previously hardcoded in this repo should be
treated as compromised. Generate a new key/secret pair on Delta Exchange and
use those going forward - never paste credentials directly into a `.py` file.

## Files

- `main.py` - trading logic (buy/sell/close, position tracking)
- `server.py` - Flask webhook endpoint + health check
- `config.py` - loads all secrets/settings from environment variables
- `requirements.txt` - Python dependencies
- `Procfile` - tells Render how to start the app with gunicorn
- `.env.example` - template for local environment variables

## Local development

```bash
cp .env.example .env
# edit .env with your real API key/secret and a random WEBHOOK_SECRET
pip install -r requirements.txt
python server.py
```

The app runs at `http://localhost:8080`. Test it with:

```bash
curl -X POST http://localhost:8080/webhook/change_me_to_a_long_random_string -d "BUY"
curl http://localhost:8080/health
```

## Deploying to Render

1. Push this folder to a GitHub repo (make sure `.env` is not committed -
   `.gitignore` already excludes it).
2. In Render, click **New > Web Service** and connect the repo.
3. Render should auto-detect Python. Confirm/set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** leave blank (Render will use the `Procfile`), or
     explicitly set `gunicorn server:app --bind 0.0.0.0:$PORT`
4. Under **Environment**, add these variables:
   - `DELTA_API_KEY`
   - `DELTA_API_SECRET`
   - `DELTA_BASE_URL` (testnet or live URL)
   - `PRODUCT_ID`
   - `ORDER_SIZE`
   - `WEBHOOK_SECRET` (a long random string - generate one with
     `python -c "import secrets; print(secrets.token_hex(16))"`)
5. Deploy. Render gives you a URL like `https://your-service.onrender.com`.
6. In TradingView, set your alert's webhook URL to include the secret in the
   path:
   `https://your-service.onrender.com/webhook/<your WEBHOOK_SECRET>`
   and keep the alert Message field simple:
   - Buy alert message: `BUY`
   - Sell alert message: `SELL`

   Putting the secret in the URL (rather than the message text) means it's
   configured once per alert and can't be broken by later editing the
   message field.

Render's free tier spins down idle services, which can delay the first
webhook after inactivity. For a live trading bot, use a paid instance type
that stays always-on.

## Notes on what changed from the original files

- Removed a top-level `place_order()` call that fired a live BUY order the
  instant the module was imported (i.e. the moment the server started).
- Removed `login.py`, a duplicate file with the same import-time order bug.
- Moved the API key/secret out of source code and into environment variables
  (`config.py`), so nothing sensitive is committed to git.
- Added a shared-secret check on `/webhook` so random internet traffic can't
  trigger trades just by finding your URL.
- Replaced `print()` with proper logging, and wrapped order placement in
  `try/except` so a Delta API error doesn't crash the process or silently
  fail without a trace.
- Added `/health` for Render's health checks and gunicorn + a `Procfile` for
  production-grade serving instead of Flask's development server.
