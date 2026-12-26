# Лабораторная работа № 1. Абстрактные машины

Реализованы машина Тьюринга и нормальные алгорифмы Маркова.
Для [запуска из релиза](../README.md#запуск-из-релиза) скачайте
`ppois-lab1` для Ubuntu или `ppois-lab1.exe` для Windows.

## Запуск из исходников

Требуется Python 3.12 или новее. Команды выполняются из корня репозитория.

```bash
cd lab1
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python main.py examples/turing_machine/unary_addition.json
python main.py examples/markov_algorithms/unary_addition.json
```

При передаче файла интерпретация начинается сразу. Флаг `-log` включает
пошаговый вывод, а `--interactive` открывает меню.

## Примеры

Без аргументов программа предлагает пять встроенных примеров.
После выбора примера пункт 2 выполняет один шаг, пункт 3 запускает
программу до остановки, пункт 4 показывает правила.

Для запуска со своим файлом передайте его путь. Из каталога исходников
`lab1` после локальной сборки можно запустить примеры с трассировкой.

```bash
./dist/ppois-lab1 examples/turing_machine/binary_increment.json -log
./dist/ppois-lab1 examples/markov_algorithms/sort_ab.json -log
```

## Тесты и документация

Команды выполняются из каталога исходников `lab1` после установки
зависимостей `.[dev]` и активации `.venv`.

```bash
pytest -q
mypy
ruff check .
python -m sphinx -W -b html docs docs/_build/html
```

Главная страница справочника создаётся в `docs/_build/html/index.html`.
