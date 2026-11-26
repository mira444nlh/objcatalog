from __future__ import annotations

import json
import os
from pathlib import Path

from objcatalog.catalog import Catalog
from objcatalog.errors import (
    CatalogError,
    CorruptedFileError,
    UnsupportedFormatVersionError,
)
from objcatalog.models import Room

FORMAT_VERSION = 1


def save_catalog(catalog: Catalog, path: str | os.PathLike[str]) -> None:
    """Сохраняет каталог. Запись через временный файл, старый файл не портится при сбое."""
    path = Path(path)
    document = {
        "format_version": FORMAT_VERSION,
        "items": [item.to_dict() for item in catalog],
    }
    tmp = path.with_name(path.name + ".tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(document, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def load_catalog(path: str | os.PathLike[str], catalog: Catalog | None = None) -> Catalog:
    """Загружает каталог из JSON, атомарно обновляя переданный экземпляр или создавая новый."""
    try:
        with open(path, encoding="utf-8") as f:
            document = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise CorruptedFileError(f"Файл не является корректным JSON: {exc}") from exc

    if not isinstance(document, dict):
        raise CorruptedFileError("Корень документа должен быть объектом")
    if "format_version" not in document:
        raise CorruptedFileError("Отсутствует поле format_version")
    version = document["format_version"]
    if isinstance(version, bool) or not isinstance(version, int):
        raise CorruptedFileError(f"format_version должен быть целым числом: {version!r}")
    if version != FORMAT_VERSION:
        raise UnsupportedFormatVersionError(version)
    raw_items = document.get("items")
    if not isinstance(raw_items, list):
        raise CorruptedFileError("Поле items должно быть списком")

    try:
        fresh = Catalog(Room.from_dict(raw) for raw in raw_items)
    except CatalogError as exc:
        raise CorruptedFileError(f"Некорректное содержимое файла: {exc}") from exc

    if catalog is None:
        return fresh
    catalog.replace_all(list(fresh))
    return catalog
