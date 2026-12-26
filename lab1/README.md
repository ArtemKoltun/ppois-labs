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

## Запуск из wheel

Скачайте `ppois_lab1-0.1.3-py3-none-any.whl` из GitHub Releases.
В папке с пакетом выполните команды для Linux.

```bash
python3.12 -m venv ~/ppois-release/lab1
~/ppois-release/lab1/bin/python -m pip install --no-index --upgrade ./ppois_lab1-0.1.3-py3-none-any.whl
~/ppois-release/lab1/bin/ppois-lab1
```

Если окружение уже есть, пропустите первую команду. Без аргументов
программа предлагает пять примеров и открывает меню выбранной машины.
Пункт 2 выполняет один шаг, 3 запускает до остановки, 4 показывает правила.

Примеры устанавливаются в `~/ppois-release/lab1/examples`. Для запуска
с трассировкой или для работы со своим JSON можно передать путь явно.

```bash
cd ~/ppois-release
./lab1/bin/ppois-lab1 lab1/examples/turing_machine/binary_increment.json -log
./lab1/bin/ppois-lab1 lab1/examples/markov_algorithms/sort_ab.json -log
```

Сборка пакета из каталога `lab1` — `python -m pip wheel --no-deps . -w dist`.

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
