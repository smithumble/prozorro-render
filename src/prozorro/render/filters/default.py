from jinja2.filters import do_default

from prozorro.render.filters.common import markup_safe


@markup_safe
def default(obj, default_value, boolean: bool = True):
    return do_default(obj, default_value, boolean)
