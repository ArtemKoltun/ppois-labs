"""
Отдел завода.

Module: factory.domain.management.department
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from typing import TYPE_CHECKING

from common.abstract.readable import Readable
from common.abstract.writable import Writable

if TYPE_CHECKING:
    from factory.domain.personnel.employee import Employee

# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Department(Readable, Writable):
    """Административный отдел завода.

    Attributes:
        _name: Наименование отдела.
        _head_name: Имя руководителя.
        _employees: Сотрудники отдела.
    """

    def __init__(
        self,
        name: str,
        head_name: str = "",
    ) -> None:
        """Создать отдел.

        Args:
            name: Наименование.
            head_name: Имя руководителя.

        Raises:
            ValueError: Если имя пустое.
        """
        if not name:
            raise ValueError("имя отдела не может быть пустым")
        self._name: str = name
        self._head_name: str = head_name
        self._employees: list[Employee] = []

    @classmethod
    def _parse(cls, text: str) -> Department:
        """Разобрать отдел из строки.

        Args:
            text: Строка с полями через запятую.

        Returns:
            Новый экземпляр.
        """
        parts: list[str] = [p.strip() for p in text.split(",")]
        return cls(name=parts[0], head_name=parts[1])

    @property
    def name(self) -> str:
        """Наименование отдела.

        Returns:
            Строка.
        """
        return self._name

    @property
    def employees(self) -> tuple[Employee, ...]:
        return tuple(self._employees)

    def add_employee(self, employee: Employee) -> None:
        """Зарегистрировать сотрудника в его отделе."""
        if employee.department is not self:
            raise ValueError("Сотрудник назначен в другой отдел.")
        self._employees.append(employee)

    def remove_employee(self, employee: Employee) -> None:
        """Удалить сотрудника из списка отдела."""
        self._employees.remove(employee)

    def has_head(self) -> bool:
        """Проверить, есть ли руководитель.

        Returns:
            ``True``, если имя задано.
        """
        return bool(self._head_name)

    def __eq__(self, other: object) -> bool:
        """Сравнить два отдела.

        Args:
            other: Другой объект.

        Returns:
            ``True`` при совпадении наименований.
        """
        if not isinstance(other, Department):
            return NotImplemented
        return self._name == other._name

    def __hash__(self) -> int:
        """Вернуть хеш.

        Returns:
            Целое число.
        """
        return hash(self._name)

    def __str__(self) -> str:
        """Вернуть текстовое представление.

        Returns:
            Строка с полями через запятую.
        """
        return f"{self._name}, {self._head_name}"
