"""API utilities for fetching contract and tender data."""

import logging
from typing import Any, Dict, Tuple
from urllib.parse import urlparse, urlunparse

from aiohttp import ClientSession

logger = logging.getLogger(__name__)


async def fetch_contract_data(contract_url: str) -> Tuple[Dict[str, Any], str]:
    """
    Fetch contract data from the API.

    Args:
        contract_url: URL to fetch contract data from

    Returns:
        Tuple of (contract_data, tender_id)

    Raises:
        ValueError: If contract data cannot be fetched
    """
    async with ClientSession() as session:
        async with session.get(contract_url) as response:
            if response.status != 200:
                raise ValueError(f"Failed to fetch contract data from URL: {response.status}")
            contract_data = await response.json()
            return contract_data["data"]


def construct_tender_url(contract_url: str, tender_id: str) -> str:
    """
    Construct the tender URL from a contract URL and tender ID.

    Args:
        contract_url: Base contract URL to derive tender URL from
        tender_id: ID of the tender to fetch

    Returns:
        Complete tender URL
    """
    # Parse the URL into components
    parsed = urlparse(contract_url)

    # Replace 'contracts' with 'tenders' in the path
    path_parts = parsed.path.split("/")
    # Find the 'contracts' segment and replace it
    for i, part in enumerate(path_parts):
        if part == "contracts":
            path_parts[i] = "tenders"
            # Remove the contract ID (last segment) and append tender ID
            path_parts[-1] = tender_id
            break

    # Reconstruct the URL with new path
    new_path = "/".join(path_parts)
    return urlunparse((parsed.scheme, parsed.netloc, new_path, parsed.params, parsed.query, parsed.fragment))


async def fetch_tender_data(tender_url: str) -> Dict[str, Any]:
    """
    Fetch tender data from the API.

    Args:
        tender_url: URL to fetch tender data from

    Returns:
        Tender data dictionary

    Raises:
        ValueError: If tender data cannot be fetched
    """

    async with ClientSession() as session:
        async with session.get(tender_url) as response:
            if response.status != 200:
                raise ValueError(f"Failed to fetch tender data from URL: {response.status}")
            tender_data = await response.json()
            return tender_data["data"]


def get_template_name(template: str = None, contract_data: Dict[str, Any] = None) -> str:
    """
    Get the template name to use for rendering.

    Args:
        template: Optional template name from query params
        contract_data: Optional contract data containing template name

    Returns:
        Template name with .html extension

    Raises:
        ValueError: If no template can be determined
    """
    if template:
        return template
    elif contract_data and "contractTemplateName" in contract_data:
        return contract_data["contractTemplateName"]
    else:
        raise ValueError("No template specified in query or contract data")
