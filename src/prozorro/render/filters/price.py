from typing import Any, Optional, Union

from jinja2 import Undefined

from prozorro.render.filters.common import (
    chain_none,
    chain_undefined,
    escape_html,
    markup_safe,
)
from prozorro.render.filters.int import format_int_text


@markup_safe
@chain_none
@chain_undefined
def format_price(
    value: Any,
    decimal_places: int = 2,
    decimal_separator: str = ",",
    thousands_separator: str = " ",
) -> Optional[str]:
    """
    Format price with VAT information.

    Args:
        value: Dictionary containing price information with keys:
               - amount: Total amount
               - amountNet: Net amount (without VAT)
               - currency: Currency code
               - valueAddedTaxIncluded: Boolean indicating if VAT is included
        decimal_places: Number of decimal places to display
        decimal_separator: Character to use as decimal separator
        thousands_separator: Character to use as thousands separator

    Returns:
        Formatted price string with VAT information, or None if input is invalid
    """
    # Extract values with validation
    amount = value.get("amount")
    amount_net = value.get("amountNet")
    vat_included = value.get("valueAddedTaxIncluded")
    currency = value.get("currency")

    # Validate required fields
    if amount is None:
        return Undefined(name="price.amount")
    if amount_net is None:
        return Undefined(name="price.amountNet")
    if currency is None:
        return Undefined(name="price.currency")

    # Calculate VAT amount
    amount_vat = amount - amount_net

    # Format amounts once
    amount_str = format_amount(amount, decimal_places, decimal_separator, thousands_separator)
    amount_vat_str = format_amount(amount_vat, decimal_places, decimal_separator, thousands_separator)

    # Handle UAH currency
    if currency == "UAH":
        currency_text = "гривень"
        currency_coins_text = "копійок"

        # Format text representations
        amount_text = format_amount_text(amount, currency_text, currency_coins_text)
        amount_vat_text = format_amount_text(amount_vat, currency_text, currency_coins_text)

        # Build result for VAT included
        amount_long_text = f"{amount_str} {currency_text} ({amount_text})"
        if vat_included is False:
            return f"{amount_str} {currency_text} ({amount_text})"

        # Build result for VAT not included
        amount_vat_long_text = f"{amount_vat_str} {currency_text} ({amount_vat_text})"
        return f"{amount_long_text} включно з ПДВ {amount_vat_long_text}"

    # Build result for VAT not included
    amount_long_text = f"{currency} {amount_str}"
    if vat_included is False:
        return amount_long_text

    # Build result for VAT included
    amount_vat_long_text = f"{currency} {amount_vat_str}"
    return f"{amount_long_text} включно з ПДВ {amount_vat_long_text}"


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_amount(
    amount: Union[int, float, str, None],
    decimal_places: int = 2,
    decimal_separator: str = ",",
    thousands_separator: str = " ",
) -> Optional[str]:
    """
    Format a number as a price string with proper separators.
    Example: 1234567.89 -> 1 234 567,89

    Args:
        amount: Number to format (can be int, float, str, or None)
        decimal_places: Number of decimal places to show (default: 2)
        decimal_separator: Character to use as decimal separator (default: ',')
        thousands_separator: Character to use as thousands separator (default: ' ')

    Returns:
        Formatted price string or None if input is invalid
    """
    # Convert input to float
    if isinstance(amount, str):
        # Remove any existing separators and convert commas to dots
        amount = amount.replace(" ", "").replace(",", ".")

    # Convert to float
    amount = float(amount)

    # Split into integer and decimal parts
    format_str = f"%.{decimal_places}f"
    formatted = format_str % amount
    int_part, dec_part = formatted.split(".")

    # Add thousands separator to integer part
    int_with_sep = ""
    for i, digit in enumerate(reversed(int_part)):
        if i > 0 and i % 3 == 0:
            int_with_sep = thousands_separator + int_with_sep
        int_with_sep = digit + int_with_sep

    # Combine parts with proper decimal separator
    if decimal_places > 0:
        return f"{int_with_sep}{decimal_separator}{dec_part}"
    return int_with_sep


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_amount_text(
    amount: Union[int, float, str, None],
    currency: str = "гривень",
    currency_coins: str = "копійок",
) -> Optional[str]:
    """
    Convert number to Ukrainian text representation.
    Example: 1234567.89 -> один мільйон двісті тридцять чотири тисячі п'ятсот шістдесят сім гривень вісімдесят дев'ять копійок

    Args:
        amount: Number to convert (can be int, float, str, or None)
        currency: Main currency name (default: 'гривень')
        currency_coins: Coins currency name (default: 'копійок')

    Returns:
        Text representation of the number or None if input is invalid
    """
    # Convert input to float
    if isinstance(amount, str):
        # Remove any existing separators and convert commas to dots
        amount = amount.replace(" ", "").replace(",", ".")

    # Convert to float
    amount = float(amount)

    # Split into integer and decimal parts
    int_part = int(amount)
    decimal_part = int(round((amount - int_part) * 100))

    # Handle special case for zero
    if int_part == 0 and decimal_part == 0:
        return f"нуль {currency}"

    result = []

    # Use convert_integer_to_text for integer part
    int_text = format_int_text(int_part)
    if int_text:
        result.append(int_text)
        result.append(currency)

    # Use convert_integer_to_text for decimal part if present
    if decimal_part > 0:
        decimal_text = format_int_text(decimal_part)
        if decimal_text:
            result.append(decimal_text)
            result.append(currency_coins)

    return " ".join(filter(None, result))
