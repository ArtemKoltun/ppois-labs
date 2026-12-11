"""Запуск консольного приложения."""

from common.domain.address import Address
from factory.domain.management.department import Department
from factory.domain.management.factory import Factory
from factory.domain.warehouse.finished_goods_warehouse import FinishedGoodsWarehouse
from factory.domain.warehouse.raw_material_warehouse import RawMaterialWarehouse
from factory.domain.warehouse.warehouse import Warehouse
from factory.ui.menu import build_menu


def main() -> int:
    address = Address("Россия", "Москва", "Заводская", "1", "101000")
    factory = Factory("Автодеталь", address)
    department = Department("Общий отдел")
    factory.add_department(department)
    factory.add_warehouse(
        RawMaterialWarehouse(Warehouse("Склад сырья", address, area=500, capacity=5000))
    )
    factory.add_warehouse(
        FinishedGoodsWarehouse(
            Warehouse("Склад готовой продукции", address, area=500, capacity=5000)
        )
    )
    try:
        build_menu(factory, department).run()
    except (KeyboardInterrupt, EOFError):
        print("\nВыход.")
    return 0
