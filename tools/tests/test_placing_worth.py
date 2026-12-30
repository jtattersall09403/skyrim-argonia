import struct

from tools.places.placing.worth import book, worth


def test_each_kind_is_read_where_its_fields_lie():
    sword = {"DATA": struct.pack("<IfH", 25, 9.0, 7), "DNAM": struct.pack("<B3xff", 1, 1.0, 1.0)}
    assert worth("WEAP", sword.get) == dict(value=25, weight=9.0, damage=7, anim="sword", speed=1.0, reach=1.0)
    assert worth("MISC", {"DATA": struct.pack("<If", 5, .5)}.get) == dict(value=5, weight=.5)
    assert worth("ALCH", {"DATA": struct.pack("<f", .1), "ENIT": struct.pack("<I", 2) + bytes(16)}.get)["value"] == 2
    assert worth("BOOK", {"DATA": bytes(8) + struct.pack("<If", 10, 1.0)}.get) == dict(value=10, weight=1.0)
    assert worth("AMMO", {"DATA": struct.pack("<IIfIf", 0, 0, 8.0, 1, .1)}.get)["damage"] == 8.0


def test_a_shelf_gets_books_and_no_mans_letters():
    data = struct.pack("<BBHiIf", 1, 0, 0, 16, 50, 1.0)
    assert book("De Rerum Dirennis", "Book02.nif", data, False)["teaches"] == "alchemy"
    assert book("Letter from Harkon", "Note03.nif", data, False) is None and book("De Rerum Dirennis", "Book02.nif", data, True) is None
