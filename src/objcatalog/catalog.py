from objcatalog.models import Room
from objcatalog.errors import DuplicateIdError, InvalidItemError, ItemNotFoundError

from collections.abc import Iterator, Iterable


class Catalog:
    def __init__(self, items: Iterable[Room] = ()) -> None:
        self._items: dict[str, Room] = {}
        for item in items:
            if not isinstance(item, Room):
                raise InvalidItemError(f"Ожидался Room, получено {type(item).__name__}")
            if item.id in self._items:
                raise DuplicateIdError(f"Объект с id {item.id} уже существует")
            self._items[item.id] = item

    def add(self, item: Room) -> None:
        if not isinstance(item, Room):
            raise InvalidItemError(f"Ожидался Room, получено {type(item).__name__}")
        if item.id in self._items:
            raise DuplicateIdError(f"Объект с id {item.id} уже существует")
        self._items[item.id] = item

    def get(self, item_id: str) -> Room:
        if not isinstance(item_id, str):
            raise InvalidItemError(f"Ожидался str, получено {type(item_id).__name__}")
        if not item_id in self._items:
            raise ItemNotFoundError(f"Объект с id {item_id} не найден")
        return self._items[item_id]

    def remove(self, item_id: str) -> Room:
        item = self.get(item_id)
        del self._items[item_id]
        return item;

    def find_by_category(self, category: str) -> list[Room]:
        return [item for item in self._items.values() if item.category == category]

    def find_by_name(self, query: str) -> list[Room]:
        query_cf = query.casefold()
        return [item for item in self._items.values() if query_cf in item.name.casefold()]

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Room]:
        return iter(tuple(self._items.values()))

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items
