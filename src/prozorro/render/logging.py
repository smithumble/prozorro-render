import logging
import sys
from contextvars import ContextVar

from aiohttp.abc import AbstractAccessLogger
from pythonjsonlogger import jsonlogger

from prozorro.render.settings import LOG_HANDLER, LOG_LEVEL

# every request task will have its own context and request-id as a result
request_id_var = ContextVar("request_id")


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, {})
        if not log_record.get("message") and message_dict:
            log_record["message"] = message_dict
        log_record["levelname"] = record.levelname
        log_record["name"] = record.name
        log_record["funcName"] = record.funcName


def setup_logging():
    # get base log record factory to extend it
    base_factory = logging.getLogRecordFactory()

    # custom factory will add extra fields to log records
    # so we can later use them in format
    def custom_factory(*args, **kwargs):
        record = base_factory(*args, **kwargs)
        record.request_id = request_id_var.get("")
        return record

    # setting extended factory instead the default
    logging.setLogRecordFactory(custom_factory)

    # Build logging config
    logging_config = {
        "level": LOG_LEVEL,
    }

    # use formatter based on LOG_HANDLER setting
    if LOG_HANDLER.lower() == "json":
        formatter = CustomJsonFormatter(json_ensure_ascii=False, timestamp=True)
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        logging_config["handlers"] = [handler]

    # set logging config
    logging.basicConfig(**logging_config)

    # set pymongo logger to WARNING level to reduce verbosity
    logging.getLogger("pymongo").setLevel(logging.WARNING)

    # serve alternative logging for uncaught exceptions
    def exception_logging(exc_type, exc_value, exc_traceback):
        logging.exception(f"Exception {exc_type} raised", exc_info=exc_value)

    # override writing uncaught exceptions to stderr by using JSON logging
    sys.excepthook = exception_logging


# custom aiohttp access logger with request-id added
LOG_EXCLUDED = {
    "/api/1.0/ping",
}


class AccessLogger(AbstractAccessLogger):
    def log(self, request, response, time):
        remote = request.headers.get("X-Forwarded-For", request.remote)
        refer = request.headers.get("Referer", "-")
        user_agent = request.headers.get("User-Agent", "-")
        user = request.headers.get("Authorization", "-")
        if request.path not in LOG_EXCLUDED:
            self.logger.info(
                f"{remote} "
                f'"{request.method} {request.path} {response.status}'
                f"{response.body_length} {refer} {user} {user_agent} "
                f'{time:.6f}s"'
            )
