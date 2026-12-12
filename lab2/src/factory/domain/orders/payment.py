"""
Платёж по счёту.

Module: factory.domain.orders.payment
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from common.domain.money import Money
from common.exceptions.order_exceptions import InvalidOrderError
from factory.domain.orders.invoice import Invoice

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Payment:
    """Платёж по счёту.

    Attributes:
        _invoice: Счёт.
        _amount: Сумма платежа.
        _date: Дата платежа.
        _method: Способ оплаты.
    """

    def __init__(
        self,
        invoice: Invoice,
        amount: Money,
        date: str,
        method: str = "bank_transfer",
    ) -> None:
        """Создать платёж.

        Args:
            invoice: Счёт.
            amount: Сумма.
            date: Дата.
            method: Способ оплаты.
        """
        self._invoice: Invoice = invoice
        self._amount: Money = amount
        self._date: str = date
        self._method: str = method

    @property
    def amount(self) -> Money:
        """Сумма платежа.

        Returns:
            Денежная сумма.
        """
        return self._amount

    @property
    def method(self) -> str:
        """Способ оплаты.

        Returns:
            Строка.
        """
        return self._method

    def covers_invoice(self) -> bool:
        """Проверить, покрывает ли платёж счёт.

        Returns:
            ``True``, если сумма не меньше суммы счёта.
        """
        due = self._invoice.amount
        return (
            self._amount.currency == due.currency
            and self._amount.amount >= due.amount
        )

    def apply(self) -> None:
        """Закрыть счёт платежом достаточной суммы в валюте счёта."""
        if not self.covers_invoice():
            raise InvalidOrderError("Сумма или валюта платежа не соответствует счёту.")
        self._invoice.mark_paid()

    def is_electronic(self) -> bool:
        """Проверить, электронный ли платёж.

        Returns:
            ``True``, если способ не «cash».
        """
        return self._method != "cash"

    def __eq__(self, other: object) -> bool:
        """Сравнить два платежа.

        Args:
            other: Другой объект.

        Returns:
            ``True`` при совпадении счёта и даты.
        """
        if not isinstance(other, Payment):
            return NotImplemented
        return (
            self._invoice == other._invoice
            and self._date == other._date
        )

    def __hash__(self) -> int:
        """Вернуть хеш.

        Returns:
            Целое число.
        """
        return hash((self._invoice, self._date))

    def __str__(self) -> str:
        """Вернуть текстовое представление.

        Returns:
            Строка с полями через точку с запятой.
        """
        return (
            f"{self._invoice}; {self._amount.amount}; "
            f"{self._date}; {self._method}"
        )
