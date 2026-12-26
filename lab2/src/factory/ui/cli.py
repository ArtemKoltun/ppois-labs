"""Запуск консольного приложения."""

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


def main() -> int:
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
