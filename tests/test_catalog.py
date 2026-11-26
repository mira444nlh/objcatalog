import pytest

from objcatalog.catalog import Catalog
from objcatalog.errors import DuplicateIdError, InvalidItemError, ItemNotFoundError


def test_add_get_len_contains(make_room):
    cat = Catalog()
    room = make_room(id="item-31")
    cat.add(room)
    assert cat.get("item-31") is room
    assert len(cat) == 1
    assert "item-31" in cat
    assert "nope" not in cat


def test_add_wrong_type_rejected():
    cat = Catalog()
    with pytest.raises(InvalidItemError):
        cat.add({"id": "x"})
    assert len(cat) == 0


def test_duplicate_id(make_room):
    cat = Catalog()
    cat.add(make_room(id="a"))
    with pytest.raises(DuplicateIdError):
        cat.add(make_room(id="a", name="Другая"))
    assert len(cat) == 1
    assert cat.get("a").name == "Аудитория 101"


def test_get_missing(make_room):
    with pytest.raises(ItemNotFoundError):
        Catalog().get("missing")


def test_remove(make_room):
    cat = Catalog([make_room(id="a"), make_room(id="b")])
    removed = cat.remove("a")
    assert removed.id == "a"
    assert "a" not in cat and len(cat) == 1
    assert cat.find_by_category("лекционная") == [cat.get("b")]


def test_remove_missing():
    with pytest.raises(ItemNotFoundError):
        Catalog().remove("missing")


def test_find_by_category(make_room):
    cat = Catalog([
        make_room(id="a", category="лекционная"),
        make_room(id="b", category="лаборатория"),
        make_room(id="c", category="лекционная"),
    ])
    assert [r.id for r in cat.find_by_category("лекционная")] == ["a", "c"]
    assert cat.find_by_category("нет такой") == []


def test_find_by_name_case_insensitive(make_room):
    cat = Catalog([
        make_room(id="a", name="Компьютерный класс A"),
        make_room(id="b", name="Аудитория 301"),
    ])
    assert [r.id for r in cat.find_by_name("КОМПЬЮТЕРНЫЙ")] == ["a"]
    assert [r.id for r in cat.find_by_name("аудитория")] == ["b"]
    assert cat.find_by_name("xyz") == []


def test_iteration_order_is_insertion_order(make_room):
    cat = Catalog()
    for i in ("c", "a", "b"):
        cat.add(make_room(id=i))
    assert [r.id for r in cat] == ["c", "a", "b"]
    cat.remove("a")
    cat.add(make_room(id="a"))
    assert [r.id for r in cat] == ["c", "b", "a"]


def test_search_returns_copies(make_room):
    cat = Catalog([make_room(id="a")])
    cat.find_by_category("лекционная").clear()
    cat.find_by_name("аудитория").clear()
    assert len(cat.find_by_category("лекционная")) == 1
    assert len(cat.find_by_name("аудитория")) == 1


def test_iteration_during_modification(make_room):
    cat = Catalog([make_room(id="a"), make_room(id="b")])
    for room in cat:
        cat.remove(room.id)
    assert len(cat) == 0
