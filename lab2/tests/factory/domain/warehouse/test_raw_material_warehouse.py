"""
Тесты класса RawMaterialWarehouse.

Module: tests.factory.domain.warehouse.test_raw_material_warehouse
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

import pytest

from common.domain.address import Address
from common.exceptions.material_exceptions import InsufficientMaterialError
from factory.domain.materials.material import Material
from factory.domain.materials.material_batch import MaterialBatch
from factory.domain.materials.supplier import Supplier
from factory.domain.warehouse.raw_material_warehouse import (
    RawMaterialWarehouse,
)
from factory.domain.warehouse.warehouse import Warehouse

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_base(address: Address) -> Warehouse:
    """Создать базовый склад.

    Args:
        address: Адрес.

    Returns:
        Объект ``Warehouse``.
    """
    return Warehouse(
        name="Сырьевой",
        address=address,
        area=500.0,
        capacity=5000.0,
    )


def _make_raw(
    address: Address,
    temp: float = 5.0,
) -> RawMaterialWarehouse:
    """Создать склад сырья.

    Args:
        address: Адрес.
        temp: Минимальная температура.

    Returns:
        Объект ``RawMaterialWarehouse``.
    """
    return RawMaterialWarehouse(
        warehouse=_make_base(address),
        min_temperature=temp,
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestRawMaterialWarehouse:
    """Проверки класса RawMaterialWarehouse."""

    def test_creates(self, address: Address) -> None:
        """Склад создаётся.

        Args:
            address: Фикстура адреса.
        """
        raw: RawMaterialWarehouse = _make_raw(address)
        assert raw.name == "Сырьевой"
        assert raw.materials_count() == 0

    def test_accept_material(
        self,
        address: Address,
        steel: Material,
        supplier: Supplier,
    ) -> None:
        """accept_material добавляет.

        Args:
            address: Фикстура адреса.
            steel: Фикстура материала.
        """
        raw: RawMaterialWarehouse = _make_raw(address)
        raw.accept_material(MaterialBatch(steel, supplier, 10.0, "S-1"))
        assert raw.materials_count() == 1
        assert raw.has_material(steel)
        assert raw.current_load == 10.0
        raw.consume("S-1", 10.0)
        assert raw.current_load == 0.0
        assert raw.materials_count() == 0
        assert not raw.has_material(steel)

    def test_batch_changes_outside_warehouse_do_not_change_stock(
        self, address: Address, steel: Material, supplier: Supplier
    ) -> None:
        raw = _make_raw(address)
        batch = MaterialBatch(steel, supplier, 10.0, "S-1")
        raw.accept_material(batch)

        batch.add(15.0)
        snapshot = raw.find_batch("S-1")
        snapshot.consume(5.0)

        assert raw.find_batch("S-1").quantity == raw.current_load == 10.0
        raw.consume("S-1", 3.0)
        assert raw.find_batch("S-1").quantity == raw.current_load == 7.0
        assert batch.quantity == 25.0
        assert snapshot.quantity == 5.0

    def test_replenishment_checks_combined_stock(
        self, address: Address, steel: Material, supplier: Supplier
    ) -> None:
        raw = _make_raw(address)
        raw.accept_material(MaterialBatch(steel, supplier, 2000.0, "S-1"))
        raw.accept_material(MaterialBatch(steel, supplier, 1000.0, "S-2"))
        raw.replenish("S-1", 2000.0)
        assert raw.find_batch("S-1").quantity == 4000.0
        assert raw.current_load == raw.capacity
        assert raw.fill_ratio() == 1.0

        with pytest.raises(ValueError, match="ёмкость"):
            raw.replenish("S-1", 1.0)
        with pytest.raises(InsufficientMaterialError):
            raw.consume("S-2", 1001.0)
        assert raw.find_batch("S-1").quantity == 4000.0
        assert raw.find_batch("S-2").quantity == 1000.0
        assert raw.current_load == raw.capacity

    def test_generic_load_cannot_remove_tracked_raw_material(
        self, address: Address, steel: Material, supplier: Supplier
    ) -> None:
        raw = _make_raw(address)
        raw.accept_material(MaterialBatch(steel, supplier, 2000.0, "S-1"))
        raw.add_load(1000.0)
        assert raw.current_load == 3000.0
        with pytest.raises(ValueError, match="ёмкость"):
            raw.add_load(2001.0)
        raw.remove_load(3000.0)
        assert raw.current_load == raw.find_batch("S-1").quantity == 2000.0

    def test_needs_heating(self, address: Address) -> None:
        """needs_heating проверяет температуру.

        Args:
            address: Фикстура адреса.
        """
        warm: RawMaterialWarehouse = _make_raw(address, temp=15.0)
        cold: RawMaterialWarehouse = _make_raw(address, temp=5.0)
        assert warm.needs_heating()
        assert not cold.needs_heating()
