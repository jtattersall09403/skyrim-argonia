"""What stands in Skyrim's streets is read as a new game shows it: a thing tied to something switched off is not there."""
import struct

from tools.places.placing import markets


def sub(sig, data):
    return sig + struct.pack("<H", len(data)) + data


def rec(sig, form, body, flags=0):
    return sig + struct.pack("<IIIII", len(body), flags, form, 0, 0) + body


def group(kind, label, *inside):
    b = b"".join(inside)
    return b"GRUP" + struct.pack("<I", 24 + len(b)) + label + struct.pack("<i", kind) + bytes(8) + b


def ref(form, up=None, turned=0, flags=0):
    b = sub(b"NAME", struct.pack("<I", 0x99)) + sub(b"DATA", struct.pack("<6f", form, 0, 0, 0, 0, 0))
    return rec(b"REFR", form, b + (sub(b"XESP", struct.pack("<IB3x", up, turned)) if up else b""), flags)


def test_a_thing_tied_to_one_switched_off_is_not_counted():
    street = [ref(1), ref(2, up=9), ref(3, up=9, turned=1), ref(4, up=2), ref(5, up=1), ref(6, flags=0x800)]
    blob = rec(b"TES4", 0, b"") + group(0, b"CELL", rec(b"CELL", 50, b""), ref(9, flags=0x800)) \
        + group(0, b"WRLD", rec(b"WRLD", 60, sub(b"EDID", b"Town\0")), group(1, bytes(4), *street))
    got = markets.worlds(blob, {"Town": "town"})["town"]
    assert [int(r[1][0]) for r in got] == [1, 3, 5]
    laid = {r[5]: r[0] for r in markets.worlds(blob, {"Town": "town"}, ids=True)["town"]}
    assert laid["Skyrim.esm:000002"] is None and laid["Skyrim.esm:000003"] and laid["Skyrim.esm:000006"] is None
