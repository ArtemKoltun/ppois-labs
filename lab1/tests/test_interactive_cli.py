"""Сценарии работы с обеими машинами через интерактивный CLI."""

import json
import re
from pathlib import Path

import pytest

from main import main


def test_turing_menu_edits_runs_and_resets(
    turing_examples: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    commands = [
        "1",
        "5", "q_extra", "1", "q0", "1", "S",
        "4",
        "6", "2",
        "7", "3", " 1 ",
        "2", "3", "2",
        "8", "0",
    ]
    answers = iter(commands)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([str(turing_examples / "unary_increment.json"), "--interactive"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert "Правило добавлено." in captured.out
    assert "2: q_extra 1 q0 1 S" in captured.out
    assert "Правило удалено." in captured.out
    assert captured.out.count("Машина остановлена.") == 2
    assert "Машина сброшена." in captured.out
    tapes = re.findall(r"^Лента: +(\S+)$", captured.out, flags=re.MULTILINE)
    assert tapes == ["111", "1111", "1111", "11111", "11111", "111"]


def test_markov_menu_edits_runs_and_resets(
    markov_examples: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    commands = [
        "1",
        "5", "bb -> b",
        "4",
        "6", "1",
        "7", "baba",
        "2", "3", "2",
        "8", "0",
    ]
    answers = iter(commands)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([str(markov_examples / "sort_ab.json"), "--interactive", "-log"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert "Правило добавлено." in captured.out
    assert "1: bb -> b" in captured.out
    assert "Правило удалено." in captured.out
    assert captured.out.count("Алгорифм остановлен.") == 2
    assert "Алгорифм сброшен." in captured.out
    words = re.findall(r"^Слово: +(\S+)$", captured.out, flags=re.MULTILINE)
    assert words == ["aabbaa", "baba", "abba", "aabb", "aabb", "aabbaa"]
    assert re.findall(r"^  Слово: +(\S+)$", captured.out, re.MULTILINE) == [
        "abab", "aabb",
    ]


@pytest.mark.parametrize(
    ("example", "commands", "final_state"),
    [
        (
            "turing_machine/unary_increment.json",
            [
                "5", "q0", "1", "q0", "1", "X",
                "5", "q0", "1", "q0", "1", "S",
                "5", "q_extra", "1", "q0", "x", "S",
                "6", "99",
                "7", "x", "1",
                "7", "0", "x",
            ],
            "Лента:   111",
        ),
        (
            "markov_algorithms/sort_ab.json",
            ["5", "invalid rule", "5", "a -> x", "6", "99", "7", "x"],
            "Слово:  aabbaa",
        ),
    ],
)
def test_menu_rejects_invalid_edits(
    examples_root: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    example: str,
    commands: list[str],
    final_state: str,
) -> None:
    answers = iter([*commands, "1", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([str(examples_root / example), "--interactive"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert "Некорректное правило:" in captured.out
    assert "Не удалось удалить:" in captured.out
    assert "символ 'x' отсутствует в алфавите" in captured.out
    assert "Правило добавлено." not in captured.out
    assert "Правило удалено." not in captured.out
    assert final_state in captured.out.splitlines()


@pytest.mark.parametrize(
    ("example", "field", "rules"),
    [
        (
            "turing_machine/unary_increment.json",
            "transitions",
            [f"q{i} 1 q_accept 1 S" for i in range(23)],
        ),
        (
            "markov_algorithms/sort_ab.json",
            "rules",
            [f"{'a' * (i + 1)} -> b" for i in range(23)],
        ),
    ],
)
def test_menu_shows_all_rules_and_deletes_only_displayed_indices(
    examples_root: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    example: str,
    field: str,
    rules: list[str],
) -> None:
    data = json.loads((examples_root / example).read_text(encoding="utf-8"))
    data[field] = rules
    path = tmp_path / "many-rules.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    answers = iter(["4", "6", "-1", "6", "21", "4", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(answers))

    assert main([str(path), "--interactive"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert "Не удалось удалить: нет правила с номером -1" in captured.out
    assert captured.out.count("Правило удалено.") == 1
    assert f"  22: {rules[22]}" in captured.out
    displayed_after_deletion = captured.out.split("Правило удалено.")[-1]
    assert f"  21: {rules[22]}" in displayed_after_deletion
    assert f"  21: {rules[21]}" not in displayed_after_deletion.splitlines()
