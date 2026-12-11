"""
Склад сырья.

Module: factory.domain.warehouse.raw_material_warehouse
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from factory.domain.materials.material import Material
from factory.domain.materials.material_batch import MaterialBatch
from factory.domain.warehouse.warehouse import Warehouse

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class RawMaterialWarehouse(Warehouse):
    """Склад сырья и материалов.

    Attributes:
        _batches: Партии сырья по номеру.
        _min_temperature: Минимальная температура хранения.
    """

    def __init__(
        self,
        warehouse: Warehouse,
        min_temperature: float = 0.0,
    ) -> None:
        """Создать склад сырья.

        Args:
            warehouse: Базовый склад.
            min_temperature: Минимальная температура.
        """
        super().__init__(
            name=warehouse.name,
            address=warehouse._address,
            area=warehouse._area,
            capacity=warehouse._capacity,
        )
        self._batches: dict[str, MaterialBatch] = {}
        self._min_temperature: float = min_temperature

    def accept_material(self, batch: MaterialBatch) -> None:
        """Принять партию и учесть её массу в загрузке склада."""
        if batch.number in self._batches:
            raise ValueError(f"Партия {batch.number} уже принята.")
        self.add_load(batch.quantity)
        self._batches[batch.number] = batch

    def find_batch(self, number: str) -> MaterialBatch:
        if number not in self._batches:
            raise ValueError(f"Партия {number} не найдена.")
        return self._batches[number]

    def consume(self, number: str, amount: float) -> None:
        """Списать сырьё из указанной партии и пересчитать загрузку."""
        self.find_batch(number).consume(amount)
        self.remove_load(amount)

    def materials_count(self) -> int:
        """Вернуть число видов материалов.

        Returns:
            Целое число.
        """
        return len({
            batch.material for batch in self._batches.values() if not batch.is_empty()
        })

    def has_material(self, material: Material) -> bool:
        """Проверить наличие материала.

        Args:
            material: Материал.

        Returns:
            ``True``, если есть.
        """
        return any(
            batch.material == material and not batch.is_empty()
            for batch in self._batches.values()
        )

    def needs_heating(self) -> bool:
        """Проверить, нужно ли отопление.

        Returns:
            ``True``, если минимальная температура выше 10.
        """
        return self._min_temperature > 10
