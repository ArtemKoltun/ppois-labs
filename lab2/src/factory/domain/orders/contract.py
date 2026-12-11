"""
Договор с клиентом.

Module: factory.domain.orders.contract
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from datetime import date

from common.domain.money import Money
from factory.domain.orders.customer import Customer

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Contract:
    """Договор на поставку деталей.

    Attributes:
        _number: Номер договора.
        _customer: Клиент.
        _sign_date: Дата подписания.
        _valid_until: Срок действия.
        _total_amount: Общая сумма.
        _is_signed: Подписан ли.
    """

    def __init__(
        self,
        number: str,
        customer: Customer,
        sign_date: str,
        valid_until: str,
        total_amount: Money,
    ) -> None:
        """Создать договор.

        Args:
            number: Номер.
            customer: Клиент.
            sign_date: Дата подписания.
            valid_until: Срок действия.
            total_amount: Сумма.
        """
        begin = date.fromisoformat(sign_date)
        end = date.fromisoformat(valid_until)
        if end < begin:
            raise ValueError("Срок договора не может закончиться до подписания.")
        self._number: str = number
        self._customer: Customer = customer
        self._sign_date: date = begin
        self._valid_until: date = end
        self._total_amount: Money = total_amount
        self._is_signed: bool = False

    @property
    def number(self) -> str:
        """Номер договора.

        Returns:
            Строка.
        """
        return self._number

    @property
    def is_signed(self) -> bool:
        """Признак подписания.

        Returns:
            ``True``, если подписан.
        """
        return self._is_signed

    def sign(self) -> None:
        """Подписать договор.

        Returns:
            Ничего не возвращает.
        """
        self._is_signed = True

    def terminate(self) -> None:
        """Расторгнуть договор.

        Returns:
            Ничего не возвращает.
        """
        self._is_signed = False

    def is_valid(self, on_date: str | None = None) -> bool:
        """Проверить, действует ли договор на указанную дату или сегодня."""
        day = date.today() if on_date is None else date.fromisoformat(on_date)
        return self._is_signed and self._sign_date <= day <= self._valid_until

    def __eq__(self, other: object) -> bool:
        """Сравнить два договора.

        Args:
            other: Другой объект.

        Returns:
            ``True`` при совпадении номеров.
        """
        if not isinstance(other, Contract):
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
            f"{self._number}; {self._customer}; "
            f"{self._sign_date}; {self._valid_until}; "
            f"{self._total_amount.amount}"
        )
