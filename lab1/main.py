"""
Точка входа лабораторной работы №1.

Module: main
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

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
    path: Path = args.path
    if not path.exists():
        print(f"Файл не найден: {path}", file=sys.stderr)
        return 1
    try:
        text: str = path.read_text(encoding=ENCODING)
        machine: TuringMachine | MarkovAlgorithm = (
            TuringMachine.from_string(text)
            if _detect_kind(text) == "turing"
            else MarkovAlgorithm.from_string(text)
        )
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
        description=(
            "Интерпретатор машины Тьюринга и нормальных "
            "алгорифмов Маркова."
        ),
    )
    parser.add_argument(
        "path",
        type=Path,
        help="файл с описанием машины в формате JSON",
    )
    parser.add_argument(
        "-log",
        action="store_true",
        help="печатать состояние после каждого шага",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="открыть меню для пошаговой работы и редактирования",
    )
    return parser.parse_args(argv)


def _detect_kind(text: str) -> str:
    """Определить тип машины по содержимому JSON.

    Args:
        text: Содержимое файла.

    Returns:
        ``"turing"`` или ``"markov"``.

    Raises:
        ValueError: Если тип не удалось определить.
    """
    data = json.loads(text)
    if "transitions" in data:
        return "turing"
    if "rules" in data:
        return "markov"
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


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    sys.exit(main())
