from typing import Any

from prozorro.render.filters.common import chain_none, chain_undefined, markup_safe


@markup_safe
@chain_none
@chain_undefined
def html_tag(obj: Any, tag: str = "span", css_class: str = None, css_style: str = None) -> Any:
    """
    Wrap an object with HTML tags containing CSS class and/or style attributes.

    Args:
        obj: The object to wrap with CSS styling
        tag: HTML tag to use (optional, default is "span")
        css_class: CSS class name to apply (optional)
        css_style: CSS style string to apply (optional)

    Returns:
        HTML span element with the object content and CSS attributes, or the original object if no styling is provided
    """
    attributes = []
    if css_style:
        attributes.append(f"style='{css_style}'")
    if css_class:
        attributes.append(f"class='{css_class}'")

    attr_str = " ".join(attributes)
    return f"<{tag} {attr_str}>{obj}</{tag}>"
