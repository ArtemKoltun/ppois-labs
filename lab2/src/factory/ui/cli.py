"""Запуск консольного приложения."""

import argparse
import sys
from pathlib import Path

from common.domain.address import Address
from factory.domain.management.department import Department
from factory.domain.management.factory import Factory
from factory.domain.warehouse.finished_goods_warehouse import FinishedGoodsWarehouse
from factory.domain.warehouse.raw_material_warehouse import RawMaterialWarehouse
from factory.domain.warehouse.warehouse import Warehouse
from factory.ui.menu import build_menu

_FACTORY_ADDRESS = ("Россия", "Москва", "Заводская", "1", "101000")
_FACTORY_NAME = "Автодеталь"
_DEPARTMENT_NAME = "Общий отдел"
_WAREHOUSE_AREA = 500
_WAREHOUSE_CAPACITY = 5000


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Завод автомобильных деталей")
    parser.add_argument("--demo", action="store_true", help="выполнить пример заказа")
    if not parser.parse_args(argv).demo:
        return _run_factory()

    example = Path("examples") / "production.txt"
    path = Path(sys.prefix) / example
    if not getattr(sys, "frozen", False) and not path.is_file():
        path = Path(__file__).resolve().parents[3] / example
    original = sys.stdin
    try:
        with path.open(encoding="utf-8") as commands:
            sys.stdin = commands
            return _run_factory()
    except OSError as error:
        parser.error(f"Не удалось прочитать пример заказа: {error}")
    finally:
        sys.stdin = original


def _run_factory() -> int:
    address = Address(*_FACTORY_ADDRESS)
    factory = Factory(_FACTORY_NAME, address)
    department = Department(_DEPARTMENT_NAME)
    factory.add_department(department)
    raw = Warehouse("Склад сырья", address, _WAREHOUSE_AREA, _WAREHOUSE_CAPACITY)
    finished = Warehouse(
        "Склад готовой продукции", address, _WAREHOUSE_AREA, _WAREHOUSE_CAPACITY
    )
    factory.add_warehouse(RawMaterialWarehouse(raw))
    factory.add_warehouse(FinishedGoodsWarehouse(finished))
    try:
        build_menu(factory, department).run()
    except (KeyboardInterrupt, EOFError):
        print("\nВыход.")
    return 0
