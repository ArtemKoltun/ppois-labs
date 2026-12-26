"""Проверки запуска обеих машин из файла."""

import json
import os
import re
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

from main import main

_LAB = Path(__file__).resolve().parents[1]


@pytest.fixture
def cli_env() -> dict[str, str]:
    return {**os.environ, "PYTHONPATH": str(_LAB / "src")}


@pytest.mark.parametrize(
    ("example", "label", "value", "steps"),
    [
        ("turing_machine/unary_addition.json", "Лента", "11111", 8),
        ("markov_algorithms/unary_addition.json", "Слово", "11111", 3),
    ],
)
@pytest.mark.parametrize("log", [False, True])
def test_file_runs_without_input(
    examples_root: Path,
    cli_env: dict[str, str],
    example: str,
    label: str,
    value: str,
    steps: int,
    log: bool,
) -> None:
    args = ["-log"] if log else []
    result = subprocess.run(
        [sys.executable, str(_LAB / "main.py"), str(examples_root / example), *args],
        cwd=_LAB,
        env=cli_env,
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
        ("[]", "ожидался объект JSON"),
        ('{"transitions": [], "rules": []}', "правила двух машин"),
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
    ("example", "changes", "message"),
    [
        (
            "turing_machine/unary_increment.json",
            {"transitions": [42]},
            "transitions[0]",
        ),
        ("markov_algorithms/sort_ab.json", {"rules": [None]}, "rules[0]"),
        ("markov_algorithms/sort_ab.json", {"rules": "ba -> ab"}, "ожидался список"),
        (
            "markov_algorithms/sort_ab.json",
            {"rules": ['{"left": 1, "right": "a", "is_final": false}']},
            "части правила должны быть строками",
        ),
        (
            "turing_machine/unary_increment.json",
            {"transitions": [json.dumps({
                "current_state": "q0",
                "read_symbol": "1",
                "next_state": "q0",
                "write_symbol": "1",
                "direction": None,
            })]},
            "направление должно быть обозначено строкой",
        ),
        ("turing_machine/unary_increment.json", {"alphabet": ["1"]}, "символ '_'"),
        ("turing_machine/unary_increment.json", {"initial_tape": "x"}, "символ 'x'"),
        ("turing_machine/unary_increment.json", {"initial_head": "1"}, "каретки"),
        ("turing_machine/unary_increment.json", {"initial_state": []}, "состояние"),
        ("turing_machine/unary_increment.json", {"final_states": "q1"}, "списком"),
        ("turing_machine/unary_increment.json", {"initial_tape": [1]}, "ленты"),
        (
            "turing_machine/unary_increment.json",
            {"initial_tape": {"blank": "_", "cells": []}},
            "cells",
        ),
        (
            "turing_machine/unary_increment.json",
            {"current": {"state": "q0", "steps": -1}},
            "число шагов",
        ),
        (
            "turing_machine/unary_increment.json",
            {"current": {"state": [], "steps": 0}},
            "текущее состояние",
        ),
        ("markov_algorithms/sort_ab.json", {"initial_word": ["a"]}, "слово"),
        (
            "markov_algorithms/sort_ab.json",
            {"current": {"word": "a", "steps": True, "stopped_by_final_rule": False}},
            "число шагов",
        ),
        (
            "markov_algorithms/sort_ab.json",
            {"current": {"word": "a", "steps": 0, "stopped_by_final_rule": "false"}},
            "признак остановки",
        ),
        (
            "turing_machine/unary_increment.json",
            {
                "current": {
                    "tape": {"blank": "_", "cells": {"-1": "x"}},
                    "head": -1,
                    "state": "q0",
                    "steps": 1,
                },
            },
            "символ 'x'",
        ),
        (
            "turing_machine/unary_increment.json",
            {"transitions": ["q0 x q0 1 R"]},
            "символ 'x'",
        ),
        (
            "turing_machine/unary_increment.json",
            {"transitions": ["q0 1 q0 x R"]},
            "символ 'x'",
        ),
        (
            "turing_machine/unary_increment.json",
            {"transitions": ["q0 1 q0 1 R", "q0 1 q_accept _ S"]},
            "уже есть",
        ),
        ("markov_algorithms/sort_ab.json", {"initial_word": "x"}, "символ 'x'"),
        ("markov_algorithms/sort_ab.json", {"rules": ["x -> a"]}, "символ 'x'"),
        ("markov_algorithms/sort_ab.json", {"rules": ["a -> x"]}, "символ 'x'"),
        (
            "markov_algorithms/sort_ab.json",
            {"current": {"word": "x", "steps": 0, "stopped_by_final_rule": False}},
            "символ 'x'",
        ),
    ],
)
def test_file_rejects_bad_rules_or_state(
    examples_root: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    example: str,
    changes: dict[str, object],
    message: str,
) -> None:
    data = json.loads((examples_root / example).read_text(encoding="utf-8"))
    data.update(changes)
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    assert main([str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Ошибка чтения:" in captured.err
    assert message in captured.err
    assert "Traceback" not in captured.err


@pytest.mark.parametrize(
    "example",
    ["turing_machine/unary_increment.json", "markov_algorithms/sort_ab.json"],
)
@pytest.mark.parametrize("commands", ["", "5\n"])
def test_eof_closes_menu_without_traceback(
    examples_root: Path, cli_env: dict[str, str], example: str, commands: str
) -> None:
    result = subprocess.run(
        [
            sys.executable,
            str(_LAB / "main.py"),
            str(examples_root / example),
            "--interactive",
        ],
        cwd=_LAB,
        env=cli_env,
        input=commands,
        capture_output=True,
        encoding="utf-8",
        timeout=5,
        check=True,
    )
    assert "Ввод завершён." in result.stdout
    assert "Правило добавлено." not in result.stdout
    assert result.stderr == ""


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


@pytest.mark.parametrize(
    ("number", "file", "result"),
    [
        (1, "turing_machine/binary_increment.json", "Лента:   1100"),
        (2, "turing_machine/unary_increment.json", "Лента:   1111"),
        (3, "turing_machine/unary_addition.json", "Лента:   11111"),
        (4, "markov_algorithms/unary_addition.json", "Слово:  11111"),
        (5, "markov_algorithms/sort_ab.json", "Слово:  aaaabb"),
    ],
)
def test_select_example_without_path(
    number: int,
    file: str,
    result: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    answers = iter(["6", str(number), "3", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([]) == 0
    captured = capsys.readouterr()
    assert file in captured.out
    assert result in captured.out.splitlines()
    assert captured.err == ""


@pytest.mark.parametrize("commands", ["0\n", ""])
def test_exit_example_selection(cli_env: dict[str, str], commands: str) -> None:
    result = subprocess.run(
        [sys.executable, str(_LAB / "main.py")],
        env=cli_env,
        input=commands,
        capture_output=True,
        encoding="utf-8",
        timeout=5,
        check=True,
    )
    assert "Примеры программ" in result.stdout
    assert result.stderr == ""
