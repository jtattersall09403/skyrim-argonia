"""A kit's own gate with a key of the place is locked like any door (tools.places.stock.plan)."""
from tools.places.stock.plan import is_door


class Records:
    def sig(self, key):
        return {"Skyrim.esm:000001": "DOOR"}.get(key)


def test_a_kit_gate_is_a_door_by_its_row():
    assert is_door({"kind": "door", "base": "ArgoniaOwn.esp:0F60CB"}, Records())
    assert is_door({"kind": "static", "base": "Skyrim.esm:000001"}, Records())
    assert not is_door({"kind": "static", "base": "ArgoniaOwn.esp:0F60CC"}, Records())
