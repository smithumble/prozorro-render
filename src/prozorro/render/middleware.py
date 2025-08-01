import logging
from uuid import uuid4

from aiohttp.web import (
    HTTPBadRequest,
    HTTPException,
    HTTPInternalServerError,
    middleware,
)
from pydantic import ValidationError

from prozorro.render.logging import request_id_var
from prozorro.render.serialization import json_dumps

logger = logging.getLogger(__name__)


def json_dumps_validation_error(exc: ValidationError) -> str:
    """Format ValidationError into JSON string with detailed error messages."""
    formatted_errors = []

    for error in exc.errors():
        msg = error["msg"]
        loc = error.get("loc", ())

        if loc:
            field_path = ".".join(str(part) for part in loc)
            formatted_error = f"{msg}: {field_path}"
        else:
            formatted_error = msg

        formatted_errors.append(formatted_error)

    return json_dumps({"errors": formatted_errors})


@middleware
async def error_middleware(request, handler):
    try:
        response = await handler(request)
    except ValidationError as exc:
        raise HTTPBadRequest(
            content_type="application/json",
            text=json_dumps_validation_error(exc),
        )
    except HTTPException as exc:
        if exc.content_type == "text/plain":
            exc.content_type = "application/json"
            exc.text = json_dumps({"errors": [exc.text]})
        raise exc
    except Exception as exc:
        logger.exception(exc)
        raise HTTPInternalServerError(
            content_type="application/json",
            text=json_dumps({"errors": [str(exc)]}),
        )
    return response


@middleware
async def request_id_middleware(request, handler):
    """
    Sets request_id contextvar and request['request_id']
    :param request:
    :param handler:
    :return:
    """
    value = request.headers.get("X-Request-ID", str(uuid4()))
    request_id_var.set(value)  # for loggers inside context
    response = await handler(request)
    response.headers["X-Request-ID"] = value  # for AccessLogger
    return response
