"""Проверки запуска обеих машин из файла."""

import json
import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

from main import main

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


def test_missing_file_exits_with_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    script = str(_LAB / "main.py")
    path = tmp_path / "missing.json"
    monkeypatch.setattr(sys, "argv", [script, str(path)])

    with pytest.raises(SystemExit) as exc:
        runpy.run_path(script, run_name="__main__")

    assert exc.value.code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"Файл не найден: {path}\n"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("{", "Ошибка чтения:"),
        ("{}", "не удалось определить тип машины"),
        ('{"transitions": []}', "'alphabet'"),
        ('{"rules": []}', "'alphabet'"),
    ],
)
def test_invalid_machine_description(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], text: str, message: str
) -> None:
    path = tmp_path / "invalid.json"
    path.write_text(text, encoding="utf-8")

    assert main([str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert message in captured.err


@pytest.mark.parametrize(
    "spec",
    [
        pytest.param(
            {
                "alphabet": ["_"],
                "initial_state": "q0",
                "final_states": [],
                "transitions": ["q0 _ q0 _ S"],
            },
            id="turing",
        ),
        pytest.param(
            {"alphabet": ["a"], "initial_word": "a", "rules": ["a -> a"]},
            id="markov",
        ),
    ],
)
def test_loop_exits_with_step_limit_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], spec: dict[str, object]
) -> None:
    path = tmp_path / "loop.json"
    path.write_text(json.dumps(spec), encoding="utf-8")

    assert main([str(path)]) == 1
    captured = capsys.readouterr()
    assert "Ошибка выполнения:" in captured.err
    assert "машина не остановилась за" in captured.err
    assert "выполняется" in captured.out
