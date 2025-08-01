from jinja2 import Undefined
from prozorro.render.filters.common import chain_none, chain_undefined, markup_safe

TRUE_VALUES = ["true", "так", "yes", "y", "1"]
FALSE_VALUES = ["false", "ні", "no", "n", "0"]


@markup_safe
@chain_none
@chain_undefined
def format_boolean_yes_no(value, yes="Так", no="Ні"):
    value = str(value).lower()
    if value in TRUE_VALUES:
        return yes
    if value in FALSE_VALUES:
        return no
    return str(value)
