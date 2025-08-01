from typing import Optional, Union

from prozorro.render.filters.common import (
    chain_none,
    chain_undefined,
    escape_html,
    markup_safe,
)


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_quantity(value: Optional[Union[int, float, str]]) -> Optional[str]:
    """
    Format a quantity value with appropriate decimal places.

    Examples:
        1.0 -> "1"
        1.5 -> "1.5"
        99.9999 -> "99.9999"
        0.123456 -> "0.123456"

    Args:
        value: Numeric value or string representation of a number

    Returns:
        Formatted quantity string with % symbol or None if input is invalid
    """
    # Convert to float if it's a string
    num_value = float(value)

    # Convert to string and remove trailing zeros after decimal point
    # but keep the decimal point if there are non-zero digits after it
    str_value = str(num_value)

    # Handle scientific notation (e.g., 1e-10)
    if "e" in str_value.lower():
        # Convert scientific notation to decimal
        str_value = f"{num_value:.10f}".rstrip("0").rstrip(".")
    else:
        # Remove trailing zeros after decimal point
        if "." in str_value:
            str_value = str_value.rstrip("0").rstrip(".")

    # Add % symbol
    return f"{str_value}"
