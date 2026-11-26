import json

import pytest

from objcatalog.catalog import Catalog
from objcatalog.errors import CorruptedFileError, UnsupportedFormatVersionError
from objcatalog.storage import load_catalog, save_catalog


def _filled(make_room):
    return Catalog([make_room(id="keep-1"), make_room(id="keep-2", name="Лаборатория 5")])


def _snapshot(cat):
    return [r.to_dict() for r in cat]


def test_round_trip(tmp_path, make_room):
    cat = Catalog([
        make_room(id="item-31", name="Аудитория 301"),
        make_room(id="b", category="лаборатория"),
    ])
    path = tmp_path / "cat.json"
    save_catalog(cat, path)
    loaded = load_catalog(path)
    assert list(loaded) == list(cat)
    assert loaded.get("item-31").name == "Аудитория 301"


def test_file_has_format_version_and_utf8(tmp_path, make_room):
    path = tmp_path / "cat.json"
    save_catalog(Catalog([make_room()]), path)
    text = path.read_text(encoding="utf-8")
    assert json.loads(text)["format_version"] == 1
    assert "Аудитория" in text


def test_load_into_existing_replaces_content(tmp_path, make_room):
    path = tmp_path / "cat.json"
    save_catalog(Catalog([make_room(id="new")]), path)
    target = _filled(make_room)
    result = load_catalog(path, target)
    assert result is target
    assert [r.id for r in target] == ["new"]
    assert target.find_by_category("лекционная")[0].id == "new"


def _write(tmp_path, content):
    path = tmp_path / "bad.json"
    path.write_text(content, encoding="utf-8")
    return path


def test_corrupted_json(tmp_path, make_room):
    target = _filled(make_room)
    before = _snapshot(target)
    with pytest.raises(CorruptedFileError):
        load_catalog(_write(tmp_path, "{ not json"), target)
    assert _snapshot(target) == before


def test_unknown_version(tmp_path, make_room):
    target = _filled(make_room)
    before = _snapshot(target)
    path = _write(tmp_path, json.dumps({"format_version": 99, "items": []}))
    with pytest.raises(UnsupportedFormatVersionError):
        load_catalog(path, target)
    assert _snapshot(target) == before


@pytest.mark.parametrize("doc", [
    [],
    {"items": []},
    {"format_version": "1", "items": []},
    {"format_version": 1},
    {"format_version": 1, "items": {}},
])
def test_bad_structure(tmp_path, make_room, doc):
    target = _filled(make_room)
    before = _snapshot(target)
    with pytest.raises(CorruptedFileError):
        load_catalog(_write(tmp_path, json.dumps(doc)), target)
    assert _snapshot(target) == before


def test_no_partial_change_on_invalid_item_in_middle(tmp_path, make_room):
    good = make_room(id="n1").to_dict()
    bad = {**make_room(id="n2").to_dict(), "capacity": -1}
    good2 = make_room(id="n3").to_dict()
    path = _write(tmp_path, json.dumps(
        {"format_version": 1, "items": [good, bad, good2]}))
    target = _filled(make_room)
    before = _snapshot(target)
    with pytest.raises(CorruptedFileError):
        load_catalog(path, target)
    assert _snapshot(target) == before
    assert "n1" not in target
    assert len(target.find_by_category("лекционная")) == 2


def test_no_partial_change_on_duplicate_ids_in_file(tmp_path, make_room):
    item = make_room(id="dup").to_dict()
    path = _write(tmp_path, json.dumps({"format_version": 1, "items": [item, item]}))
    target = _filled(make_room)
    before = _snapshot(target)
    with pytest.raises(CorruptedFileError):
        load_catalog(path, target)
    assert _snapshot(target) == before
