# Лабораторная работа № 1. Абстрактные машины

Реализованы машина Тьюринга и нормальные алгорифмы Маркова. Требуется
Python 3.12 или новее. Команды запуска выполняются из корня репозитория.

```bash
cd lab1
python -m pip install -e ".[dev]"
python main.py examples/turing_machine/unary_addition.json
python main.py examples/markov_algorithms/unary_addition.json
```

При передаче файла интерпретация начинается сразу. Флаг `-log` включает
пошаговый вывод, а `--interactive` открывает меню.

## Запуск из wheel

В каталоге `lab1` wheel собирается командой
`python -m pip wheel --no-deps . -w dist`. Пакет также доступен в артефактах CI.
Установка выполняется в отдельном виртуальном окружении.

```bash
python -m pip install dist/ppois_lab1-0.1.0-py3-none-any.whl
ppois-lab1 examples/turing_machine/unary_addition.json
ppois-lab1 examples/markov_algorithms/unary_addition.json
```

Команда принимает относительный или абсолютный путь к входному JSON-файлу.

## Тесты и документация

Команды выполняются из каталога `lab1`.

```bash
python -m pytest
python -m sphinx -W -b html docs docs/_build/html
```

Главная страница справочника создаётся в `docs/_build/html/index.html`.
