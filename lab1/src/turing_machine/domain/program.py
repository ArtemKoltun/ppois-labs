"""
Программа машины Тьюринга.

Module: turing_machine.domain.program
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from collections.abc import Iterable, Iterator
from copy import copy
from typing import Self

from common.abstract.readable import Readable
from common.abstract.writable import Writable
from common.domain.alphabet import Alphabet
from turing_machine.domain.transition import Transition

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Program(Readable, Writable):
    """Упорядоченный набор правил машины Тьюринга.

    Порядок добавления сохраняется. На пару из состояния и читаемого
    символа приходится не более одного перехода.

    Attributes:
        _rules: Правила по паре из состояния и читаемого символа.
        _alphabet: Алфавит машины, если программа ей принадлежит.
    """

    # -----------------------------------------------------------------------
    # Constructors
    # -----------------------------------------------------------------------

    def __init__(
        self, rules: Iterable[Transition] = (), *, alphabet: Alphabet | None = None
    ) -> None:
        """Создать программу из набора правил.

        Args:
            rules: Итерируемый объект с правилами.
            alphabet: Алфавит для проверки символов переходов.
        """
        self._alphabet = alphabet
        self._rules: dict[tuple[str, str], Transition] = {}
        for rule in rules:
            self.add_rule(rule)

    @classmethod
    def _parse(cls, text: str) -> Self:
        """Разобрать программу из многострочного текста.

        Args:
            text: Текст, по одному правилу на строку.

        Returns:
            Новый экземпляр :class:`Program`.

        Raises:
            ValueError: Если хотя бы одна строка не является правилом.
        """
        lines: list[str] = [
            line.strip() for line in text.splitlines() if line.strip()
        ]
        rules: list[Transition] = [
            Transition.from_string(line) for line in lines
        ]
        return cls(rules)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    @property
    def rules(self) -> tuple[Transition, ...]:
        """Правила программы в порядке добавления.

        Returns:
            Кортеж правил.
        """
        return tuple(self._rules.values())

    # -----------------------------------------------------------------------
    # Public methods
    # -----------------------------------------------------------------------

    def add_rule(self, rule: Transition) -> None:
        """Добавить правило в конец программы.

        Args:
            rule: Добавляемое правило.

        Returns:
            Ничего не возвращает.

        Raises:
            ValueError: Если символ вне алфавита или переход уже существует.
        """
        if self._alphabet is not None:
            self._alphabet.validate_symbols((rule.read_symbol, rule.write_symbol))
        key = (rule.current_state, rule.read_symbol)
        if key in self._rules:
            raise ValueError(
                f"переход для состояния {key[0]!r} и символа {key[1]!r} уже есть"
            )
        self._rules[key] = rule

    def remove_rule(self, index: int) -> None:
        """Удалить правило по индексу.

        Args:
            index: Индекс правила в программе.

        Returns:
            Ничего не возвращает.

        Raises:
            IndexError: Если индекс вне диапазона.
        """
        if not 0 <= index < len(self):
            raise IndexError(f"нет правила с номером {index}")
        rule = self.rules[index]
        del self._rules[rule.current_state, rule.read_symbol]

    def find(self, state: str, symbol: str) -> Transition | None:
        """Найти правило для пары (состояние, символ).

        Args:
            state: Текущее состояние машины.
            symbol: Символ, прочитанный с ленты.

        Returns:
            Найденное правило или ``None``, если ничего не подошло.
        """
        return self._rules.get((state, symbol))

    # -----------------------------------------------------------------------
    # Magic methods
    # -----------------------------------------------------------------------

    def __iter__(self) -> Iterator[Transition]:
        """Итерироваться по правилам программы.

        Returns:
            Итератор по правилам.
        """
        return iter(self._rules.values())

    def __len__(self) -> int:
        """Вернуть число правил в программе.

        Returns:
            Количество правил.
        """
        return len(self._rules)

    def __eq__(self, other: object) -> bool:
        """Сравнить две программы на равенство.

        Args:
            other: Другой объект для сравнения.

        Returns:
            ``True``, если списки правил совпадают.
        """
        if not isinstance(other, Program):
            return NotImplemented
        return self.rules == other.rules

    def __copy__(self) -> Self:
        """Скопировать программу с отдельным набором правил."""
        return type(self)(self, alphabet=copy(self._alphabet))

    def __str__(self) -> str:
        """Вернуть текстовое представление программы.

        Returns:
            Строка с правилами, по одному на строку.
        """
        return "\n".join(str(rule) for rule in self)
