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
    if [[ pyproject.toml -nt .venv/.dev-ready ||
          ../requirements-build.txt -nt .venv/.dev-ready ||
          ! -x .venv/bin/pyinstaller || ! -x .venv/bin/pytest ]]; then
        "$python" -m pip install --disable-pip-version-check -q -e '.[dev]' -r ../requirements-build.txt
        touch .venv/.dev-ready
    fi

    "$python" -m ruff check .
    "$python" -m mypy
    "$python" -m pytest -q
    if [[ "$1" == lab1 ]]; then
        "$python" -m sphinx -W -E -b html docs docs/_build/html
    fi

    data=()
    if [[ -d examples ]]; then
        data=(--add-data "examples:examples")
    fi
    "$python" -m PyInstaller --onefile --console --noupx --python-option "X utf8" \
        --name "ppois-$1" --paths src "${data[@]}" main.py
    "$python" ../scripts/check_executable.py "dist/ppois-$1"
)

for project in lab[1-4]/pyproject.toml; do
    check_lab "${project%/pyproject.toml}"
done
