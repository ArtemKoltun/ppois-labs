"""Консольное меню завода."""

from __future__ import annotations

from datetime import date
from functools import partial

from common.domain.address import Address
from common.domain.money import Money
from common.enums.material_type import MaterialType
from common.enums.part_type import PartType
from common.ui.menu import Menu, MenuItem
from common.ui.prompts import ask_float, ask_int, ask_str
from factory.domain.management.department import Department
from factory.domain.management.factory import Factory
from factory.domain.materials.material import Material
from factory.domain.materials.material_batch import MaterialBatch
from factory.domain.materials.supplier import Supplier
from factory.domain.orders.customer import Customer
from factory.domain.orders.order import Order
from factory.domain.parts.part import Part
from factory.domain.parts.specification import Specification
from factory.domain.personnel.employee import Employee
from factory.domain.warehouse.finished_goods_warehouse import FinishedGoodsWarehouse
from factory.domain.warehouse.raw_material_warehouse import RawMaterialWarehouse
from factory.domain.workshops.quality_inspection import QualityInspection
from factory.domain.workshops.workshop import Workshop

_ADDRESS_FIELDS = ("страна", "город", "улица", "дом", "индекс")


def build_menu(factory: Factory, department: Department) -> Menu:
    return Menu(
        "Завод автомобильных деталей",
        [
            MenuItem("Состояние завода", partial(_show_factory, factory, department)),
            MenuItem("Добавить цех", partial(_add_workshop, factory)),
            MenuItem("Нанять сотрудника", partial(_hire, department)),
            MenuItem("Принять сырьё", partial(_accept_material, factory)),
            MenuItem("Принять заказ", partial(_accept_order, factory)),
            MenuItem(
                "Зарегистрировать выпуск и результат ОТК", partial(_produce, factory)
            ),
            MenuItem("Отгрузить заказ", partial(_ship, factory)),
        ],
    )


def _show_factory(factory: Factory, department: Department) -> None:
    raw = factory.find_warehouse(RawMaterialWarehouse)
    finished = factory.find_warehouse(FinishedGoodsWarehouse)
    print(f"Завод: {factory.name}, {factory.address.full()}")
    print(
        f"Цехов: {factory.workshops_count()}. Сотрудников: {len(department.employees)}."
    )
    print(f"Сырьё: {raw.current_load:g} кг. Готовых деталей: {finished.parts_count()}.")
    print(
        f"Заказов: {factory.orders_count()}. В работе: {factory.active_orders_count()}."
    )


def _add_workshop(factory: Factory) -> None:
    workshop = Workshop(
        name=ask_str("Название цеха: "),
        number=ask_int("Номер цеха: ", 1),
        area=ask_float("Площадь (м²): "),
    )
    factory.add_workshop(workshop)
    print(f"Цех «{workshop.name}» добавлен.")


def _hire(department: Department) -> None:
    employee = Employee(
        name=ask_str("ФИО: "),
        position=ask_str("Должность: "),
        salary=Money(ask_float("Оклад: ")),
        hire_date=date.today().isoformat(),
        department=department,
    )
    department.add_employee(employee)
    print(f"Сотрудник «{employee.name}» принят.")


def _read_address() -> Address:
    labels = ", ".join(_ADDRESS_FIELDS)
    fields = ask_str(f"Адрес ({labels}): ").split(",")
    if len(fields) != len(_ADDRESS_FIELDS):
        raise ValueError("Укажите пять полей адреса через запятую.")
    return Address(*(field.strip() for field in fields))


def _accept_material(factory: Factory) -> None:
    raw = factory.find_warehouse(RawMaterialWarehouse)
    number = ask_str("Номер партии: ")
    types = "/".join(kind.value for kind in MaterialType)
    material = Material(
        name=ask_str("Название материала: "),
        material_type=ask_str(f"Тип ({types}): ").lower(),
        density=ask_float("Плотность (кг/м³): "),
        cost_per_kg=ask_float("Цена за кг: "),
    )
    weight = ask_float("Масса партии (кг): ")
    supplier = Supplier(
        name=ask_str("Поставщик: "),
        address=_read_address(),
        contact_person=ask_str("Контактное лицо: "),
        phone=ask_str("Телефон: "),
    )
    raw.accept_material(MaterialBatch(material, supplier, weight, number))
    print(f"Партия {number} принята. Всего сырья: {raw.current_load:g} кг.")


def _read_part(material: Material) -> Part:
    name = ask_str("Название детали: ")
    types = "/".join(kind.value for kind in PartType)
    type_name = ask_str(f"Тип ({types}): ").lower()
    try:
        part_type = PartType(type_name)
    except ValueError as error:
        raise ValueError(f"Неизвестный тип детали: {type_name}.") from error
    return Part(
        name,
        part_type,
        ask_float("Масса одной детали (кг): "),
        Specification(name, material_type=material.material_type),
        material,
    )


def _read_customer() -> Customer:
    return Customer(
        name=ask_str("Заказчик: "),
        inn=ask_str("ИНН: "),
        address=_read_address(),
        contact_person=ask_str("Контактное лицо: "),
        phone=ask_str("Телефон: "),
    )


def _accept_order(factory: Factory) -> None:
    raw = factory.find_warehouse(RawMaterialWarehouse)
    number = ask_str("Номер заказа: ")
    batch = raw.find_batch(ask_str("Номер партии сырья: "))
    part = _read_part(batch.material)
    order = Order(
        number=number,
        customer=_read_customer(),
        part=part,
        quantity=ask_int("Количество деталей: ", 1),
        price=Money(ask_float("Цена за деталь: ")),
        deadline=date.fromisoformat(ask_str("Срок (ГГГГ-ММ-ДД): ")).isoformat(),
        created_date=date.today().isoformat(),
    )
    total = order.total_price()
    factory.accept_order(order)
    print(f"Заказ {number} принят. Сумма: {total.amount:.2f} {total.currency}.")


def _produce(factory: Factory) -> None:
    number = ask_str("Номер заказа: ")
    order = factory.find_order(number)
    batch_number = ask_str("Номер партии сырья: ")
    inspection = QualityInspection(
        order.part,
        ask_str("Контролёр ОТК: "),
        ask_int("Изготовлено деталей: ", 1),
        date.today().isoformat(),
    )
    inspection.record_pass(ask_int("Годных деталей: ", 0, inspection.batch_size))
    batch = factory.register_production(number, batch_number, inspection)
    print(
        f"Заказ {number}: {order.status}. "
        f"На склад принято {inspection.passed_count} шт. "
        f"Израсходовано {batch.total_material_used():g} кг сырья."
    )


def _ship(factory: Factory) -> None:
    number = ask_str("Номер заказа: ")
    factory.ship_order(number)
    print(f"Заказ {number} отгружен.")
