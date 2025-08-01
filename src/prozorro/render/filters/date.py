import locale
from datetime import datetime
from typing import Optional

from jinja2 import Undefined

from prozorro.render.filters.common import (
    chain_none,
    chain_undefined,
    escape_html,
    markup_safe,
)


@markup_safe
@chain_none
@chain_undefined
def format_date(
    date_str: Optional[str],
    date_format: str = "«%d» %B %Y року",
    date_locale: str = "uk_UA.UTF-8",
) -> Optional[str]:
    """
    Format ISO date string.
    Example: 2025-07-29T00:00:00+03:00 -> «29» липня 2025 року

    Args:
        date_str: ISO format date string
        date_format: strftime format string (default: '«%d» %B %Y року')
        date_locale: Locale to use for month names (default: 'uk_UA.UTF-8')

    Returns:
        Formatted date string in Ukrainian format or Undefined if input is invalid
    """
    # Store current locale
    current_locale = locale.getlocale(locale.LC_TIME)
    try:
        # Set requested locale
        locale.setlocale(locale.LC_TIME, date_locale)
        # Parse the ISO date string
        date = datetime.fromisoformat(date_str)
        # Format using a single strftime format string
        return date.strftime(date_format).lower()
    except Exception as e:
        return Undefined()
    finally:
        # Restore previous locale
        locale.setlocale(locale.LC_TIME, current_locale)
