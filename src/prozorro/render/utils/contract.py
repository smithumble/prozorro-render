from datetime import datetime
from typing import Any, Dict, Optional

from prozorro.render.utils.api import (
    construct_tender_url,
    fetch_contract_data,
    fetch_tender_data,
)


def generate_contract_template_filename(contract_id: str = None, template_name: str = None) -> str:
    """
    Generate a filename for the contract template.
    """
    filename = "contract"
    if contract_id:
        filename = f"{filename}_{contract_id}"
    elif template_name:
        filename = f"{filename}_{template_name}"
    return filename


async def generate_contract_template_context(url: Optional[str] = None) -> Dict[str, Any]:
    """
    Generate a context dictionary for contract template rendering.
    If a URL is provided, fetches contract and tender data from the API.
    If no URL is provided, returns an empty context.

    Args:
        url: Optional URL to fetch contract data from

    Returns:
        Dictionary containing the prepared context for template rendering

    Raises:
        ValueError: If there is an error fetching data from the API
    """
    context = {"contract": {}, "tender": {}, "generation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

    if contract_url := url:
        # Fetch contract data
        contract_data = await fetch_contract_data(contract_url)
        context["contract_url"] = contract_url
        context["contract"] = contract_data

        # Construct tender URL and fetch tender data
        tender_url = construct_tender_url(contract_url, contract_data["tender_id"])
        tender_data = await fetch_tender_data(tender_url)
        context["tender_url"] = tender_url
        context["tender"] = tender_data

    return context
