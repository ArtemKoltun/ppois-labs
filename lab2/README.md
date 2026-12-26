# Лабораторная работа №2

## Тема

Крупный ООП-проект. Предметная область — **завод по изготовлению
автомобильных деталей**.

## Запуск

Для [запуска из релиза](../README.md#запуск-из-релиза) скачайте
`ppois-lab2` для Ubuntu или `ppois-lab2.exe` для Windows. Без аргументов
программа открывает меню. Ключ `--demo` запускает встроенный пример
производственного заказа.

## Установка из wheel

Нужен Python 3.12 или новее. Откройте каталог со
скачанным пакетом и выполните команды для Linux. Если окружение уже
создано, пропустите первую команду.

```bash
python3.12 -m venv ~/ppois-release/lab2
~/ppois-release/lab2/bin/python -m pip install --no-index --upgrade ./ppois_lab2-0.1.2-py3-none-any.whl
~/ppois-release/lab2/bin/ppois-lab2
```

В пакете есть пример с готовыми ответами на вопросы меню. Чтобы
выполнить приёмку сырья, заказ, выпуск и отгрузку автоматически,
запустите программу с перенаправлением ввода.

```bash
cd ~/ppois-release
./lab2/bin/ppois-lab2 < lab2/examples/production.txt
```

## Проверка исходников

Из каталога исходников `lab2` выполните следующие команды.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
mypy
ruff check .
python -m pip wheel --no-deps . -w dist
python main.py
```

## Работа с меню

1. **Принять сырьё** (пункт 4). Создать партию `S-1` с 20 кг стали. Ввести
   плотность 7800 кг/м³, цену за кг и реквизиты поставщика.
2. **Принять заказ** (пункт 5). Создать заказ `Z-1` из партии `S-1` на
   четыре вала (`shaft`) массой по 1,5 кг. Указать заказчика, цену и срок.
3. **Зарегистрировать выпуск и результат ОТК** (пункт 6). Указать заказ
   `Z-1`, партию `S-1` и четыре изготовленных и годных вала. На складе
   останется 14 кг сырья и появятся четыре готовые детали.
   Выпуск регистрируется до указанного срока включительно.
4. **Отгрузить заказ** (пункт 7). После отгрузки детали уйдут со склада.
   Остатки и число заказов видны в пункте 1.

Адрес вводится одной строкой, например `Беларусь, Минск, Заводская, 1, 220000`.

## Архитектура

- `src/factory/domain/` — модель завода, производство, склад и заказы.
- `src/factory/ui/` — консольное меню.
- `src/common/` — общие типы данных, исключения и функции ввода.

## Классы

В таблицах указаны объявленные в каждом классе поля, публичные методы и
свойства. Ассоциации посчитаны по уникальным направленным парам классов,
которые встречаются в полях и параметрах методов.

Всего **52 доменных класса**, **203 поля**, **78 ассоциаций** и
**12 классов исключений**.
В колонке «Поведения» перечислены **122 операции** модели. В этот список
входят расчёты, предметные проверки и операции, меняющие состояние.
Геттеры, сеттеры, служебные методы и повторяющиеся правила исключены
из списка поведений. Например, `Order.ship` проверяет статус заказа и
переводит его в состояние «отгружен», а `FinishedGoodsWarehouse.ship`
проверяет доступность отгрузки и списывает детали со склада.

### Детали (`factory.domain.parts`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Part | 5 | 3 | 3 | Material, Specification | `is_valid` |
| Piston | 3 | 2 | 0 | Part | `is_high_compression` |
| Cylinder | 3 | 2 | 0 | Part | `internal_volume`, `is_thin_walled` |
| Shaft | 3 | 2 | 0 | Part | `aspect_ratio`, `is_flexible` |
| Gear | 3 | 2 | 0 | Part | `pitch_diameter`, `is_reduction_gear` |
| Bearing | 3 | 2 | 0 | Part | `ring_thickness`, `is_small` |
| Specification | 5 | 3 | 3 | — | `is_strict`, `is_valid` |

### Материалы (`factory.domain.materials`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Material | 4 | 2 | 4 | — | `calculate_cost` |
| Steel | 2 | 2 | 0 | Material | `is_hardened`, `is_stainless` |
| Aluminum | 2 | 2 | 0 | Material | `is_heat_treated`, `is_lightweight` |
| Plastic | 2 | 2 | 0 | Material | `is_recyclable`, `is_thermoplastic` |
| Supplier | 5 | 3 | 2 | Address | `update_rating`, `is_reliable` |
| MaterialBatch | 4 | 4 | 4 | Material, Supplier | `consume`, `add`, `is_empty`, `require_quantity` |

### Оборудование (`factory.domain.equipment`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Equipment | 5 | 7 | 3 | — | `start`, `stop`, `add_hours`, `is_available`, `begin_maintenance`, `finish_maintenance` |
| Machine | 3 | 3 | 0 | Equipment | `is_high_power`, `calculate_output`, `needs_maintenance` |
| Lathe | 2 | 2 | 0 | Machine | `can_process`, `is_large_lathe` |
| MillingMachine | 2 | 2 | 0 | Machine | `is_multiaxis`, `can_process_part` |
| CNCMachine | 3 | 3 | 0 | Machine | `can_remote_control` |
| MaintenanceRecord | 5 | 2 | 1 | Equipment | `is_expensive` |

### Цеха и производство (`factory.domain.workshops`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Workshop | 5 | 5 | 2 | — | `area_per_employee` |
| FoundryShop | 3 | 3 | 0 | Workshop | `can_melt_steel`, `produce`, `is_large` |
| MachiningShop | 2 | 3 | 0 | Workshop | `daily_capacity`, `is_round_the_clock`, `is_highly_automated` |
| AssemblyShop | 2 | 3 | 0 | Workshop | `total_lines`, `is_conveyor_type`, `can_produce_in_parallel` |
| ProductionProcess | 4 | 4 | 2 | Part, Workshop | `is_long` |
| ProductionOrder | 6 | 5 | 3 | Part, ProductionProcess | `estimated_hours` |
| QualityInspection | 5 | 4 | 4 | Part | `record_pass`, `pass_rate`, `is_successful` |

### Персонал (`factory.domain.personnel`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Employee | 7 | 5 | 4 | Department, Money, Workshop | `raise_salary`, `go_on_vacation`, `return_from_vacation`, `ensure_available` |
| Engineer | 3 | 3 | 0 | Employee | `is_overloaded`, `is_senior` |
| Technologist | 2 | 3 | 0 | Employee, ProductionProcess | `is_highly_certified` |
| Turner | 2 | 3 | 0 | Employee, Lathe | `is_high_grade` |
| Foreman | 3 | 4 | 0 | Employee, Workshop | `is_full_team` |
| WorkShift | 4 | 5 | 3 | Employee | `add_employee`, `duration`, `is_night_shift` |

### Заказы и клиенты (`factory.domain.orders`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Customer | 5 | 2 | 2 | Address | `is_company` |
| Order | 9 | 8 | 5 | Customer, Money, Part | `total_price`, `start`, `complete`, `ship`, `cancel`, `is_active`, `require_production_deadline` |
| Contract | 6 | 3 | 2 | Customer, Money | `is_valid` |
| Invoice | 8 | 3 | 3 | Customer, Money, Order | `mark_paid`, `cancel`, `is_overdue` |
| Payment | 4 | 3 | 2 | Invoice, Money | `covers_invoice`, `apply` |
| ProductionPlan | 4 | 5 | 2 | Order, Workshop | `planned_quantity`, `is_overloaded` |

### Склад (`factory.domain.warehouse`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Warehouse | 6 | 6 | 3 | Address, Employee | `add_load`, `remove_load`, `fill_ratio`, `is_full` |
| RawMaterialWarehouse | 2 | 7 | 1 | Material, MaterialBatch, Warehouse | `accept_material`, `find_batch`, `consume`, `replenish`, `materials_count`, `has_material`, `needs_heating` |
| FinishedGoodsWarehouse | 2 | 4 | 0 | Material, Part, Warehouse | `accept_part`, `ship`, `parts_count` |
| StorageUnit | 4 | 4 | 2 | — | `load`, `unload`, `is_overloaded` |
| Batch | 5 | 3 | 2 | MaterialBatch, Part | `add_material_batch`, `total_material_used` |

### Документы (`factory.domain.documents`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Document | 5 | 3 | 3 | Employee | `sign` |
| Drawing | 3 | 3 | 0 | Document, Part | `is_large_format`, `is_zoomed` |
| QualityCertificate | 3 | 3 | 0 | Document, Part, QualityInspection | `sign`, `is_valid_for` |

### Управление (`factory.domain.management`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Department | 3 | 3 | 2 | Employee | `add_employee` |
| Factory | 7 | 14 | 2 | Address, Batch, Department, Order, QualityInspection, Warehouse, Workshop | `accept_order`, `find_order`, `register_production`, `find_production_batch`, `ship_order`, `active_orders_count`, `find_warehouse` |
| Statistics | 4 | 8 | 2 | Order, ProductionOrder | `record_defects`, `total_produced_quantity`, `defect_rate`, `is_high_defect_rate`, `add_production_order` |
| Report | 4 | 3 | 2 | Employee, Statistics | — |

### Общие доменные классы (`common.domain`)

| Класс | Поля | Методы | Свойства | Ассоциации (связанные классы) | Поведения |
|---|---|---|---|---|---|
| Address | 5 | 1 | 5 | — | — |
| Money | 2 | 2 | 2 | — | `add`, `multiply` |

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
