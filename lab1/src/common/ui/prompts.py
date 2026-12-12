"""
Функции ввода с валидацией для консольного интерфейса.

Module: common.ui.prompts
"""

# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def ask_str(prompt: str, *, strip: bool = True) -> str:
    """Запросить у пользователя строку.

    Args:
        prompt: Текст приглашения.
        strip: Удалять пробелы по краям ввода.

    Returns:
        Введённая строка.
    """
    value = input(prompt)
    return value.strip() if strip else value


def ask_int(prompt: str, minimum: int, maximum: int) -> int:
    """Запросить у пользователя целое число в диапазоне.

    Повторяет запрос, пока не будет введено корректное значение.

    Args:
        prompt: Текст приглашения.
        minimum: Минимально допустимое значение.
        maximum: Максимально допустимое значение.

    Returns:
        Введённое число.
    """
    while True:
        raw: str = input(prompt).strip()
        value: int | None = _try_parse_int(raw)
        if value is None:
            print(
                f"Введите целое число от {minimum} до {maximum}."
            )
            continue
        if not minimum <= value <= maximum:
            print(
                f"Число должно быть от {minimum} до {maximum}."
            )
            continue
        return value


# ---------------------------------------------------------------------------
# Private functions
# ---------------------------------------------------------------------------

def _try_parse_int(text: str) -> int | None:
    """Попробовать разобрать строку как целое число.

    Args:
        text: Проверяемая строка.

    Returns:
        Число или ``None``, если строка не является числом.
    """
    try:
        return int(text)
    except ValueError:
        return None
