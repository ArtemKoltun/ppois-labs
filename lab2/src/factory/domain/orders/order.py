"""
Заказ клиента.

Module: factory.domain.orders.order
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from datetime import date

from common.domain.money import Money
from common.enums.order_status import OrderStatus
from common.exceptions.order_exceptions import (
    InvalidOrderError,
    ProductionDeadlineMissedError,
)
from factory.domain.orders.customer import Customer
from factory.domain.parts.part import Part

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Order:
    """Заказ клиента на изготовление деталей.

    Attributes:
        _number: Номер заказа.
        _customer: Клиент.
        _part: Деталь.
        _quantity: Количество.
        _price: Цена за единицу.
        _status: Статус.
        _deadline: Срок.
        _created_date: Дата создания.
        _notes: Примечания.
    """

    def __init__(
        self,
        number: str,
        customer: Customer,
        part: Part,
        quantity: int,
        price: Money,
        deadline: str,
        created_date: str,
    ) -> None:
        """Создать заказ.

        Args:
            number: Номер.
            customer: Клиент.
            part: Деталь.
            quantity: Количество.
            price: Цена за единицу.
            deadline: Срок.
            created_date: Дата создания.

        Raises:
            InvalidOrderError: Если данные некорректны.
        """
        if not number:
            raise InvalidOrderError("номер не может быть пустым")
        if quantity <= 0:
            raise InvalidOrderError(
                "количество должно быть положительным"
            )
        self._number: str = number
        self._customer: Customer = customer
        self._part: Part = part
        self._quantity: int = quantity
        self._price: Money = price
        self._status: OrderStatus = OrderStatus.NEW
        self._deadline: str = deadline
        self._created_date: str = created_date
        self._notes: str = ""

    @property
    def number(self) -> str:
        """Номер заказа.

        Returns:
            Строка.
        """
        return self._number

    @property
    def customer(self) -> Customer:
        """Клиент.

        Returns:
            Объект клиента.
        """
        return self._customer

    @property
    def quantity(self) -> int:
        """Количество деталей.

        Returns:
            Целое число.
        """
        return self._quantity

    @property
    def part(self) -> Part:
        return self._part

    @property
    def status(self) -> OrderStatus:
        """Статус заказа.

        Returns:
            Элемент перечисления.
        """
        return self._status

    def total_price(self) -> Money:
        """Рассчитать полную стоимость заказа.

        Returns:
            Денежная сумма.
        """
        return self._price.multiply(float(self._quantity))

    def start(self) -> None:
        """Запустить новый заказ в производство."""
        self.require_status(OrderStatus.NEW)
        self._status = OrderStatus.IN_PROGRESS

    def complete(self) -> None:
        """Завершить заказ, запущенный в производство."""
        self.require_status(OrderStatus.IN_PROGRESS)
        self._status = OrderStatus.COMPLETED

    def ship(self) -> None:
        """Отгрузить завершённый заказ."""
        self.require_status(OrderStatus.COMPLETED)
        self._status = OrderStatus.SHIPPED

    def cancel(self) -> None:
        """Отменить заказ до завершения производства."""
        if not self.is_active():
            raise InvalidOrderError(f"Заказ {self._number} уже закрыт.")
        self._status = OrderStatus.CANCELLED

    def require_status(self, expected: OrderStatus) -> None:
        if self._status is not expected:
            raise InvalidOrderError(
                f"Заказ {self._number}: статус «{self._status}», "
                f"ожидается «{expected}»."
            )

    def require_production_deadline(self, produced_date: str) -> None:
        """Проверить срок выпуска, включая последний день."""
        if date.fromisoformat(produced_date) > date.fromisoformat(self._deadline):
            raise ProductionDeadlineMissedError(
                f"Пропущен срок выпуска по заказу {self._number}: {self._deadline}."
            )

    def is_active(self) -> bool:
        """Проверить, активен ли заказ.

        Returns:
            ``True``, если заказ не завершён.
        """
        return self._status in (
            OrderStatus.NEW,
            OrderStatus.IN_PROGRESS,
        )

    def __eq__(self, other: object) -> bool:
        """Сравнить два заказа.

        Args:
            other: Другой объект.

        Returns:
            ``True`` при совпадении номеров.
        """
        if not isinstance(other, Order):
            return NotImplemented
        return self._number == other._number

    def __hash__(self) -> int:
        """Вернуть хеш.

        Returns:
            Целое число.
        """
        return hash(self._number)

    def __str__(self) -> str:
        """Вернуть текстовое представление.

        Returns:
            Строка с полями через точку с запятой.
        """
        return (
            f"{self._number}; {self._customer}; {self._part}; "
            f"{self._quantity}; {self._price.amount}; "
            f"{self._deadline}; {self._created_date}"
        )
