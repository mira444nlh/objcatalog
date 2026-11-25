from dataclasses import dataclass

from objcatalog.errors import InvalidItemError


@dataclass(frozen=True)
class Room:
    id: str
    name: str
    category: str
    year: int
    capacity: int
    building: str

    def __post_init__(self):
        if not self.id.strip():
            raise InvalidItemError("id не может быть пустым")
        if self.capacity <= 0:
            raise InvalidItemError("вместимость должна быть > 0")
