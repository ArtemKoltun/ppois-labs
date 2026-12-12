"""
Станок.

Module: factory.domain.equipment.machine
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from factory.domain.equipment.equipment import Equipment

_HIGH_POWER_THRESHOLD_KW = 15
_REVOLUTIONS_PER_OPERATION = 1000
_MAINTENANCE_THRESHOLD_HOURS = 1000


# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Machine(Equipment):
    """Станок.

    Attributes:
        _power_kw: Мощность в кВт.
        _max_rpm: Максимальные обороты.
        _accuracy_class: Класс точности.
    """

    def __init__(
        self,
        equipment: Equipment,
        power_kw: float,
        max_rpm: int,
        accuracy_class: str,
    ) -> None:
        """Создать станок.

        Args:
            equipment: Базовая единица оборудования.
            power_kw: Мощность.
            max_rpm: Максимальные обороты.
            accuracy_class: Класс точности.
        """
        super().__init__(
            name=equipment.name,
            inventory_number=equipment._inventory_number,
            purchase_year=equipment._purchase_year,
            status=equipment.status,
        )
        self._power_kw: float = power_kw
        self._max_rpm: int = max_rpm
        self._accuracy_class: str = accuracy_class

    def is_high_power(self) -> bool:
        """Проверить, мощный ли станок.

        Returns:
            ``True``, если мощность больше 15 кВт.
        """
        return self._power_kw > _HIGH_POWER_THRESHOLD_KW

    def calculate_output(self, minutes: float) -> int:
        """Рассчитать число операций за указанное время.

        Args:
            minutes: Длительность работы в минутах.

        Returns:
            Число операций.
        """
        return int(minutes * self._max_rpm / _REVOLUTIONS_PER_OPERATION)

    def needs_maintenance(self) -> bool:
        """Проверить, нужно ли ТО.

        Returns:
            ``True``, если отработано больше 1000 часов.
        """
        return self._hours_worked > _MAINTENANCE_THRESHOLD_HOURS
