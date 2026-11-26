from collections.abc import Iterable, Iterator

from objcatalog.errors import DuplicateIdError, InvalidItemError, ItemNotFoundError
from objcatalog.models import Room


def _build(items: Iterable[Room]) -> tuple[dict[str, Room], dict[str, dict[str, Room]]]:
    """Строит основной словарь и индекс по категориям, ничего не меняя снаружи."""
    by_id: dict[str, Room] = {}
    by_category: dict[str, dict[str, Room]] = {}
    for item in items:
        if not isinstance(item, Room):
            raise InvalidItemError(f"Ожидался Room, получено {type(item).__name__}")
        if item.id in by_id:
            raise DuplicateIdError(item.id)
        by_id[item.id] = item
        by_category.setdefault(item.category, {})[item.id] = item
    return by_id, by_category


class Catalog:
    """Каталог аудиторий."""

    def __init__(self, items: Iterable[Room] = ()) -> None:
        self._items, self._by_category = _build(items)

    def add(self, item: Room) -> None:
        """Добавить объект."""
        if not isinstance(item, Room):
            raise InvalidItemError(f"Ожидался Room, получено {type(item).__name__}")
        if item.id in self._items:
            raise DuplicateIdError(f"Объект с id {item.id} уже существует")
        self._items[item.id] = item
        self._by_category.setdefault(item.category, {})[item.id] = item

    def get(self, item_id: str) -> Room:
        """Получить объект по ID."""
        if not isinstance(item_id, str):
            raise InvalidItemError(f"Ожидался str, получено {type(item_id).__name__}")
        if not item_id in self._items:
            raise ItemNotFoundError(f"Объект с id {item_id} не найден")
        return self._items[item_id]

    def remove(self, item_id: str) -> Room:
        """Удаляет и возвращает объект. Нет такого ID -> ItemNotFoundError."""
        item = self.get(item_id)
        del self._items[item_id]
        categ_items = self._by_category[item.category]
        del categ_items[item_id]
        if not categ_items:
            del self._by_category[item.category]
        return item;

    def find_by_category(self, category: str) -> list[Room]:
        """Точное совпадение категории (регистр учитывается). Новый список."""
        return list(self._by_category.get(category, {}).values())

    def find_by_name(self, query: str) -> list[Room]:
        """Подстрока в названии без учёта регистра. Пустой запрос находит всё."""
        query_cf = query.casefold()
        return [item for item in self._items.values() if query_cf in item.name.casefold()]

    def replace_all(self, items: Iterable[Room]) -> None:
        """Заменяет содержимое. При ошибке каталог не меняется."""
        new_items, new_index = _build(items)
        self._items, self._by_category = new_items, new_index

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Room]:
        return iter(tuple(self._items.values()))

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items
