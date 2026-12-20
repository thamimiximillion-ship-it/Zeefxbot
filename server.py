"""
FastAPI cloud server connecting your phone UI to the ZEEFX Dango Engine.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from bot_engine import DEFAULT_EXNESS_MARKETS
from exness_client import ExnessAPIClient

app = FastAPI(title="ZEEFX Profitable Bot Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = ExnessAPIClient()
state = {
    "running": False,
    "active_symbols": [m.base_symbol for m in DEFAULT_EXNESS_MARKETS],
    "max_daily_dd_pct": 3.0,
    "max_open_trades": 3,
}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "bot_running": state["running"],
        "exness": client.health_check(),
        "active_symbols": [client.resolve_symbol(s) for s in state["active_symbols"]],
    }


@app.post("/bot/toggle")
def toggle_bot():
    state["running"] = not state["running"]
    return {"bot_running": state["running"]}
