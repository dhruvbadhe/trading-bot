import re

VALID_SIDES = {"BUY", "SELL"}
VALID_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


class ValidationError(Exception):
    pass


def validate_symbol(symbol):
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(f"'{symbol}' does not look like a valid futures symbol (e.g. BTCUSDT)")
    return symbol


def validate_side(side):
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"side must be one of {VALID_SIDES}, got '{side}'")
    return side


def validate_order_type(order_type):
    order_type = order_type.strip().upper()
    if order_type not in VALID_TYPES:
        raise ValidationError(f"order type must be one of {VALID_TYPES}, got '{order_type}'")
    return order_type


def validate_quantity(quantity):
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"quantity must be a number, got '{quantity}'")

    if quantity <= 0:
        raise ValidationError("quantity must be greater than 0")

    return quantity


def validate_price(price, order_type):
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"price must be a number, got '{price}'")
        if price <= 0:
            raise ValidationError("price must be greater than 0")
        return price

    if price is not None:
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"price must be a number, got '{price}'")
    return price
