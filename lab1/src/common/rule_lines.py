"""Проверка текстовых правил из JSON-описания."""

from collections.abc import Iterator


def rule_lines(value: object, field: str) -> Iterator[str]:
    """Вернуть правила по порядку, указав поле и индекс при ошибке."""
    if not isinstance(value, list):
        raise ValueError(f"{field}: ожидался список строк с правилами")
    for index, line in enumerate(value):
        if not isinstance(line, str):
            raise ValueError(f"{field}[{index}]: правило должно быть строкой")
        yield line
