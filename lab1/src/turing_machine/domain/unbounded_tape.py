"""
Неограниченная в обе стороны лента машины Тьюринга.

Module: turing_machine.domain.unbounded_tape
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

import json
from typing import Self, TextIO, TypedDict

from common.constants import DEFAULT_BLANK, SYMBOL_LENGTH
from common.domain.alphabet import Alphabet
from turing_machine.domain.abstract.tape import AbstractTape

# ---------------------------------------------------------------------------
# Text format
# ---------------------------------------------------------------------------

_TAPE_JSON_PREFIX = "blank=json "


class TapeState(TypedDict):
    """Пустой символ и непустые ячейки с их абсолютными координатами."""

    blank: str
    cells: dict[str, str]

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class UnboundedTape(AbstractTape):
    """Лента, хранящая только непустые ячейки.

    Пустые позиции не занимают память: при чтении из неинициализированной
    ячейки возвращается ``blank``. Это даёт ленту, неограниченную в обе
    стороны, без предварительного выделения массива.

    Attributes:
        _blank: Символ пустой ячейки.
        _cells: Словарь «позиция → символ» для непустых ячеек.
    """

    # -----------------------------------------------------------------------
    # Constructors
    # -----------------------------------------------------------------------

    def __init__(
        self,
        blank: str = DEFAULT_BLANK,
        initial: str = "",
        start: int = 0,
    ) -> None:
        """Создать ленту с заданным пустым символом и содержимым.

        Args:
            blank: Символ пустой ячейки, строка длиной 1.
            initial: Начальное содержимое ленты, записываемое начиная
                с позиции ``start``.
            start: Позиция, с которой записывается ``initial``.

        Raises:
            ValueError: Если длина ``blank`` не равна 1.
        """
        if not isinstance(initial, str):
            raise ValueError("начальное содержимое ленты должно быть строкой")
        self._validate_symbol(blank, "blank-символ")
        self._blank: str = blank
        self._cells: dict[int, str] = {
            position: symbol
            for position, symbol in enumerate(initial, start)
            if symbol != blank
        }

    @classmethod
    def _parse(cls, text: str) -> Self:
        """Прочитать снимок ленты или строку вида ``"abc"`` или ``"blank=. abc"``.

        Args:
            text: Текстовое представление ленты.

        Returns:
            Новый экземпляр :class:`UnboundedTape`.
        """
        blank: str = DEFAULT_BLANK
        body: str = text.strip()
        if body.startswith(_TAPE_JSON_PREFIX):
            return cls.from_data(json.loads(body.removeprefix(_TAPE_JSON_PREFIX)))
        if body.startswith("blank="):
            parts: list[str] = body.split(maxsplit=1)
            blank = parts[0][len("blank="):]
            body = parts[1] if len(parts) > 1 else ""
        return cls(blank=blank, initial=body)

    @classmethod
    def from_data(cls, state: TapeState) -> Self:
        """Восстановить ленту из снимка с координатами ячеек."""
        tape = cls(blank=state["blank"])
        if not isinstance(state["cells"], dict):
            raise ValueError("cells должен быть объектом с координатами ячеек")
        for position, symbol in state["cells"].items():
            tape.write(int(position), symbol)
        return tape

    # -----------------------------------------------------------------------
    # Private methods
    # -----------------------------------------------------------------------

    @staticmethod
    def _validate_symbol(symbol: str, name: str) -> None:
        """Проверить, что ``symbol`` — один допустимый символ.

        Args:
            symbol: Проверяемое значение.
            name: Имя символа для сообщения об ошибке.

        Raises:
            ValueError: Если длина ``symbol`` не равна 1.
        """
        if not isinstance(symbol, str) or len(symbol) != SYMBOL_LENGTH:
            raise ValueError(
                f"{name} должен быть длиной {SYMBOL_LENGTH}"
            )

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    @property
    def blank(self) -> str:
        """Символ пустой ячейки.

        Returns:
            Строка длиной 1.
        """
        return self._blank

    # -----------------------------------------------------------------------
    # Public methods
    # -----------------------------------------------------------------------

    def validate_alphabet(self, alphabet: Alphabet) -> None:
        """Проверить пустой символ и все занятые ячейки ленты."""
        alphabet.validate_symbols((self._blank,))
        alphabet.validate_symbols(self._cells.values())

    def read(self, position: int) -> str:
        """Вернуть символ в заданной позиции.

        Args:
            position: Целочисленная координата ячейки.

        Returns:
            Символ в позиции ``position`` или ``blank``, если
            ячейка не инициализирована.
        """
        return self._cells.get(position, self._blank)

    def write(self, position: int, symbol: str) -> None:
        """Записать символ в заданную позицию.

        Запись ``blank`` удаляет ячейку из хранилища.

        Args:
            position: Целочисленная координата ячейки.
            symbol: Строка длиной 1.

        Returns:
            Ничего не возвращает.

        Raises:
            ValueError: Если длина ``symbol`` не равна 1.
        """
        self._validate_symbol(symbol, "записываемый символ")
        if symbol == self._blank:
            self._cells.pop(position, None)
        else:
            self._cells[position] = symbol

    def to_data(self) -> TapeState:
        """Вернуть снимок без плотного заполнения промежутков между ячейками."""
        cells = {
            str(position): symbol for position, symbol in sorted(self._cells.items())
        }
        return {"blank": self._blank, "cells": cells}

    def to_stream(self, stream: TextIO) -> None:
        """Записать снимок ленты с пустым символом и координатами."""
        stream.write(_TAPE_JSON_PREFIX + json.dumps(self.to_data(), ensure_ascii=False))

    # -----------------------------------------------------------------------
    # Magic methods
    # -----------------------------------------------------------------------

    def __eq__(self, other: object) -> bool:
        """Сравнить две ленты на равенство.

        Args:
            other: Другой объект для сравнения.

        Returns:
            ``True``, если совпадают ``blank`` и содержимое ячеек.
        """
        if not isinstance(other, UnboundedTape):
            return NotImplemented
        return self._blank == other._blank and self._cells == other._cells

    def __copy__(self) -> Self:
        """Скопировать ленту с отдельным хранилищем ячеек."""
        tape = type(self)(blank=self._blank)
        tape._cells = self._cells.copy()
        return tape

    def __str__(self) -> str:
        """Вернуть текстовое представление ленты.

        Пустые ячейки внутри диапазона заполняются ``blank``.

        Returns:
            Строка с содержимым ленты от минимальной до максимальной
            непустой позиции.
        """
        if not self._cells:
            return self._blank
        first = min(self._cells)
        last = max(self._cells)
        return "".join(
            self._cells.get(index, self._blank) for index in range(first, last + 1)
        )
