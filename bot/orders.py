import logging

from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
)

logger = logging.getLogger("trading_bot")


class OrderManager:
    def __init__(self, client):
        self.client = client

    def build_order_request(self, symbol, side, order_type, quantity, price=None):
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        quantity = validate_quantity(quantity)
        price = validate_price(price, order_type)

        order_request = {
            "symbol": symbol,
            "side": side,
            "order_type": order_type,
            "quantity": quantity,
            "price": price,
        }
        return order_request

    def place_order(self, symbol, side, order_type, quantity, price=None):
        order_request = self.build_order_request(symbol, side, order_type, quantity, price)

        print("\nOrder Request Summary")
        print("-" * 30)
        for key, value in order_request.items():
            print(f"{key:12}: {value}")
        print("-" * 30)

        logger.info("Placing order: %s", order_request)

        try:
            response = self.client.place_order(
                symbol=order_request["symbol"],
                side=order_request["side"],
                order_type=order_request["order_type"],
                quantity=order_request["quantity"],
                price=order_request["price"],
            )
        except Exception as exc:
            logger.error("Order failed: %s", exc)
            print(f"\nOrder FAILED: {exc}")
            raise

        self._print_order_response(response)
        return response

    def _print_order_response(self, response):
        print("\nOrder Response")
        print("-" * 30)
        print(f"orderId      : {response.get('orderId')}")
        print(f"status       : {response.get('status')}")
        print(f"executedQty  : {response.get('executedQty')}")
        avg_price = response.get("avgPrice")
        if avg_price is not None:
            print(f"avgPrice     : {avg_price}")
        print("-" * 30)
        print("Order placed successfully.\n")
