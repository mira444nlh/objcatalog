# objcatalog

Каталог учебных аудиторий на Python: предметная модель, поиск, хранение в JSON.

## Структура

```
objcatalog/
├── src/objcatalog/
│   ├── __init__.py      # публичный интерфейс пакета
│   ├── errors.py        # иерархия исключений
│   ├── models.py        # сущность Room и проверка инвариантов
│   ├── catalog.py       # класс Catalog
│   └── storage.py       # сохранение и загрузка JSON
└── tests/
```

## Запуск тестов

```
pip install pytest
python -m pytest -v
```

Команды выполняются из корня проекта (папка, где лежат `objcatalog/` и `tests/`).

## Быстрый пример

```python
from objcatalog import Catalog, Room, save_catalog, load_catalog

catalog = Catalog()
catalog.add(Room(
    id="item-1", name="Аудитория 301", category="лекционная",
    year=2005, building="Главный корпус", capacity=120, floor=3,
))

catalog.get("item-1")            # получить по ID
catalog.find_by_category("лекционная")
catalog.find_by_name("аудитория")   # без учёта регистра, по подстроке
"item-1" in catalog              # True
len(catalog)                        # 1

save_catalog(catalog, "rooms.json")
loaded = load_catalog("rooms.json")             # новый каталог
load_catalog("rooms.json", catalog)             # или заменить содержимое существующего
```

## Сущность Room

| Поле | Тип | Правило |
|---|---|---|
| `id` | str | непустая строка, уникальна в каталоге |
| `name` | str | непустая строка |
| `category` | str | непустая строка |
| `year` | int | год ввода в эксплуатацию, от 1900 до текущего |
| `building` | str | непустая строка |
| `capacity` | int | вместимость, больше 0 |
| `floor` | int | этаж, от -2 до 100 |

Класс неизменяемый (`frozen`), инварианты проверяются при создании.
Некорректный объект вызывает `InvalidItemError` и не может попасть в каталог.

## Каталог

- Объекты хранятся в словаре по ID, поиск по ID не требует перебора.
- **Порядок итерации и результатов поиска:** порядок добавления.
  После загрузки из JSON это порядок объектов в файле.
- Методы поиска возвращают новые списки, внутренние структуры наружу не отдаются.
- Дубликат ID запрещён (`DuplicateIdError`), удаление или получение
  отсутствующего ID вызывает `ItemNotFoundError`.
- Дополнительно: индекс по категории, согласованный с основным словарём.

## Формат JSON

```json
{
  "format_version": 1,
  "items": [
    {"id": "item-1", "name": "Аудитория 301", "category": "лекционная",
     "year": 2005, "building": "Главный корпус", "capacity": 120, "floor": 3}
  ]
}
```

Загрузка атомарная: файл сначала целиком проверяется и собирается во временный
каталог, и только потом подменяет содержимое существующего. Если файл повреждён,
каталог остаётся без изменений. Запись при сохранении идёт через временный файл.

## Исключения

Все наследуются от `CatalogError`.

| Исключение | Когда возникает |
|---|---|
| `InvalidItemError` | нарушены инварианты сущности |
| `DuplicateIdError` | ID уже есть в каталоге |
| `ItemNotFoundError` | ID не найден |
| `UnsupportedFormatVersionError` | `format_version` в файле не поддерживается |
| `CorruptedFileError` | файл не JSON, неверная структура, невалидные данные |

Отсутствие файла при загрузке вызывает стандартный `FileNotFoundError`.
