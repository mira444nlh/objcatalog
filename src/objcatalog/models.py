from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from datetime import date
from typing import Any

from objcatalog.errors import InvalidItemError

MIN_YEAR = 1900
MIN_FLOOR = -2
MAX_FLOOR = 100

def _check_str(field: str, value: object) -> None:
    """Проверяет, что значение является непустой строкой."""
    if not isinstance(value, str) or not value.strip():
        raise InvalidItemError(f"Поле {field!r} должно быть непустой строкой, получено {value!r}")


def _check_int(field: str, value: object, min_value: int, max_value: int | None = None) -> None:
    """Проверяет, что значение является целым числом в заданном диапазоне."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise InvalidItemError(f"Поле {field!r} должно быть числом, получено {value!r}")
    if value < min_value or (max_value is not None and value > max_value):
        bounds = f">= {min_value}" if max_value is None else f"от {min_value} до {max_value}"
        raise InvalidItemError(f"Поле {field!r} должно быть {bounds}, получено {value}")


@dataclass(frozen=True)
class Room:
    """Учебная аудитория."""

    id: str
    name: str
    category: str
    year: int
    building: str
    capacity: int
    floor: int

    def __post_init__(self):
        _check_str("id", self.id)
        _check_str("name", self.name)
        _check_str("category", self.category)
        _check_int("year", self.year, MIN_YEAR, date.today().year)
        _check_str("building", self.building)
        _check_int("capacity", self.capacity, 1)
        _check_int("floor", self.floor, MIN_FLOOR, MAX_FLOOR)

    def to_dict(self) -> dict[str, Any]:
        """Преобразовывает аудиторию в словарь."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: object) -> Room:
        """Создаёт аудиторию из словаря; любая проблема -> InvalidItemError."""
        if not isinstance(data, dict):
            raise InvalidItemError(f"Ожидался объект (dict), получено {type(data).__name__}")
        expected = {f.name for f in fields(cls)}
        missing = expected - data.keys()
        extra = data.keys() - expected
        if missing:
            raise InvalidItemError(f"Отсутствуют поля: {sorted(missing)}")
        if extra:
            raise InvalidItemError(f"Неизвестные поля: {sorted(map(str, extra))}")
        return cls(**data)
