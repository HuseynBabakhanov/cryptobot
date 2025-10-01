"""Lightweight HTTP client for Binance Futures endpoints."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional
import logging
import time
import hmac
import hashlib
import urllib.parse

import requests

BINANCE_FUTURES_REST = "https://fapi.binance.com"
LOGGER = logging.getLogger(__name__)


class BinanceFuturesClientError(RuntimeError):
    """Raised when the Binance API returns an error payload."""


@dataclass
class BinanceFuturesClient:
    """Minimalistic REST client for Binance USDT-M futures."""

    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    recv_window: int = 5_000
    timeout: int = 10
    requests_per_minute: int = 600

    def __post_init__(self) -> None:
        self._session = requests.Session()
        if self.api_key:
            self._session.headers.update({"X-MBX-APIKEY": self.api_key})
        self._last_request_ts = 0.0

    # ---------------------------------------------------------------------
    # Public REST endpoints
    # ---------------------------------------------------------------------
    def _rate_limit(self) -> None:
        interval = 60.0 / max(self.requests_per_minute, 1)
        elapsed = time.monotonic() - self._last_request_ts
        if elapsed < interval:
            time.sleep(interval - elapsed)

    def _request(self, method: str, path: str, *, params: Optional[Dict[str, Any]] = None, signed: bool = False) -> Any:
        self._rate_limit()
        url = urllib.parse.urljoin(BINANCE_FUTURES_REST, path)
        params = params.copy() if params else {}
        if signed:
            params.setdefault("recvWindow", self.recv_window)
            query = urllib.parse.urlencode(params)
            signature = hmac.new(self.api_secret.encode(), query.encode(), hashlib.sha256).hexdigest()
            params["signature"] = signature
        response = self._session.request(method, url, params=params, timeout=self.timeout)
        self._last_request_ts = time.monotonic()
        if response.status_code != 200:
            LOGGER.error("Binance error %s: %s", response.status_code, response.text)
            raise BinanceFuturesClientError(response.text)
        data = response.json()
        if isinstance(data, dict) and data.get("code") not in (None, 200):
            LOGGER.error("Binance error payload: %s", data)
            raise BinanceFuturesClientError(data.get("msg", "Unknown error"))
        return data

    def get_exchange_info(self) -> Dict[str, Any]:
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def get_ticker_24hr(self) -> List[Dict[str, Any]]:
        return self._request("GET", "/fapi/v1/ticker/24hr")

    def get_klines(self, symbol: str, interval: str = "15m", limit: int = 150) -> List[List[Any]]:
        params = {"symbol": symbol, "interval": interval, "limit": limit}
        return self._request("GET", "/fapi/v1/klines", params=params)

    def get_order_book(self, symbol: str, limit: int = 50) -> Dict[str, Any]:
        params = {"symbol": symbol, "limit": limit}
        return self._request("GET", "/fapi/v1/depth", params=params)

    # ------------------------------------------------------------------
    # Iterators and helpers
    # ------------------------------------------------------------------
    def iter_symbols(self, quote_assets: Iterable[str] = ("USDT",)) -> Iterable[str]:
        info = self.get_exchange_info()
        for symbol_info in info.get("symbols", []):
            if symbol_info.get("contractType") != "PERPETUAL":
                continue
            if symbol_info.get("quoteAsset") not in quote_assets:
                continue
            if symbol_info.get("status") != "TRADING":
                continue
            yield symbol_info["symbol"]
