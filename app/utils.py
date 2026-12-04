
from decimal import Decimal, InvalidOperation


def format_money(amount, currency="INR"):
    """Format an amount using the selected currency."""

    symbols = {
        "INR": "₹",
        "USD": "$",
    }

    if currency not in symbols:
        currency = "INR"

    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        value = Decimal("0.00")

    formatted_value = f"{value:,.2f}"

    return f"{symbols[currency]}{formatted_value}"
