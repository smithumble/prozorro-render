import logging

import sentry_sdk
from aiohttp import web
from aiohttp_pydantic import oas
from sentry_sdk.integrations.aiohttp import AioHttpIntegration

from prozorro import version
from prozorro.render.handlers.contract import (
    ContractView,
)
from prozorro.render.handlers.helpers import (
    get_version,
    ping_handler,
)
from prozorro.render.logging import AccessLogger, setup_logging
from prozorro.render.middleware import (
    request_id_middleware,
)
from prozorro.render.settings import SENTRY_DSN

logger = logging.getLogger(__name__)


def apply_custom_validation_error_handler():
    from aiohttp_pydantic import PydanticView

    async def custom_validation_error_handler(self, exception, context):
        raise exception

    # Monkey patch PydanticView to use our custom validation error handler
    PydanticView.on_validation_error = custom_validation_error_handler


def create_application():
    logger.info("Start setting up application")

    app = web.Application(
        middlewares=(
            # error_middleware,
            request_id_middleware,
        ),
        client_max_size=1024**2 * 100,
    )

    oas.setup(
        app,
        title_spec="Prozorro Render API",
        version_spec=version,
        url_prefix="/api/1.0/doc",
    )

    apply_custom_validation_error_handler()

    app.router.add_get("/api/1.0/ping", ping_handler, allow_head=False)
    app.router.add_get("/api/1.0/version", get_version, allow_head=False)

    app.router.add_view("/api/1.0/contract", ContractView)

    logger.info("Finish setting up application")

    return app


def setup_sentry():
    if SENTRY_DSN:
        logger.info("Start setting up sentry")
        sentry_sdk.init(
            dsn=SENTRY_DSN,
            integrations=[AioHttpIntegration()],
        )
        logger.info("Finish setting up sentry")


async def application():
    setup_logging()
    setup_sentry()
    application = create_application()
    return application


if __name__ == "__main__":
    logger.info("Starting app on 0.0.0.0:8000")
    web.run_app(
        application(),
        host="0.0.0.0",
        port=8000,
        access_log_class=AccessLogger,
        print=None,
    )
