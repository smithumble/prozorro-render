import logging
import os
from zoneinfo import ZoneInfo

LOG_LEVEL = int(os.environ.get("LOG_LEVEL", logging.INFO))
LOG_HANDLER = os.environ.get("LOG_HANDLER", "default")  # default/json

SENTRY_DSN = os.getenv("SENTRY_DSN")
TIMEZONE = ZoneInfo(os.getenv("TIMEZONE", "Europe/Kiev"))
