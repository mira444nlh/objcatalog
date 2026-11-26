import pytest
from objcatalog.errors import InvalidItemError

def test_valid_room_with_required_id(make_room):
    room = make_room(id="room-323")
    assert room.id == "room-323"
    assert room.year == 2025

@pytest.mark.parametrize("field,value", [
    ("id", ""), ("id", "   "), ("id", 5),
    ("name", ""), ("category", " "), ("building", ""),
    ("year", 1700), ("year", 2999), ("year", "2005"), ("year", True),
    ("capacity", 0), ("capacity", -3), ("capacity", 10.5),
    ("floor", 101), ("floor", -6), ("floor", None),
])
def test_invalid_room(make_room, field, value):
    with pytest.raises(InvalidItemError):
        make_room(**{field: value})

def test_room_is_immutable(make_room):
    room = make_room()
    with pytest.raises(Exception):
        room.capacity = 5
