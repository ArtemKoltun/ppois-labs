"""
Рабочая смена.

Module: factory.domain.personnel.work_shift
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

from __future__ import annotations

from factory.domain.personnel.employee import Employee

_HOURS_PER_DAY = 24
_NIGHT_START_HOUR = 20
_NIGHT_END_HOUR = 6


# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class WorkShift:
    """Рабочая смена.

    Attributes:
        _name: Название смены.
        _start_hour: Час начала.
        _end_hour: Час окончания.
        _employees: Список сотрудников.
    """

    def __init__(
        self,
        name: str,
        start_hour: int,
        end_hour: int,
    ) -> None:
        """Создать смену.

        Args:
            name: Название.
            start_hour: Час начала.
            end_hour: Час окончания.

        Raises:
            ValueError: Если часы некорректны.
        """
        if not 0 <= start_hour < _HOURS_PER_DAY:
            raise ValueError("час начала вне диапазона")
        if not 0 <= end_hour <= _HOURS_PER_DAY:
            raise ValueError("час окончания вне диапазона")
        if start_hour == end_hour:
            raise ValueError("Смена должна длиться хотя бы час.")
        self._name: str = name
        self._start_hour: int = start_hour
        self._end_hour: int = end_hour
        self._employees: list[Employee] = []

    @property
    def name(self) -> str:
        """Название смены.

        Returns:
            Строка.
        """
        return self._name

    @property
    def start_hour(self) -> int:
        """Час начала смены.

        Returns:
            Целое число от 0 до 23.
        """
        return self._start_hour

    @property
    def end_hour(self) -> int:
        """Час окончания смены.

        Returns:
            Целое число от 0 до 24.
        """
        return self._end_hour

    def add_employee(self, employee: Employee) -> None:
        """Добавить сотрудника в смену.

        Args:
            employee: Сотрудник.

        Returns:
            Ничего не возвращает.
        """
        employee.ensure_available()
        if employee in self._employees:
            raise ValueError("Сотрудник уже записан на смену.")
        self._employees.append(employee)

    def remove_employee(self, employee: Employee) -> None:
        """Убрать сотрудника из смены.

        Args:
            employee: Сотрудник.

        Returns:
            Ничего не возвращает.
        """
        if employee in self._employees:
            self._employees.remove(employee)

    def duration(self) -> int:
        """Вернуть длительность смены.

        Returns:
            Часы.
        """
        hours = self._end_hour - self._start_hour
        return hours if hours > 0 else hours + _HOURS_PER_DAY

    def employee_count(self) -> int:
        """Вернуть число сотрудников.

        Returns:
            Целое число.
        """
        return len(self._employees)

    def is_night_shift(self) -> bool:
        """Проверить, ночная ли смена.

        Returns:
            ``True``, если начало в 20:00 или позже либо до 6:00.
        """
        return (
            self._start_hour >= _NIGHT_START_HOUR
            or self._start_hour < _NIGHT_END_HOUR
        )

    def __eq__(self, other: object) -> bool:
        """Сравнить две смены.

        Args:
            other: Другой объект.

        Returns:
            ``True`` при совпадении названий.
        """
        if not isinstance(other, WorkShift):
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
        return f"{self._name}, {self._start_hour}, {self._end_hour}"
