"""
Thin Exness API adapter template (REST + WebSocket).
Store keys ONLY as environment variables on your cloud host:
  EXNESS_API_KEY
  EXNESS_API_SECRET
  EXNESS_BASE_URL   (copy exact URL from your Exness API Developer Portal)
  EXNESS_SUFFIX     (e.g. "m" for Standard accounts)
Never commit or paste real API secrets into chat or public repos.
"""

import os
import hmac
import hashlib
import time
import requests


class ExnessAPIClient:
    def __init__(self):
        self.api_key = os.getenv("EXNESS_API_KEY", "")
        self.api_secret = os.getenv("EXNESS_API_SECRET", "")
        self.base_url = os.getenv("EXNESS_BASE_URL", "").rstrip("/")
        self.suffix = os.getenv("EXNESS_SUFFIX", "m")

    def resolve_symbol(self, base: str) -> str:
        return f"{base}{self.suffix}"

    def _sign(self, payload: str) -> str:
        return hmac.new(
            self.api_secret.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _headers(self, method: str, path: str, body: str = "") -> dict:
        ts = str(int(time.time() * 1000))
        sig = self._sign(f"{ts}{method.upper()}{path}{body}")
        return {
            "X-API-KEY": self.api_key,
            "X-TIMESTAMP": ts,
            "X-SIGNATURE": sig,
            "Content-Type": "application/json",
        }

    def health_check(self) -> dict:
        return {
            "configured": bool(self.api_key and self.api_secret and self.base_url),
            "suffix": self.suffix,
        }

    def get_instruments(self) -> list:
        """Replace path with exact Exness Developer Portal instruments endpoint."""
        if not self.base_url:
            raise RuntimeError("Set EXNESS_BASE_URL from Exness Developer Portal first.")
        path = "/v1/instruments"
        r = requests.get(f"{self.base_url}{path}", headers=self._headers("GET", path), timeout=15)
        r.raise_for_status()
        return r.json()
