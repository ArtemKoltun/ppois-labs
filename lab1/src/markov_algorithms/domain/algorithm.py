"""
Нормальный алгорифм Маркова.

Module: markov_algorithms.domain.algorithm
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

import json
from collections.abc import Callable
from copy import deepcopy
from typing import Self

from common.abstract.readable import Readable
from common.abstract.writable import Writable
from common.constants import DEFAULT_MAX_STEPS
from common.domain.alphabet import Alphabet
from common.enums.machine_status import MachineStatus
from common.exceptions import StepLimitExceededError
from common.rule_lines import rule_lines
from markov_algorithms.domain.program import Program
from markov_algorithms.domain.substitution import Substitution
from markov_algorithms.domain.word import Word

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class MarkovAlgorithm(Readable, Writable):
    """Нормальный алгорифм Маркова: слово и программа подстановок.

    Алгоритм координирует работу доменных объектов: ищет первое
    подходящее правило, применяет подстановку, решает, продолжать
    или остановиться.

    Attributes:
        _alphabet: Алфавит алгорифма.
        _program: Программа подстановок.
        _initial_word: Снимок начального слова.
        _word: Текущее слово.
        _steps: Число успешно выполненных шагов.
        _stopped_by_final_rule: Признак выполнения заключительной подстановки.
    """

    # -----------------------------------------------------------------------
    # Constructors
    # -----------------------------------------------------------------------

    def __init__(
        self,
        alphabet: Alphabet,
        program: Program,
        initial_word: Word,
    ) -> None:
        """Создать алгорифм из готовых доменных объектов.

        Args:
            alphabet: Алфавит алгорифма.
            program: Программа подстановок.
            initial_word: Начальное слово.
        """
        alphabet.validate_symbols(initial_word.symbols)
        self._alphabet: Alphabet = alphabet
        self._program: Program = Program(program, alphabet=alphabet)
        self._initial_word: Word = initial_word
        self._word: Word = initial_word
        self._steps: int = 0
        self._stopped_by_final_rule: bool = False

    @classmethod
    def _parse(cls, text: str) -> Self:
        """Разобрать алгорифм из JSON-описания.

        Args:
            text: JSON-строка с полями ``alphabet``, ``rules``
                и ``initial_word``. Необязательное поле ``current``
                содержит состояние выполнения.

        Returns:
            Новый экземпляр :class:`MarkovAlgorithm`.
        """
        data = json.loads(text)
        algorithm = cls(
            alphabet=Alphabet(data["alphabet"]),
            program=Program([
                Substitution.from_string(line)
                for line in rule_lines(data["rules"], "rules")
            ]),
            initial_word=Word(data["initial_word"]),
        )
        if "current" in data:
            current = data["current"]
            if type(current["steps"]) is not int or current["steps"] < 0:
                raise ValueError("число шагов должно быть целым и неотрицательным")
            if not isinstance(current["stopped_by_final_rule"], bool):
                raise ValueError("признак остановки должен быть логическим")
            algorithm.set_word(Word(current["word"]))
            algorithm._steps = current["steps"]
            algorithm._stopped_by_final_rule = current["stopped_by_final_rule"]
        return algorithm

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    @property
    def word(self) -> Word:
        """Текущее слово.

        Returns:
            Объект слова.
        """
        return self._word

    @property
    def program(self) -> Program:
        """Программа подстановок.

        Returns:
            Объект программы.
        """
        return self._program

    @property
    def steps(self) -> int:
        """Число выполненных шагов.

        Returns:
            Неотрицательное целое число.
        """
        return self._steps

    @property
    def halted(self) -> bool:
        """Признак остановки алгорифма.

        Returns:
            ``True``, если выполнена заключительная подстановка
            или ни одно правило не применимо.
        """
        return (
            self._stopped_by_final_rule
            or self._program.find(self._word.symbols) is None
        )

    @property
    def alphabet(self) -> Alphabet:
        """Алфавит алгорифма.

        Returns:
            Объект алфавита.
        """
        return self._alphabet

    def set_word(self, word: Word) -> None:
        """Заменить текущее слово.

        Args:
            word: Новое слово.

        Returns:
            Ничего не возвращает.

        Raises:
            ValueError: Если слово содержит символ вне алфавита.
        """
        self._alphabet.validate_symbols(word.symbols)
        self._word = word
        self._stopped_by_final_rule = False

    @property
    def status(self) -> MachineStatus:
        """Текущий статус алгорифма.

        Returns:
            :attr:`MachineStatus.HALTED`, :attr:`MachineStatus.RUNNING`
            или :attr:`MachineStatus.NOT_STARTED`.
        """
        if self.halted:
            return MachineStatus.HALTED
        if self._steps == 0:
            return MachineStatus.NOT_STARTED
        return MachineStatus.RUNNING

    # -----------------------------------------------------------------------
    # Public methods
    # -----------------------------------------------------------------------

    def step(self) -> bool:
        """Выполнить один шаг подстановки.

        Находит первое подходящее правило, заменяет первое вхождение
        левой части на правую. Возвращает ``False``, если правило
        заключительное или подходящего правила нет.

        Returns:
            ``True``, если нужно продолжить выполнение.
        """
        if self._stopped_by_final_rule:
            return False
        rule: Substitution | None = self._program.find(
            self._word.symbols
        )
        if rule is None:
            return False
        self._word = self._word.replace_first(rule.left, rule.right)
        self._steps += 1
        self._stopped_by_final_rule = rule.is_final
        return not self._stopped_by_final_rule

    def run(
        self,
        max_steps: int = DEFAULT_MAX_STEPS,
        on_step: Callable[[MarkovAlgorithm], None] | None = None,
    ) -> None:
        """Выполнять шаги до остановки или до лимита.

        Args:
            max_steps: Максимальное число шагов.
            on_step: Необязательный callback, вызываемый после
                каждого успешного шага.

        Returns:
            Ничего не возвращает.

        Raises:
            StepLimitExceededError: Если алгорифм не остановился за
                ``max_steps`` шагов.
        """
        for _ in range(max_steps):
            before: int = self._steps
            moved: bool = self.step()
            if self._steps > before and on_step is not None:
                on_step(self)
            if not moved:
                return
        if not self.halted:
            raise StepLimitExceededError(max_steps)

    def reset(self) -> None:
        """Вернуть алгорифм в начальное состояние.

        Returns:
            Ничего не возвращает.
        """
        self._word = self._initial_word
        self._steps = 0
        self._stopped_by_final_rule = False

    # -----------------------------------------------------------------------
    # Magic methods
    # -----------------------------------------------------------------------

    def __eq__(self, other: object) -> bool:
        """Сравнить программу и состояние выполнения двух алгорифмов."""
        if not isinstance(other, MarkovAlgorithm):
            return NotImplemented
        return (
            self._alphabet == other._alphabet
            and self._program == other._program
            and self._initial_word == other._initial_word
            and self._word == other._word
            and self._steps == other._steps
            and self._stopped_by_final_rule == other._stopped_by_final_rule
        )

    def __copy__(self) -> Self:
        """Скопировать алгорифм без общих изменяемых частей."""
        return deepcopy(self)

    def __str__(self) -> str:
        """Вернуть JSON-представление алгорифма.

        Returns:
            Строка с начальной и текущей конфигурациями алгорифма.
        """
        data = {
            "alphabet": list(self._alphabet),
            "initial_word": str(self._initial_word),
            "rules": [str(rule) for rule in self._program.rules],
            "current": {
                "word": str(self._word),
                "steps": self._steps,
                "stopped_by_final_rule": self._stopped_by_final_rule,
            },
        }
        return json.dumps(data, ensure_ascii=False, indent=2)
