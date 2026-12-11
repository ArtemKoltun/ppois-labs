# Лабораторная работа №2

## Тема

Крупный ООП-проект. Предметная область — **завод по изготовлению
автомобильных деталей**.

## Запуск

Нужен Python 3.12 или новее. Из каталога `lab2`:

```bash
python -m pip install -e ".[dev]"
ppois-lab2
python -m pytest
```

Команда `python main.py` также запускает меню из исходного каталога.

## Работа с меню

1. **Принять сырьё** (пункт 4). Создать партию `S-1` с 20 кг стали. Ввести
   плотность 7800 кг/м³, цену за кг и реквизиты поставщика.
2. **Принять заказ** (пункт 5). Создать заказ `Z-1` из партии `S-1` на
   четыре вала (`shaft`) массой по 1,5 кг. Указать заказчика, цену и срок.
3. **Зарегистрировать выпуск и результат ОТК** (пункт 6). Указать заказ
   `Z-1`, партию `S-1` и четыре изготовленных и годных вала. На складе
   останется 14 кг сырья и появятся четыре готовые детали.
4. **Отгрузить заказ** (пункт 7). После отгрузки детали уйдут со склада.
   Остатки и число заказов видны в пункте 1.

Адрес вводится одной строкой, например `Беларусь, Минск, Заводская, 1, 220000`.

## Архитектура

- `src/factory/domain/` — модель завода, производство, склад и заказы.
- `src/factory/ui/` — консольное меню.
- `src/common/` — общие типы данных, исключения и функции ввода.

## Классы

В таблицах указаны объявленные в каждом классе поля, публичные методы и
свойства. Ассоциации определяются по полям и параметрам методов.

### Детали (`factory.domain.parts`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Part | 5 | 3 | 3 | Material, Specification |
| Piston | 3 | 2 | 0 | Part |
| Cylinder | 3 | 2 | 0 | Part |
| Shaft | 3 | 2 | 0 | Part |
| Gear | 3 | 2 | 0 | Part |
| Bearing | 3 | 2 | 0 | Part |
| Specification | 5 | 3 | 3 | — |

### Материалы (`factory.domain.materials`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Material | 4 | 2 | 4 | — |
| Steel | 2 | 2 | 0 | Material |
| Aluminum | 2 | 2 | 0 | Material |
| Plastic | 2 | 2 | 0 | Material |
| Supplier | 5 | 3 | 2 | Address |
| MaterialBatch | 4 | 4 | 4 | Material, Supplier |

### Оборудование (`factory.domain.equipment`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Equipment | 5 | 5 | 3 | — |
| Machine | 3 | 3 | 0 | Equipment |
| Lathe | 2 | 2 | 0 | Machine |
| MillingMachine | 2 | 2 | 0 | Machine |
| CNCMachine | 3 | 3 | 0 | Machine |
| MaintenanceRecord | 5 | 2 | 1 | Equipment |

### Цеха и производство (`factory.domain.workshops`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Workshop | 5 | 5 | 2 | — |
| FoundryShop | 3 | 3 | 0 | Workshop |
| MachiningShop | 2 | 3 | 0 | Workshop |
| AssemblyShop | 2 | 3 | 0 | Workshop |
| ProductionProcess | 4 | 4 | 2 | Part, Workshop |
| ProductionOrder | 6 | 5 | 3 | Part, ProductionProcess |
| QualityInspection | 5 | 4 | 3 | Part |

### Персонал (`factory.domain.personnel`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Employee | 7 | 5 | 4 | Department, Money, Workshop |
| Engineer | 3 | 3 | 0 | Employee |
| Technologist | 2 | 3 | 0 | Employee, ProductionProcess |
| Turner | 2 | 3 | 0 | Employee, Lathe |
| Foreman | 3 | 4 | 0 | Employee, Workshop |
| WorkShift | 4 | 5 | 3 | Employee |

### Заказы и клиенты (`factory.domain.orders`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Customer | 5 | 2 | 2 | Address |
| Order | 9 | 7 | 5 | Customer, Money, Part |
| Contract | 6 | 3 | 2 | Customer, Money |
| Invoice | 6 | 3 | 3 | Customer, Money, Order |
| Payment | 4 | 2 | 2 | Invoice, Money |
| ProductionPlan | 4 | 5 | 2 | Order, Workshop |

### Склад (`factory.domain.warehouse`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Warehouse | 6 | 6 | 3 | Address, Employee |
| RawMaterialWarehouse | 2 | 6 | 0 | Material, MaterialBatch, Warehouse |
| FinishedGoodsWarehouse | 2 | 4 | 0 | Material, Part, Warehouse |
| StorageUnit | 4 | 4 | 2 | — |
| Batch | 5 | 3 | 2 | MaterialBatch, Part |

### Документы (`factory.domain.documents`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Document | 4 | 2 | 3 | Employee |
| Drawing | 3 | 3 | 0 | Document, Part |
| QualityCertificate | 3 | 2 | 0 | Document, Part, QualityInspection |

### Управление (`factory.domain.management`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Department | 3 | 3 | 2 | Employee |
| Factory | 6 | 13 | 2 | Address, Department, Order, QualityInspection, Warehouse, Workshop |
| Statistics | 4 | 8 | 2 | Order, ProductionOrder |
| Report | 4 | 3 | 2 | Employee, Statistics |

### Общие доменные классы (`common.domain`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) |
|---|---|---|---|---|
| Address | 5 | 1 | 5 | — |
| Money | 2 | 2 | 2 | — |

### Перечисления (`common.enums`)

| Перечисление | Значения | Используется в |
|---|---|---|
| OrderStatus | NEW, IN_PROGRESS, COMPLETED, SHIPPED, CANCELLED | Order, ProductionOrder |
| PartType | PISTON, CYLINDER, SHAFT, GEAR, BEARING | Part |
| MaterialType | STEEL, ALUMINUM, PLASTIC, COPPER | Material |
| EquipmentStatus | WORKING, IDLE, BROKEN, MAINTENANCE | Equipment |

## Исключения

Пакет `common/exceptions/` содержит `FactoryError` и его подклассы.

| Класс | Описание |
|---|---|
| FactoryError | Базовое исключение всех модулей проекта |
| InvalidPartError | Некорректные данные детали |
| InvalidSpecificationError | Некорректная спецификация детали |
| QualityControlFailedError | Деталь не прошла контроль качества |
| InvalidMaterialError | Некорректные данные материала |
| InsufficientMaterialError | Недостаточно материала на складе |
| EquipmentBrokenError | Оборудование сломано |
| EquipmentNotAvailableError | Оборудование занято или недоступно |
| OrderNotFoundError | Заказ не найден |
| InvalidOrderError | Некорректные данные заказа |
| ProductionDeadlineMissedError | Срок производства заказа пропущен |
| EmployeeNotAvailableError | Сотрудник недоступен (отпуск, больничный) |
