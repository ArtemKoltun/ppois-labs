"""Сценарии запуска консольного приложения."""

import io
import runpy
import sys
from datetime import date
from pathlib import Path

import pytest

from factory.ui.cli import main


def _set_input(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))


def test_factory_workflow(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    address = "Беларусь, Минск, Заводская, 1, 220000"
    commands = [
        "abc",
        "8",
        "2",
        "Механический",
        "1",
        "200",
        "3",
        "Анна Иванова",
        "Токарь",
        "1300",
        "3",
        "Иван Петров",
        "Мастер",
        "1400",
        "4",
        "S-1",
        "Сталь 45",
        "steel",
        "nan",
        "текст",
        "7800",
        "80",
        "20",
        "Стальснаб",
        address,
        "Пётр",
        "100",
        "5",
        "Z-1",
        "S-1",
        "Вал",
        "shaft",
        "1,5",
        "Автопром",
        "123",
        address,
        "Андрей",
        "200",
        "4",
        "500",
        date.today().isoformat(),
        "7",
        "Z-1",
        "6",
        "Z-1",
        "S-1",
        "Ольга",
        "4",
        "5",
        "3",
        "1",
        "6",
        "Z-1",
        "S-1",
        "Ольга",
        "4",
        "4",
        "1",
        "7",
        "Z-1",
        "1",
        "0",
    ]
    _set_input(monkeypatch, "\n".join(commands) + "\n")

    assert main([]) == 0

    output = capsys.readouterr().out
    assert "Введите целое число" in output
    assert "Введите конечное число" in output
    assert "Цехов: 1. Сотрудников: 2." in output
    assert "Заказ Z-1 принят. Сумма: 2000.00 RUB." in output
    assert "ожидается «выполнен»" in output
    assert "не прошла ОТК" in output
    assert "Сырьё: 20 кг. Готовых деталей: 0." in output
    assert "Сырьё: 14 кг. Готовых деталей: 4." in output
    assert "Израсходовано 6 кг сырья." in output
    assert "Заказ Z-1 отгружен." in output
    assert "Сырьё: 14 кг. Готовых деталей: 0." in output


def test_bad_input_keeps_menu_open(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_input(
        monkeypatch,
        "2\nЦех\n1\n0\n3\n\nТокарь\n1300\n4\nS-1\nСталь\nxyz\n7800\n80\n1\n0\n",
    )
    assert main([]) == 0
    output = capsys.readouterr().out
    assert "площадь должна быть положительной" in output
    assert "имя и должность не могут быть пустыми" in output
    assert "неизвестный тип материала: xyz" in output
    assert "Цехов: 0. Сотрудников: 0." in output
    assert "Сырьё: 0 кг." in output


def test_source_entry_point_handles_end_of_input(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_input(monkeypatch, "3\n")
    entry = Path(__file__).resolve().parents[1] / "main.py"
    monkeypatch.setattr(sys, "argv", [str(entry)])
    with pytest.raises(SystemExit) as result:
        runpy.run_path(str(entry), run_name="__main__")
    assert result.value.code == 0
    assert "Выход." in capsys.readouterr().out


def test_demo_runs_from_another_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    original = sys.stdin
    assert main(["--demo"]) == 0
    assert sys.stdin is original
    output = capsys.readouterr().out
    assert "Сырьё: 14 кг. Готовых деталей: 4." in output
    assert "Заказ Z-1 отгружен." in output
    assert "Сырьё: 14 кг. Готовых деталей: 0." in output
