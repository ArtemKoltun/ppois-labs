"""
Счёт на оплату.

Module: factory.domain.orders.invoice
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from datetime import date

from common.domain.money import Money
from common.exceptions.order_exceptions import InvalidOrderError
from factory.domain.orders.customer import Customer
from factory.domain.orders.order import Order

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Invoice:
    """Счёт на оплату заказа.

    Attributes:
        _number: Номер счёта.
        _order: Заказ.
        _customer: Клиент.
        _amount: Сумма.
        _issue_date: Дата выставления.
        _due_date: Последний день оплаты.
        _is_paid: Признак оплаты.
        _is_cancelled: Признак отмены.
    """

    def __init__(
        self,
        number: str,
        order: Order,
        customer: Customer,
        amount: Money,
        issue_date: str,
        due_date: str | None = None,
    ) -> None:
        """Создать счёт.

        Args:
            number: Номер.
            order: Заказ.
            customer: Клиент.
            amount: Сумма.
            issue_date: Дата.
            due_date: Срок оплаты, по умолчанию в день выставления.
        """
        self._number: str = number
        self._order: Order = order
        self._customer: Customer = customer
        self._amount: Money = amount
        self._issue_date: str = issue_date
        issued = date.fromisoformat(issue_date)
        self._due_date: date = (
            issued if due_date is None else date.fromisoformat(due_date)
        )
        if self._due_date < issued:
            raise ValueError("Срок оплаты не может быть раньше даты счёта.")
        self._is_paid: bool = False
        self._is_cancelled: bool = False

    @property
    def number(self) -> str:
        """Номер счёта.

        Returns:
            Строка.
        """
        return self._number

    @property
    def amount(self) -> Money:
        """Сумма счёта.

        Returns:
            Денежная сумма.
        """
        return self._amount

    @property
    def is_paid(self) -> bool:
        """Признак оплаты.

        Returns:
            ``True``, если оплачен.
        """
        return self._is_paid

    def mark_paid(self) -> None:
        """Отметить счёт как оплаченный.

        Returns:
            Ничего не возвращает.
        """
        if self._is_paid or self._is_cancelled:
            raise InvalidOrderError(f"Счёт {self._number} уже закрыт.")
        self._is_paid = True

    def cancel(self) -> None:
        """Отменить счёт.

        Returns:
            Ничего не возвращает.
        """
        if self._is_paid:
            raise InvalidOrderError(f"Счёт {self._number} уже оплачен.")
        self._is_cancelled = True

    def is_overdue(self, current_date: str) -> bool:
        """Проверить, просрочен ли счёт.

        Args:
            current_date: Текущая дата.

        Returns:
            ``True``, если не оплачен и дата позже.

        Note:
            Простое сравнение строк в формате ISO работает
            корректно для дат в формате ``"YYYY-MM-DD"``.
        """
        return (
            not self._is_paid and not self._is_cancelled
            and date.fromisoformat(current_date) > self._due_date
        )

    def __eq__(self, other: object) -> bool:
        """Сравнить два счёта.

        Args:
            other: Другой объект.

        Returns:
            ``True`` при совпадении номеров.
        """
        if not isinstance(other, Invoice):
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
            f"{self._number}; {self._order}; {self._customer}; "
            f"{self._amount.amount}; {self._issue_date}"
        )
