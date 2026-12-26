"""
Машина Тьюринга.

Module: turing_machine.domain.machine
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

import json
from collections.abc import Callable
from copy import copy, deepcopy
from typing import Any, Self, cast

from common.abstract.readable import Readable
from common.abstract.writable import Writable
from common.constants import DEFAULT_BLANK, DEFAULT_HEAD_POSITION, DEFAULT_MAX_STEPS
from common.domain.alphabet import Alphabet
from common.enums.machine_status import MachineStatus
from common.exceptions import StepLimitExceededError
from common.rule_lines import rule_lines
from turing_machine.domain.head import Head
from turing_machine.domain.program import Program
from turing_machine.domain.transition import Transition
from turing_machine.domain.unbounded_tape import TapeState, UnboundedTape

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class TuringMachine(Readable, Writable):
    """Машина Тьюринга: лента, каретка, программа и состояния.

    Машина координирует работу доменных объектов: читает символ под
    кареткой, ищет правило в программе, записывает новый символ,
    двигает каретку и меняет текущее состояние.

    Attributes:
        _alphabet: Алфавит машины.
        _tape: Лента машины.
        _head: Каретка.
        _program: Программа машины.
        _initial_state: Начальное состояние.
        _final_states: Множество конечных состояний.
        _initial_tape: Снимок начального содержимого ленты.
        _initial_head: Снимок начальной позиции каретки.
        _state: Текущее состояние.
        _steps: Число успешно выполненных шагов.
    """

    # -----------------------------------------------------------------------
    # Constructors
    # -----------------------------------------------------------------------

    def __init__(
        self,
        alphabet: Alphabet,
        tape: UnboundedTape,
        head: Head,
        program: Program,
        initial_state: str,
        final_states: set[str],
    ) -> None:
        """Создать машину Тьюринга из готовых доменных объектов.

        Args:
            alphabet: Алфавит машины.
            tape: Лента машины.
            head: Каретка.
            program: Программа машины.
            initial_state: Начальное состояние.
            final_states: Множество конечных состояний.
        """
        tape.validate_alphabet(alphabet)
        self._alphabet: Alphabet = alphabet
        self._tape: UnboundedTape = tape
        self._head: Head = head
        self._program: Program = Program(program, alphabet=alphabet)
        self._initial_state: str = initial_state
        self._final_states: set[str] = set(final_states)
        self._initial_tape: UnboundedTape = copy(tape)
        self._initial_head: int = head.position
        self._state: str = initial_state
        self._steps: int = 0

    @classmethod
    def _parse(cls, text: str) -> Self:
        """Разобрать машину из JSON-описания.

        Args:
            text: JSON-строка с полями ``alphabet``, ``transitions``,
                ``initial_state``, ``final_states`` и опциональными
                ``blank``, ``initial_tape``, ``initial_head`` и
                снимком текущей конфигурации ``current``.

        Returns:
            Новый экземпляр :class:`TuringMachine`.
        """
        data: dict[str, Any] = json.loads(text)
        alphabet = Alphabet(data["alphabet"])
        if not isinstance(data["initial_state"], str):
            raise ValueError("начальное состояние должно быть строкой")
        final = data["final_states"]
        if not isinstance(final, list) or not all(
            isinstance(state, str) for state in final
        ):
            raise ValueError("final_states должен быть списком строк")
        machine = cls(
            alphabet=alphabet,
            tape=cls._tape_from_data(data),
            head=Head(data.get("initial_head", DEFAULT_HEAD_POSITION)),
            program=cls._program_from_data(data),
            initial_state=data["initial_state"],
            final_states=set(final),
        )
        if "current" in data:
            machine._restore(data["current"])
        return machine

    def _restore(self, current: dict[str, Any]) -> None:
        """Восстановить проверенное состояние машины из снимка."""
        if not isinstance(current["state"], str):
            raise ValueError("текущее состояние должно быть строкой")
        if type(current["steps"]) is not int or current["steps"] < 0:
            raise ValueError("число шагов должно быть целым и неотрицательным")
        tape = UnboundedTape.from_data(current["tape"])
        tape.validate_alphabet(self.alphabet)
        self._head.reset(current["head"])
        self._tape = tape
        self._state = current["state"]
        self._steps = current["steps"]

    @staticmethod
    def _tape_from_data(data: dict[str, Any]) -> UnboundedTape:
        """Создать ленту из словаря с описанием машины.

        Args:
            data: Словарь с полями ``blank`` и ``initial_tape``.

        Returns:
            Новая лента.
        """
        initial = data.get("initial_tape", "")
        if isinstance(initial, dict):
            return UnboundedTape.from_data(cast(TapeState, initial))
        return UnboundedTape(
            blank=data.get("blank", DEFAULT_BLANK),
            initial=initial,
        )

    @staticmethod
    def _program_from_data(data: dict[str, Any]) -> Program:
        """Создать программу из словаря с описанием машины.

        Args:
            data: Словарь с полем ``transitions`` — списком строк.

        Returns:
            Новая программа.
        """
        rules = (
            Transition.from_string(line)
            for line in rule_lines(data["transitions"], "transitions")
        )
        return Program(rules)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    @property
    def state(self) -> str:
        """Текущее состояние машины.

        Returns:
            Имя состояния.
        """
        return self._state

    @property
    def steps(self) -> int:
        """Число успешно выполненных шагов.

        Returns:
            Неотрицательное целое число.
        """
        return self._steps

    @property
    def status(self) -> MachineStatus:
        """Текущий статус машины.

        Returns:
            :attr:`MachineStatus.HALTED`, если машина остановлена;
            :attr:`MachineStatus.NOT_STARTED`, если не сделано ни
            одного шага; иначе :attr:`MachineStatus.RUNNING`.
        """
        if self.halted:
            return MachineStatus.HALTED
        if self._steps == 0:
            return MachineStatus.NOT_STARTED
        return MachineStatus.RUNNING

    @property
    def halted(self) -> bool:
        """Признак остановки машины.

        Returns:
            ``True``, если машина в конечном состоянии или нет
            применимого правила.
        """
        if self._state in self._final_states:
            return True
        symbol: str = self._tape.read(self._head.position)
        return self._program.find(self._state, symbol) is None

    @property
    def alphabet(self) -> Alphabet:
        """Алфавит машины.

        Returns:
            Объект алфавита.
        """
        return self._alphabet

    @property
    def tape(self) -> UnboundedTape:
        """Лента машины.

        Returns:
            Объект ленты.
        """
        return self._tape

    @property
    def head(self) -> Head:
        """Каретка машины.

        Returns:
            Объект каретки.
        """
        return self._head

    @property
    def program(self) -> Program:
        """Программа машины.

        Returns:
            Объект программы.
        """
        return self._program

    # -----------------------------------------------------------------------
    # Public methods
    # -----------------------------------------------------------------------

    def write_cell(self, position: int, symbol: str) -> None:
        """Записать на ленту символ из алфавита машины."""
        self._alphabet.validate_symbols((symbol,))
        self._tape.write(position, symbol)

    def step(self) -> bool:
        """Выполнить один шаг интерпретации.

        Returns:
            ``True``, если шаг был выполнен; ``False``, если машина
            остановилась.
        """
        if self._state in self._final_states:
            return False
        symbol: str = self._tape.read(self._head.position)
        rule: Transition | None = self._program.find(self._state, symbol)
        if rule is None:
            return False
        self.write_cell(self._head.position, rule.write_symbol)
        self._head.move(rule.direction)
        self._state = rule.next_state
        self._steps += 1
        return True

    def run(
        self,
        max_steps: int = DEFAULT_MAX_STEPS,
        on_step: Callable[[TuringMachine], None] | None = None,
    ) -> None:
        """Выполнять шаги до остановки или до лимита.

        Args:
            max_steps: Максимальное число шагов.
            on_step: Необязательный callback, вызываемый после
                каждого успешного шага.

        Returns:
            Ничего не возвращает.

        Raises:
            StepLimitExceededError: Если машина не остановилась за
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
        """Вернуть машину в начальное состояние.

        Returns:
            Ничего не возвращает.
        """
        self._tape = copy(self._initial_tape)
        self._head.reset(self._initial_head)
        self._state = self._initial_state
        self._steps = 0

    # -----------------------------------------------------------------------
    # Magic methods
    # -----------------------------------------------------------------------

    def __eq__(self, other: object) -> bool:
        """Сравнить программу, начальную и текущую конфигурации."""
        if not isinstance(other, TuringMachine):
            return NotImplemented
        return (
            self._alphabet == other._alphabet
            and self._program == other._program
            and self._initial_state == other._initial_state
            and self._final_states == other._final_states
            and self._initial_tape == other._initial_tape
            and self._initial_head == other._initial_head
            and self._tape == other._tape
            and self._head == other._head
            and self._state == other._state
            and self._steps == other._steps
        )

    def __copy__(self) -> Self:
        """Скопировать машину без общих изменяемых частей."""
        return deepcopy(self)

    def __str__(self) -> str:
        """Вернуть JSON-представление машины.

        Returns:
            Строка с начальной и текущей конфигурациями машины.
        """
        data: dict[str, Any] = {
            "alphabet": list(self._alphabet),
            "initial_tape": self._initial_tape.to_data(),
            "initial_head": self._initial_head,
            "initial_state": self._initial_state,
            "final_states": sorted(self._final_states),
            "transitions": [str(rule) for rule in self._program.rules],
            "current": {
                "tape": self._tape.to_data(),
                "head": self._head.position,
                "state": self._state,
                "steps": self._steps,
            },
        }
        return json.dumps(data, ensure_ascii=False, indent=2)
