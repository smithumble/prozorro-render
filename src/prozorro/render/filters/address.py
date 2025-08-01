from typing import Optional

from prozorro.render.filters.common import (
    chain_none,
    chain_undefined,
    escape_html,
    markup_safe,
)

DEFAULT_ADDRESS_FIELDS = (
    "locality",
    "streetAddress",
    "region",
    "postalCode",
    "countryName",
)


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_full_address(address: Optional[dict], fields: tuple = DEFAULT_ADDRESS_FIELDS) -> Optional[str]:
    """
    Format a full address from a dictionary.
    """
    parts = []
    for part in fields:
        if address.get(part):
            parts.append(address[part])
    return ", ".join(parts)
