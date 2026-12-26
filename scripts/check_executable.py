"""Проверка готовой программы из пустого каталога."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def run(program: Path, commands: str, *args: str) -> str:
    with TemporaryDirectory() as workdir:
        result = subprocess.run(
            [program, *args],
            cwd=workdir,
            input=commands,
            encoding="utf-8",
            stdout=subprocess.PIPE,
            check=True,
            timeout=60,
        )
    return result.stdout


def require_line(output: str, expected: str) -> None:
    if expected not in output.splitlines():
        raise SystemExit(f"Ожидалась строка «{expected}». Вывод программы:\n{output}")
    print(expected)


def check_machines(program: Path) -> None:
    results = (
        "Лента:   1100",
        "Лента:   1111",
        "Лента:   11111",
        "Слово:  11111",
        "Слово:  aaaabb",
    )
    for number, expected in enumerate(results, 1):
        output = run(program, f"{number}\n3\n0\n")
        require_line(output, expected)


def check_factory(program: Path) -> None:
    require_line(run(program, "0\n"), "Завод автомобильных деталей")
    output = run(program, "", "--demo")
    require_line(output, "Сырьё: 14 кг. Готовых деталей: 4.")
    if "Заказ Z-1 отгружен." not in output:
        raise SystemExit(f"Нет подтверждения отгрузки. Вывод программы:\n{output}")
    require_line(output, "Сырьё: 14 кг. Готовых деталей: 0.")


if __name__ == "__main__":
    program = Path(sys.argv[1]).resolve()
    if os.name == "nt":
        program = program.with_suffix(".exe")
    if program.stem == "ppois-lab1":
        check_machines(program)
    elif program.stem == "ppois-lab2":
        check_factory(program)
    else:
        run(program, "0\n")
