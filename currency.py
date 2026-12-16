"""Convert source euro prices into display and budget currencies."""

EUR_TO_USD = 1.0820
EUR_TO_CNY = 7.2284
RATE_DATE = "2026-12-11"


def to_usd(price_eur):
    """Convert a euro amount using the recorded ECB reference rate."""
    return price_eur * EUR_TO_USD


def to_cny(price_eur):
    """Convert a euro amount into Chinese yuan using the recorded ECB rate."""
    return price_eur * EUR_TO_CNY


def to_eur(amount, currency):
    """Convert a USD or CNY budget into euros for catalog filtering."""
    currency = currency.upper()
    if currency == "USD":
        return amount / EUR_TO_USD
    if currency in {"CNY", "RMB"}:
        return amount / EUR_TO_CNY
    raise ValueError("Currency must be USD or CNY.")


def format_dual_price(price_eur):
    """Format one source euro price as USD and CNY display values."""
    if price_eur is None:
        return "Price unavailable"
    return f"${to_usd(price_eur):,.2f} · ¥{to_cny(price_eur):,.2f}"
