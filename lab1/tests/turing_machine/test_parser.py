"""
Тесты парсера машины Тьюринга.

Module: tests.turing_machine.test_parser
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

import json
from collections.abc import Callable
from copy import copy, deepcopy
from pathlib import Path

import pytest

from common.domain.alphabet import Alphabet
from common.enums.machine_status import MachineStatus
from turing_machine.domain.direction import Direction
from turing_machine.domain.head import Head
from turing_machine.domain.machine import TuringMachine
from turing_machine.domain.program import Program
from turing_machine.domain.transition import Transition
from turing_machine.domain.unbounded_tape import UnboundedTape
from turing_machine.io.parser import load_machine, save_machine

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_VALID_JSON: str = """
{
  "alphabet": ["_", "1"],
  "blank": "_",
  "initial_tape": "111",
  "initial_head": 0,
  "initial_state": "q0",
  "final_states": ["q_accept"],
  "transitions": [
    "q0 1 q0 1 R",
    "q0 _ q_accept 1 S"
  ]
}
"""


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def valid_path(tmp_path: Path) -> Path:
    """Создать временный файл с корректным описанием.

    Args:
        tmp_path: Стандартная фикстура pytest.

    Returns:
        Путь к созданному файлу.
    """
    path: Path = tmp_path / "machine.json"
    path.write_text(_VALID_JSON, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestLoadMachine:
    """Проверки функции load_machine."""

    def test_loads_valid_file(self, valid_path: Path) -> None:
        """Корректный файл читается без ошибок."""
        machine: TuringMachine = load_machine(valid_path)
        assert machine.state == "q0"
        assert str(machine.tape) == "111"

    def test_missing_file_raises(self, tmp_path: Path) -> None:
        """Отсутствующий файл — FileNotFoundError."""
        missing: Path = tmp_path / "no_such.json"
        with pytest.raises(FileNotFoundError):
            load_machine(missing)

    def test_invalid_json_raises(self, tmp_path: Path) -> None:
        """Некорректный JSON — исключение."""
        path: Path = tmp_path / "broken.json"
        path.write_text("not a json", encoding="utf-8")
        with pytest.raises(json.JSONDecodeError):
            load_machine(path)

    def test_loads_example_from_examples_dir(
        self,
        turing_examples: Path,
    ) -> None:
        """Пример из examples/turing/ читается и выполняется."""
        path: Path = turing_examples / "unary_increment.json"
        machine: TuringMachine = load_machine(path)
        machine.run()
        assert str(machine.tape) == "1111"


class TestSaveMachine:
    """Проверки функции save_machine."""

    def test_round_trip(self, tmp_path: Path) -> None:
        """Сохранение и повторная загрузка дают ту же машину."""
        original: TuringMachine = TuringMachine.from_string(_VALID_JSON)
        path: Path = tmp_path / "saved.json"
        save_machine(original, path)
        restored: TuringMachine = load_machine(path)
        assert restored.state == original.state
        assert str(restored.tape) == str(original.tape)

    def test_read_existing_description_starts_at_initial_state(self) -> None:
        first = TuringMachine.from_string(_VALID_JSON)
        second = TuringMachine.from_string(_VALID_JSON)
        assert first == second
        assert first != first.tape
        first.step()
        assert first != second

    def test_save_resume_and_reset_with_a_sparse_tape(self, tmp_path: Path) -> None:
        tape = UnboundedTape(blank=".", initial=" 1", start=-7)
        tape.write(100_000, "1")
        rules = Program([
            Transition("q0", " ", "q1", "1", Direction.RIGHT),
            Transition.from_string("q1 1 q_accept . S"),
        ])
        machine = TuringMachine(
            Alphabet(". 1"), tape, Head(-7), rules, "q0", {"q_accept"}
        )
        initial = copy(machine)
        machine.step()
        path = tmp_path / "snapshot.json"
        save_machine(machine, path)
        restored = load_machine(path)
        assert restored == machine
        assert restored.head.position == -6
        assert restored.tape.blank == "."
        assert restored.steps == 1
        assert restored.tape.read(100_000) == "1"
        restored.run()
        machine.run()
        assert restored == machine
        assert restored.status is MachineStatus.HALTED
        restored.reset()
        assert restored == initial
        assert (restored.head.position, restored.tape.read(-7)) == (-7, " ")

    @pytest.mark.parametrize("copier", [copy, deepcopy])
    def test_copies_have_independent_mutable_parts(
        self, copier: Callable[[TuringMachine], TuringMachine]
    ) -> None:
        machine = TuringMachine.from_string(_VALID_JSON)
        machine.step()
        cloned = copier(machine)
        assert cloned == machine
        cloned.alphabet.add("2")
        cloned.tape.write(0, "_")
        cloned.head.increment()
        cloned.program.remove_rule(0)
        assert list(machine.alphabet) == ["_", "1"]
        assert str(machine.tape) == "111"
        assert machine.head.position == 1
        assert len(machine.program) == 2
        assert cloned != machine

    def test_creates_file(self, tmp_path: Path) -> None:
        """save_machine создаёт файл."""
        path: Path = tmp_path / "out.json"
        machine: TuringMachine = TuringMachine.from_string(_VALID_JSON)
        save_machine(machine, path)
        assert path.exists()
