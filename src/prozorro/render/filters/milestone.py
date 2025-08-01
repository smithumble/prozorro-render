from typing import Any, Dict

import standards
from jinja2 import Undefined

from prozorro.render.filters.common import (
    chain_none,
    chain_undefined,
    escape_html,
    markup_safe,
)

MILESTONE_CODES_INFO = standards.load("codelists/milestones/code.json")
MILESTONE_DAY_TYPES_INFO = standards.load("codelists/milestones/day_type.json")
MILESTONE_TITLES_INFO = standards.load("codelists/milestones/title.json")

NOMINATIVE_TO_GENITIVE = {
    "виставлення": "виставлення",
    "дата": "дати",
    "договору": "договору",
    "заявки": "заявки",
    "закінчення": "закінчення",
    "здійснення": "здійснення",
    "звітний": "звітного",
    "інша": "іншої",
    "надання": "надання",
    "оплати": "оплати",
    "періоду": "періоду",
    "підписання": "підписання",
    "подання": "подання",
    "подія": "події",
    "поставка": "поставки",
    "послуг": "послуг",
    "рахунку": "рахунку",
    "робіт": "робіт",
    "товару": "товару",
    "виконання": "виконання",
}


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_milestone_code(code: str) -> str:
    """
    Format milestone code.
    """
    milestone_code_info = MILESTONE_CODES_INFO.get(code, {})
    return milestone_code_info.get("name_uk", code)


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_milestone_duration_type(type: str) -> str:
    """
    Format milestone duration type.
    """
    milestone_day_type_info = MILESTONE_DAY_TYPES_INFO.get(type, {})
    return milestone_day_type_info.get("name_uk", type)


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_milestone_duration(duration: Dict[str, Any]) -> str:
    """
    Format milestone duration.
    """
    days = duration.get("days")
    type = duration.get("type")

    if days is None or type is None:
        return Undefined(name="duration")

    if days == 1:
        day_word = "день"
    elif 2 <= days <= 4:
        day_word = "дні"
    else:
        day_word = "днів"

    return f"{days} {format_milestone_duration_type(type)} {day_word}"


@markup_safe
@escape_html
@chain_none
@chain_undefined
def format_milestone_title(title: str) -> str:
    """
    Format milestone title.
    """
    milestone_title_info = MILESTONE_TITLES_INFO.get(title, {})
    milestone_title = milestone_title_info.get("name_uk", title)

    # Replace each word in the title using the NOMINATIVE_TO_GENITIVE dictionary
    words = milestone_title.split()
    inflected_words = []

    for word in words:
        # Try to find the word in the dictionary, if not found keep the original
        inflected_word = NOMINATIVE_TO_GENITIVE.get(word, word)
        inflected_words.append(inflected_word)

    return " ".join(inflected_words)
