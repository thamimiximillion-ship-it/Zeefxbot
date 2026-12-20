# ZEEFX Profitable Bot — Cloud Backend Starter

This starter runs your 24/7 **Dango Core / Prime** breakout logic in the cloud so your phone doesn't have to stay open.

## Files
- `bot_engine.py` — Multi-market range breakout logic (wicks vs bodies, ATR volatility filter, default 5 Exness symbols: XAUUSD, BTCUSD, EURUSD, USDJPY, EURJPY).
- `exness_client.py` — Signed REST adapter template. Plug in the exact endpoint paths and base URL from your Exness API Developer Portal.
- `server.py` — Lightweight FastAPI wrapper (`/health`, `/bot/toggle`).
- `Dockerfile` — Ready for Render, Railway, or Fly.io deployment from a phone browser.

## Environment Variables (set on your cloud host — never hardcode!)
- `EXNESS_API_KEY`
- `EXNESS_API_SECRET`
- `EXNESS_BASE_URL`
- `EXNESS_SUFFIX` (defaults to `m`)

## Safety Note
Always verify endpoint payloads and run on a **demo/trial account** before switching to live funds.
