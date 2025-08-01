from aiohttp_pydantic.decorator import inject_params
from aiohttp_pydantic.oas.typing import r200

from prozorro import version as api_version
from prozorro.render.models.helpers import PingResponse, VersionResponse
from prozorro.render.serialization import json_response


@inject_params
async def ping_handler() -> r200[PingResponse]:
    """
    This end-point allow to test that service is up.
    Successful operation returns "pong" text

    Tags: Helpers
    """
    return json_response(
        PingResponse(text="pong").model_dump(),
        status=200,
    )


@inject_params
async def get_version() -> r200[VersionResponse]:
    """
    Get api version

    Tags: Helpers
    """
    return json_response(
        VersionResponse(api_version=api_version).model_dump(),
        status=200,
    )
