# Лабораторная работа № 1. Абстрактные машины

Реализованы машина Тьюринга и нормальные алгорифмы Маркова. Нужен Python 3.12
или новее. Запусти команды из корня репозитория.

```bash
cd lab1
python -m pip install -e ".[dev]"
python main.py examples/turing_machine/unary_addition.json
python main.py examples/markov_algorithms/unary_addition.json
```

Файл выполняется сразу. Добавь к команде `-log` для пошагового вывода или
`--interactive`, чтобы открыть меню.

## Тесты и документация

Команды выполняются из каталога `lab1`.

```bash
python -m pytest
python -m sphinx -W -b html docs docs/_build/html
```

Главная страница справочника создаётся в `docs/_build/html/index.html`.
