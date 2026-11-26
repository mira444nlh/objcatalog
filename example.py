from objcatalog import Catalog, Room, load_catalog, save_catalog

catalog = Catalog()
catalog.add(Room(
    id="item-1", name="Аудитория 301", category="лекционная",
    year=2005, building="Главный корпус", capacity=120, floor=3,
))

catalog.get("item-1")
catalog.find_by_category("лекционная")
catalog.find_by_name("аудитория")
"item-1" in catalog
len(catalog)

save_catalog(catalog, "rooms.json")
loaded = load_catalog("rooms.json")
load_catalog("rooms.json", catalog)
