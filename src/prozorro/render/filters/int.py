from typing import Optional, Tuple, Union

from prozorro.render.filters.common import (
    chain_none,
    chain_undefined,
    escape_html,
    markup_safe,
)


@markup_safe
@chain_none
@chain_undefined
def format_int_text(number: Union[int, float, str, None]) -> Optional[str]:
    """
    Convert integer number to Ukrainian text representation.
    Example: 1234567 -> один мільйон двісті тридцять чотири тисячі п'ятсот шістдесят сім

    Args:
        number: Integer number to convert (can be int, float, str, or None)

    Returns:
        Text representation of the number or None if input is invalid
    """
    # Convert input to int
    if isinstance(number, str):
        # Remove any existing separators and convert commas to dots
        number = number.replace(" ", "").replace(",", ".")

    # Convert to float first, then to int
    try:
        number = int(float(number))
    except (ValueError, TypeError):
        return None

    # Handle special case for zero
    if number == 0:
        return "нуль"

    result = []

    # Process billions
    billions = number // 1_000_000_000
    if billions > 0:
        text, _ = _convert_billions(billions)
        result.append(text)
        number %= 1_000_000_000

    # Process millions
    millions = number // 1_000_000
    if millions > 0:
        text, _ = _convert_millions(millions)
        result.append(text)
        number %= 1_000_000

    # Process thousands
    thousands = number // 1000
    if thousands > 0:
        text, _ = _convert_thousands(thousands)
        result.append(text)
        number %= 1000

    # Process remaining hundreds
    if number > 0:
        result.append(_convert_number_to_text(number))

    return " ".join(filter(None, result))


def _convert_number_to_text(number: int) -> str:
    units = [
        "",
        "одна",
        "дві",
        "три",
        "чотири",
        "п'ять",
        "шість",
        "сім",
        "вісім",
        "дев'ять",
    ]
    teens = [
        "десять",
        "одинадцять",
        "дванадцять",
        "тринадцять",
        "чотирнадцять",
        "п'ятнадцять",
        "шістнадцять",
        "сімнадцять",
        "вісімнадцять",
        "дев'ятнадцять",
    ]
    tens = [
        "",
        "",
        "двадцять",
        "тридцять",
        "сорок",
        "п'ятдесят",
        "шістдесят",
        "сімдесят",
        "вісімдесят",
        "дев'яносто",
    ]
    hundreds = [
        "",
        "сто",
        "двісті",
        "триста",
        "чотириста",
        "п'ятсот",
        "шістсот",
        "сімсот",
        "вісімсот",
        "дев'ятсот",
    ]

    if number == 0:
        return ""

    if number < 10:
        return units[number]
    elif number < 20:
        return teens[number - 10]
    elif number < 100:
        return tens[number // 10] + (" " + units[number % 10] if number % 10 > 0 else "")
    else:
        return hundreds[number // 100] + (" " + _convert_number_to_text(number % 100) if number % 100 > 0 else "")


def _convert_thousands(number: int) -> Tuple[str, int]:
    if number == 0:
        return "", 0

    thousands = ["тисяча", "тисячі", "тисяч"]
    units = number % 10
    tens = (number // 10) % 10

    if tens == 1:
        form = 2
    elif units == 1:
        form = 0
    elif 2 <= units <= 4:
        form = 1
    else:
        form = 2

    # Special case for 'одна/дві тисяча/і'
    text = _convert_number_to_text(number)
    if number % 100 == 1:
        text = "одна"
    elif number % 100 == 2:
        text = "дві"

    return f"{text} {thousands[form]}", form


def _convert_millions(number: int) -> Tuple[str, int]:
    if number == 0:
        return "", 0

    millions = ["мільйон", "мільйони", "мільйонів"]
    units = number % 10
    tens = (number // 10) % 10

    if tens == 1:
        form = 2
    elif units == 1:
        form = 0
    elif 2 <= units <= 4:
        form = 1
    else:
        form = 2

    return f"{_convert_number_to_text(number)} {millions[form]}", form


def _convert_billions(number: int) -> Tuple[str, int]:
    if number == 0:
        return "", 0

    billions = ["мільярд", "мільярди", "мільярдів"]
    units = number % 10
    tens = (number // 10) % 10

    if tens == 1:
        form = 2
    elif units == 1:
        form = 0
    elif 2 <= units <= 4:
        form = 1
    else:
        form = 2

    return f"{_convert_number_to_text(number)} {billions[form]}", form
