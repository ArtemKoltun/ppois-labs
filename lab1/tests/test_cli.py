"""Проверки запуска обеих машин из файла."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

_LAB = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("example", "label", "value", "steps"),
    [
        ("turing_machine/unary_addition.json", "Лента", "11111", 8),
        ("markov_algorithms/unary_addition.json", "Слово", "11111", 3),
    ],
)
@pytest.mark.parametrize("log", [False, True])
def test_file_runs_without_input(
    examples_root: Path, example: str, label: str, value: str, steps: int, log: bool
) -> None:
    args = ["-log"] if log else []
    result = subprocess.run(
        [sys.executable, str(_LAB / "main.py"), str(examples_root / example), *args],
        cwd=_LAB,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        timeout=5,
        check=True,
    )
    assert result.stderr == ""
    assert "Выбор [" not in result.stdout
    assert result.stdout.splitlines()[-1].split() == [f"{label}:", value]
    logged_steps = re.findall(r"^  Шагов:\s+(\d+)$", result.stdout, flags=re.MULTILINE)
    assert logged_steps == ([str(step) for step in range(1, steps + 1)] if log else [])
