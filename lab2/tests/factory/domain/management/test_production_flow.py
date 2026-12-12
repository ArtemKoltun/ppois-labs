"""Учёт сырья, готовых деталей и заказов при выпуске."""

import pytest

from common.domain.address import Address
from common.enums.order_status import OrderStatus
from common.exceptions.material_exceptions import InsufficientMaterialError
from common.exceptions.order_exceptions import (
    InvalidOrderError,
    OrderNotFoundError,
    ProductionDeadlineMissedError,
)
from factory.domain.management.factory import Factory
from factory.domain.materials.material_batch import MaterialBatch
from factory.domain.materials.supplier import Supplier
from factory.domain.orders.order import Order
from factory.domain.warehouse.finished_goods_warehouse import FinishedGoodsWarehouse
from factory.domain.warehouse.raw_material_warehouse import RawMaterialWarehouse
from factory.domain.warehouse.warehouse import Warehouse
from factory.domain.workshops.quality_inspection import QualityInspection


@pytest.fixture
def factory(address: Address, order: Order, supplier: Supplier) -> Factory:
    factory = Factory("Автодеталь", address)
    raw = RawMaterialWarehouse(Warehouse("Сырьё", address, 10, 500))
    finished = FinishedGoodsWarehouse(Warehouse("Готовые детали", address, 10, 300))
    factory.add_warehouse(raw)
    factory.add_warehouse(finished)
    raw.accept_material(MaterialBatch(order.part.material, supplier, 450, "S-1"))
    factory.accept_order(order)
    return factory


def _inspect(
    order: Order, batch_size: int, passed: int, inspection_date: str = "2026-06-01"
) -> QualityInspection:
    inspection = QualityInspection(order.part, "Ольга", batch_size, inspection_date)
    inspection.record_pass(passed)
    return inspection


def test_production_and_shipping(factory: Factory, order: Order) -> None:
    raw = factory.find_warehouse(RawMaterialWarehouse)
    finished = factory.find_warehouse(FinishedGoodsWarehouse)
    inspection = _inspect(order, 110, 108)

    batch = factory.register_production(order.number, "S-1", inspection)
    status_after_production = order.status
    assert status_after_production is OrderStatus.COMPLETED
    assert raw.current_load == 285
    assert raw.find_batch("S-1").quantity == 285
    assert finished.current_load == 162
    assert finished.parts_count() == 108
    assert factory.find_production_batch(order.number) is batch
    assert batch.total_material_used() == 165

    factory.ship_order(order.number)
    assert order.status is OrderStatus.SHIPPED
    assert finished.parts_count() == 8
    assert finished.current_load == 12
    with pytest.raises(InvalidOrderError):
        factory.ship_order(order.number)
    assert finished.parts_count() == 8


@pytest.mark.parametrize(
    ("batch_size", "passed", "error"),
    [
        (100, 99, InvalidOrderError),
        (301, 301, InsufficientMaterialError),
        (201, 201, ValueError),
    ],
)
def test_rejected_production_keeps_stock(
    factory: Factory,
    order: Order,
    batch_size: int,
    passed: int,
    error: type[Exception],
) -> None:
    inspection = _inspect(order, batch_size, passed)
    with pytest.raises(error):
        factory.register_production(order.number, "S-1", inspection)
    assert order.status is OrderStatus.NEW
    raw = factory.find_warehouse(RawMaterialWarehouse)
    assert raw.current_load == raw.find_batch("S-1").quantity == 450
    assert factory.find_warehouse(FinishedGoodsWarehouse).parts_count() == 0


def test_missed_deadline_keeps_stock(factory: Factory, order: Order) -> None:
    inspection = _inspect(order, 100, 100, "2026-06-02")
    with pytest.raises(ProductionDeadlineMissedError):
        factory.register_production(order.number, "S-1", inspection)
    assert order.status is OrderStatus.NEW
    assert factory.find_warehouse(RawMaterialWarehouse).current_load == 450
    with pytest.raises(InvalidOrderError):
        factory.find_production_batch(order.number)


def test_order_lookup_and_duplicate(factory: Factory, order: Order) -> None:
    with pytest.raises(OrderNotFoundError):
        factory.find_order("нет такого номера")
    with pytest.raises(InvalidOrderError):
        factory.accept_order(order)
    assert factory.orders_count() == 1
