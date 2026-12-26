"""
Конфигурация Sphinx для документации лабораторной работы №1.

Module: docs.conf
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

import sys
import tomllib
from pathlib import Path

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------

lab_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(lab_root / "src"))


# ---------------------------------------------------------------------------
# Project information
# ---------------------------------------------------------------------------

project = "PPOIS Lab 1"
copyright = "2026"
with (lab_root / "pyproject.toml").open("rb") as metadata:
    release = tomllib.load(metadata)["project"]["version"]


# ---------------------------------------------------------------------------
# Sphinx configuration
# ---------------------------------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
]

autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
    "member-order": "bysource",
}

napoleon_google_docstring = True
napoleon_numpy_docstring = False

exclude_patterns = ["_build"]

html_theme = "alabaster"

language = "ru"
