#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONPATH PYTHONHOME

check_lab() (
    cd "$1"
    printf '\n=== %s ===\n' "$1"
    python=.venv/bin/python
    if [[ ! -x "$python" ]]; then
        python3.12 -m venv .venv
    fi
    if [[ pyproject.toml -nt .venv/.dev-ready || ! -x .venv/bin/pytest ]]; then
        "$python" -m pip install --disable-pip-version-check -q -e '.[dev]'
        touch .venv/.dev-ready
    fi

    "$python" -m ruff check .
    "$python" -m mypy
    "$python" -m pytest -q
    if [[ "$1" == lab1 ]]; then
        "$python" -m sphinx -W -E -b html docs docs/_build/html
    fi
    "$python" -m pip wheel --no-index --no-build-isolation --no-deps . -w dist
)

check_lab lab1
check_lab lab2
