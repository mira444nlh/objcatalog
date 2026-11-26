import pytest

from objcatalog.models import Room


@pytest.fixture
def make_room():
    def factory(
        id: str = "room-1",
        name: str = "Аудитория 101",
        category: str = "лекционная",
        year: int = 2025,
        building: str = "Главный Корпус",
        capacity: int = 120,
        floor: int = 1,
    ):
        return Room(
            id=id,
            name=name,
            category=category,
            year=year,
            building=building,
            capacity=capacity,
            floor=floor,
        )
    return factory
