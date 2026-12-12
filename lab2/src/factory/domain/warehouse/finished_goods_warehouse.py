"""
Склад готовой продукции.

Module: factory.domain.warehouse.finished_goods_warehouse
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from factory.domain.materials.material import Material
from factory.domain.parts.part import Part
from factory.domain.warehouse.warehouse import Warehouse

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class FinishedGoodsWarehouse(Warehouse):
    """Склад готовой продукции.

    Attributes:
        _finished_parts: Количество деталей по виду и материалу.
        _shipping_dock: Наличие отгрузочной площадки.
    """

    def __init__(
        self,
        warehouse: Warehouse,
        shipping_dock: bool = True,
    ) -> None:
        """Создать склад готовой продукции.

        Args:
            warehouse: Базовый склад.
            shipping_dock: Наличие отгрузочной площадки.
        """
        super().__init__(
            name=warehouse.name,
            address=warehouse._address,
            area=warehouse._area,
            capacity=warehouse._capacity,
        )
        self._finished_parts: dict[tuple[Part, Material], int] = {}
        self._shipping_dock: bool = shipping_dock

    def accept_part(self, part: Part, quantity: int = 1) -> None:
        """Принять готовые детали с учётом вместимости склада."""
        if quantity <= 0:
            raise ValueError("Количество деталей должно быть положительным.")
        self.add_load(part.weight * quantity)
        key = (part, part.material)
        self._finished_parts[key] = self._finished_parts.get(key, 0) + quantity

    def parts_count(self) -> int:
        """Вернуть число готовых деталей.

        Returns:
            Целое число.
        """
        return sum(self._finished_parts.values())

    def ship(self, part: Part, quantity: int = 1) -> bool:
        """Отгрузить нужное количество деталей через отгрузочную площадку."""
        if quantity <= 0:
            raise ValueError("Количество деталей должно быть положительным.")
        key = (part, part.material)
        available = self._finished_parts.get(key, 0)
        if not self.can_ship() or available < quantity:
            return False
        self.remove_load(part.weight * quantity)
        if available == quantity:
            del self._finished_parts[key]
        else:
            self._finished_parts[key] = available - quantity
        return True

    def can_ship(self) -> bool:
        """Проверить возможность отгрузки.

        Returns:
            ``True``, если есть отгрузочная площадка.
        """
        return self._shipping_dock
