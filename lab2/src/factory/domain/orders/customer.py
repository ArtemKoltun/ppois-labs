"""
Клиент завода.

Module: factory.domain.orders.customer
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from common.domain.address import Address

_COMPANY_INN_LENGTH = 10


# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Customer:
    """Клиент завода — покупатель деталей.

    Attributes:
        _name: Наименование организации.
        _address: Юридический адрес.
        _inn: ИНН.
        _contact_person: Контактное лицо.
        _phone: Телефон.
    """

    def __init__(
        self,
        name: str,
        address: Address,
        inn: str,
        contact_person: str,
        phone: str,
    ) -> None:
        """Создать клиента.

        Args:
            name: Наименование.
            address: Адрес.
            inn: ИНН.
            contact_person: Контактное лицо.
            phone: Телефон.

        Raises:
            ValueError: Если имя или ИНН пусты.
        """
        if not name:
            raise ValueError("имя клиента не может быть пустым")
        if not inn:
            raise ValueError("ИНН не может быть пустым")
        self._name: str = name
        self._address: Address = address
        self._inn: str = inn
        self._contact_person: str = contact_person
        self._phone: str = phone

    @property
    def name(self) -> str:
        """Наименование.

        Returns:
            Строка.
        """
        return self._name

    @property
    def inn(self) -> str:
        """ИНН.

        Returns:
            Строка.
        """
        return self._inn

    def is_company(self) -> bool:
        """Проверить, юридическое ли лицо.

        Returns:
            ``True``, если ИНН длиной 10 цифр.
        """
        return len(self._inn) == _COMPANY_INN_LENGTH

    def update_contact(self, person: str, phone: str) -> None:
        """Обновить контактные данные.

        Args:
            person: Контактное лицо.
            phone: Телефон.

        Returns:
            Ничего не возвращает.
        """
        self._contact_person = person
        self._phone = phone

    def __eq__(self, other: object) -> bool:
        """Сравнить двух клиентов.

        Args:
            other: Другой объект.

        Returns:
            ``True`` при совпадении ИНН.
        """
        if not isinstance(other, Customer):
            return NotImplemented
        return self._inn == other._inn

    def __hash__(self) -> int:
        """Вернуть хеш.

        Returns:
            Целое число.
        """
        return hash(self._inn)

    def __str__(self) -> str:
        """Вернуть текстовое представление.

        Returns:
            Строка с полями через точку с запятой.
        """
        return (
            f"{self._name}; {self._address.country}; "
            f"{self._address.city}; {self._address.street}; "
            f"{self._address.building}; {self._address.postal_code}; "
            f"{self._inn}; {self._contact_person}; {self._phone}"
        )
