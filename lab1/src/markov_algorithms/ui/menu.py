"""
Меню нормального алгорифма Маркова.

Module: markov_algorithms.ui.menu
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

import sys

from common.exceptions import StepLimitExceededError
from common.ui.menu import Menu, MenuItem
from common.ui.prompts import ask_str
from markov_algorithms.domain.algorithm import MarkovAlgorithm
from markov_algorithms.domain.substitution import Substitution
from markov_algorithms.domain.word import Word

# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def build_menu(
    algorithm: MarkovAlgorithm,
    log: bool = False,
) -> Menu:
    """Собрать меню для нормального алгорифма Маркова.

    Args:
        algorithm: Алгорифм, с которым работает меню.
        log: Печатать состояние после каждого шага.

    Returns:
        Готовое меню.
    """
    def action_run() -> None:
        run_to_halt(algorithm, log)

    items: list[MenuItem] = [
        MenuItem("Показать состояние", lambda: _print_state(algorithm)),
        MenuItem("Выполнить один шаг", lambda: _step(algorithm)),
        MenuItem("Выполнить до остановки", action_run),
        MenuItem("Показать правила", lambda: _print_rules(algorithm)),
        MenuItem("Добавить правило", lambda: _add_rule(algorithm)),
        MenuItem("Удалить правило", lambda: _remove_rule(algorithm)),
        MenuItem("Заменить слово", lambda: _set_word(algorithm)),
        MenuItem("Сбросить алгорифм", lambda: _reset(algorithm)),
    ]
    return Menu("Нормальные алгорифмы Маркова", items)


def run_to_halt(algorithm: MarkovAlgorithm, log: bool) -> int:
    """Выполнить алгорифм до остановки с опциональным логом.

    Args:
        algorithm: Алгорифм.
        log: Печатать состояние после каждого шага.

    Returns:
        Код возврата процесса.
    """
    hook = (
        (lambda state: _print_state(state, prefix="  "))
        if log else None
    )
    exit_code = 0
    try:
        algorithm.run(on_step=hook)
    except StepLimitExceededError as exc:
        print(f"Ошибка выполнения: {exc}", file=sys.stderr)
        exit_code = 1
    else:
        print("Алгорифм остановлен.")
    _print_state(algorithm)
    return exit_code


# ---------------------------------------------------------------------------
# Private functions
# ---------------------------------------------------------------------------

def _step(algorithm: MarkovAlgorithm) -> None:
    """Выполнить один шаг и напечатать состояние.

    Args:
        algorithm: Алгорифм.

    Returns:
        Ничего не возвращает.
    """
    moved: bool = algorithm.step()
    if not moved:
        print("Алгорифм остановлен.")
    _print_state(algorithm)


def _reset(algorithm: MarkovAlgorithm) -> None:
    """Сбросить алгорифм и напечатать начальное состояние."""
    algorithm.reset()
    print("Алгорифм сброшен.")
    _print_state(algorithm)


def _print_state(
    algorithm: MarkovAlgorithm,
    prefix: str = "",
) -> None:
    """Напечатать текущее состояние алгорифма.

    Args:
        algorithm: Алгорифм.
        prefix: Префикс каждой строки.

    Returns:
        Ничего не возвращает.
    """
    print(f"{prefix}Статус: {algorithm.status}")
    print(f"{prefix}Шагов:  {algorithm.steps}")
    print(f"{prefix}Слово:  {algorithm.word}")


def _print_rules(algorithm: MarkovAlgorithm) -> None:
    """Напечатать правила программы.

    Args:
        algorithm: Алгорифм.

    Returns:
        Ничего не возвращает.
    """
    rules = algorithm.program.rules
    if not rules:
        print("Правил нет.")
        return
    for index, rule in enumerate(rules):
        print(f"  {index}: {rule}")


def _add_rule(algorithm: MarkovAlgorithm) -> None:
    """Запросить у пользователя правило и добавить его.

    Args:
        algorithm: Алгорифм.

    Returns:
        Ничего не возвращает.
    """
    line: str = ask_str("Правило (например 'ab -> ba'): ")
    try:
        rule: Substitution = Substitution.from_string(line)
        algorithm.program.add_rule(rule)
    except (ValueError, TypeError, KeyError) as exc:
        print(f"Некорректное правило: {exc}")
        return
    print("Правило добавлено.")


def _remove_rule(algorithm: MarkovAlgorithm) -> None:
    """Запросить индекс и удалить правило.

    Args:
        algorithm: Алгорифм.

    Returns:
        Ничего не возвращает.
    """
    rules = algorithm.program.rules
    if not rules:
        print("Правил нет.")
        return
    _print_rules(algorithm)
    raw: str = ask_str("Номер правила: ")
    try:
        index: int = int(raw)
        algorithm.program.remove_rule(index)
    except (ValueError, IndexError) as exc:
        print(f"Не удалось удалить: {exc}")
        return
    print("Правило удалено.")


def _set_word(algorithm: MarkovAlgorithm) -> None:
    """Заменить текущее слово алгорифма.

    Args:
        algorithm: Алгорифм.

    Returns:
        Ничего не возвращает.
    """
    raw: str = ask_str("Новое слово: ", strip=False)
    try:
        algorithm.set_word(Word(raw))
    except ValueError as exc:
        print(f"Не удалось заменить слово: {exc}")
        return
    print("Слово заменено.")
    _print_state(algorithm)
