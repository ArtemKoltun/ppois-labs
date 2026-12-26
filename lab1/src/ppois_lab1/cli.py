"""
Консольная команда лабораторной работы № 1.

Module: ppois_lab1.cli
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common.ui.prompts import ask_int
from markov_algorithms.domain.algorithm import MarkovAlgorithm
from markov_algorithms.ui.menu import build_menu as build_markov_menu
from markov_algorithms.ui.menu import run_to_halt as run_markov
from turing_machine.domain.machine import TuringMachine
from turing_machine.ui.menu import build_menu as build_turing_menu
from turing_machine.ui.menu import run_to_halt as run_turing

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ENCODING: str = "utf-8"
"""Кодировка входных файлов."""

_EXAMPLES = (
    ("Тьюринг · двоичный инкремент", "turing_machine/binary_increment.json"),
    ("Тьюринг · унарный инкремент", "turing_machine/unary_increment.json"),
    ("Тьюринг · сложение", "turing_machine/unary_addition.json"),
    ("Марков · сложение", "markov_algorithms/unary_addition.json"),
    ("Марков · сортировка", "markov_algorithms/sort_ab.json"),
)


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    """Выполнить программу из файла или открыть интерактивное меню.

    Args:
        argv: Аргументы командной строки без имени программы.
            Если ``None`` — берутся из ``sys.argv``.

    Returns:
        Код возврата процесса.
    """
    args: argparse.Namespace = _parse_args(argv)
    path: Path | None = args.path
    if path is None:
        path = _choose_example()
        if path is None:
            return 0
        args.interactive = True
    try:
        machine = _read_machine(path)
    except FileNotFoundError:
        print(f"Файл не найден: {path}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Ошибка чтения: {exc}", file=sys.stderr)
        return 1

    return _run_machine(machine, log=args.log, interactive=args.interactive)


# ---------------------------------------------------------------------------
# Private functions
# ---------------------------------------------------------------------------

def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Разобрать аргументы командной строки.

    Args:
        argv: Аргументы без имени программы.

    Returns:
        Пространство имён с путём и флагами запуска.
    """
    parser = argparse.ArgumentParser(
        description="Интерпретатор машины Тьюринга и нормальных алгорифмов Маркова."
    )
    parser.add_argument(
        "path", type=Path, nargs="?",
        help="JSON-файл с описанием машины. Без пути открывается выбор примера.",
    )
    parser.add_argument(
        "-log", action="store_true", help="печатать состояние после каждого шага"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="открыть меню для пошаговой работы и редактирования",
    )
    return parser.parse_args(argv)


def _choose_example() -> Path | None:
    """Выбрать пример из поставки или исходного проекта."""
    print("Примеры программ")
    for number, (label, filename) in enumerate(_EXAMPLES, 1):
        print(f"  {number}. {label} ({filename})")
    print("  0. Выход")
    try:
        choice = ask_int("Номер примера: ", 0, len(_EXAMPLES))
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    if choice == 0:
        return None
    relative = Path("examples") / _EXAMPLES[choice - 1][1]
    if getattr(sys, "frozen", False):
        return Path(sys.prefix) / relative
    source = Path(__file__).resolve().parents[2] / relative
    return source if source.is_file() else Path(sys.prefix) / relative


def _read_machine(path: Path) -> TuringMachine | MarkovAlgorithm:
    """Выбрать интерпретатор по разделу правил в файле."""
    text = path.read_text(encoding=ENCODING)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("ожидался объект JSON с описанием машины")
    if "transitions" in data and "rules" in data:
        raise ValueError("в одном файле нельзя задавать правила двух машин")
    if "transitions" in data:
        return TuringMachine.from_string(text)
    if "rules" in data:
        return MarkovAlgorithm.from_string(text)
    raise ValueError(
        "не удалось определить тип машины: ожидался ключ "
        "'transitions' или 'rules'"
    )


def _run_machine(
    machine: TuringMachine | MarkovAlgorithm,
    log: bool,
    interactive: bool,
) -> int:
    """Запустить интерпретацию или меню выбранной машины."""
    if isinstance(machine, TuringMachine):
        if not interactive:
            return run_turing(machine, log=log)
        menu = build_turing_menu(machine, log=log)
    else:
        if not interactive:
            return run_markov(machine, log=log)
        menu = build_markov_menu(machine, log=log)
    menu.run()
    return 0
