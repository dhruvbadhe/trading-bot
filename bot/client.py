import time
import hmac
import hashlib
import logging
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot")


class BinanceFuturesClient:
    def __init__(self, api_key, api_secret, base_url="https://testnet.binancefuture.com"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign(self, params):
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(self, method, path, params=None, signed=False):
        params = params or {}
        url = self.base_url + path

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = 5000
            params["signature"] = self._sign(params)

        logger.info("REQUEST %s %s params=%s", method, path, {k: v for k, v in params.items() if k != "signature"})

        try:
            response = self.session.request(method, url, params=params, timeout=10)
        except requests.exceptions.RequestException as exc:
            logger.error("Network error while calling %s: %s", path, exc)
            raise ConnectionError(f"Network error while calling {path}: {exc}")

        try:
            data = response.json()
        except ValueError:
            logger.error("Non-JSON response from %s: %s", path, response.text)
            raise RuntimeError(f"Unexpected response from Binance: {response.text}")

        if response.status_code != 200:
            logger.error("API error %s on %s: %s", response.status_code, path, data)
            raise RuntimeError(f"Binance API error ({response.status_code}): {data.get('msg', data)}")

        logger.info("RESPONSE %s %s", path, data)
        return data

    def ping(self):
        return self._request("GET", "/fapi/v1/ping")

    def get_symbol_price(self, symbol):
        return self._request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})

    def place_order(self, symbol, side, order_type, quantity, price=None, time_in_force="GTC"):
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._request("POST", "/fapi/v1/order", params, signed=True)

    def get_order_status(self, symbol, order_id):
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("GET", "/fapi/v1/order", params, signed=True)
