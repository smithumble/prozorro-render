import html
from typing import Callable

from jinja2 import Undefined
from markupsafe import Markup


def chain_none(func: Callable) -> Callable:
    """Decorator to chain None values."""

    def wrapper(*args, **kwargs):
        if args[0] is None:
            return None
        return func(*args, **kwargs)

    return wrapper


def chain_undefined(func: Callable) -> Callable:
    """Decorator to chain Undefined values."""

    def wrapper(*args, **kwargs):
        if isinstance(args[0], Undefined):
            return args[0]
        return func(*args, **kwargs)

    return wrapper


def escape_html(func: Callable) -> Callable:
    """Decorator to escape HTML content in function output."""

    @chain_none
    @chain_undefined
    def escape_wrapper(result):
        return html.escape(str(result))

    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        result = escape_wrapper(result)
        return result

    return wrapper


def markup_safe(func: Callable) -> Callable:
    """Decorator to return safe markup from function output."""

    @chain_none
    @chain_undefined
    def markup_wrapper(result):
        return Markup(result)

    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        result = markup_wrapper(result)
        return result

    return wrapper
