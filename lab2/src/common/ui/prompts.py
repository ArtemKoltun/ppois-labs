"""
Функции ввода с валидацией для консольного интерфейса.

Module: common.ui.prompts
"""

from math import isfinite


def ask_str(prompt: str) -> str:
    """Запросить у пользователя строку.

    Args:
        prompt: Текст приглашения.

    Returns:
        Введённая строка без крайних пробелов.
    """
    return input(prompt).strip()


def ask_int(prompt: str, minimum: int, maximum: int | None = None) -> int:
    """Запросить целое число в заданном диапазоне."""
    bounds = f"от {minimum}" if maximum is None else f"от {minimum} до {maximum}"
    while True:
        try:
            value = int(ask_str(prompt))
        except ValueError:
            print(f"Введите целое число {bounds}.")
            continue
        if value >= minimum and (maximum is None or value <= maximum):
            return value
        print(f"Число должно быть {bounds}.")


def ask_float(prompt: str) -> float:
    """Запросить у пользователя число с плавающей точкой.

    Повторяет запрос, пока не будет введено корректное значение.

    Args:
        prompt: Текст приглашения.

    Returns:
        Введённое число.
    """
    while True:
        raw: str = input(prompt).strip().replace(",", ".")
        try:
            value = float(raw)
        except ValueError:
            pass
        else:
            if isfinite(value):
                return value
        print("Введите конечное число.")
