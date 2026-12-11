"""
Тесты класса Department.

Module: tests.factory.domain.management.test_department
"""

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------

import pytest

from factory.domain.management.department import Department
from factory.domain.personnel.employee import Employee

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestDepartment:
    """Проверки класса Department."""

    def test_creates(self, department: Department) -> None:
        """Отдел создаётся.

        Args:
            department: Фикстура отдела.
        """
        assert department.name == "Инженерный отдел"

    def test_empty_name_raises(self) -> None:
        """Пустое имя недопустимо."""
        with pytest.raises(ValueError):
            Department(name="")

    def test_add_employee(self, department: Department, employee: Employee) -> None:
        department.add_employee(employee)
        assert department.employees == (employee,)

    def test_remove_employee(self, department: Department, employee: Employee) -> None:
        department.add_employee(employee)
        department.remove_employee(employee)
        assert not department.employees

    def test_employee_from_another_department(self, employee: Employee) -> None:
        department = Department("Другой отдел")
        with pytest.raises(ValueError):
            department.add_employee(employee)
        assert not department.employees

    def test_has_head(self) -> None:
        """has_head проверяет руководителя."""
        without: Department = Department(name="X")
        with_head: Department = Department(name="Y", head_name="Иванов")
        assert not without.has_head()
        assert with_head.has_head()

    def test_equality(self, department: Department) -> None:
        """Равные по имени.

        Args:
            department: Фикстура отдела.
        """
        other: Department = Department(name="Инженерный отдел")
        assert department == other
        assert department != "not department"

    def test_hash(self, department: Department) -> None:
        """Хеш по имени.

        Args:
            department: Фикстура отдела.
        """
        other: Department = Department(name="Инженерный отдел")
        assert hash(department) == hash(other)

    def test_str(self, department: Department) -> None:
        """str возвращает имя.

        Args:
            department: Фикстура отдела.
        """
        assert "Инженерный отдел" in str(department)

    def test_parse(self) -> None:
        """from_string разбирает отдел."""
        d: Department = Department.from_string("Отдел, Иванов")
        assert d.name == "Отдел"
        assert d._head_name == "Иванов"
