"""The people reading and the pointer, as the caption and the people tool put them in words."""
import json

from tools.ingame import people as people_tool
from tools.ingame.state import doing, people, reads


def test_people_in_words_and_the_pointer_in_the_caption(tmp_path):
    s = {"state": {"music": "m", "pointer": {"ref": "Hesseth's House 0A0012AB", "base": "WRDoor 000123"},
                   "people": [{"name": "Neeba", "id": "0A00AB12", "cell": "ANP_L", "pos": [1.2, 2, 3],
                               "package": "Sleep", "furniture": "BedRoll 01", "sleeping": True},
                              {"name": "Skeleton", "id": "0A00AB13", "cell": "W", "pos": [0, 0, 0],
                               "package": "", "hostile": True, "combat": True}]}}
    assert "pointer Hesseth's House 0A0012AB (WRDoor 000123)" in reads(s) and "people 2" in reads(s)
    assert people(s)[0] == "Neeba 0A00AB12 | ANP_L | 1,2,3 | asleep, at BedRoll 01, package Sleep"
    assert doing(s["state"]["people"][1]) == "hostile to the player, in combat, package none"
    assert doing({"dead": True, "hostile": True}) == "dead"
    f = tmp_path / "001-x.json"
    f.write_text(json.dumps(s))
    assert people_tool.read(tmp_path / "001-x.jpg")[1].startswith("Skeleton")
    assert "pointer none" in reads({"state": {"music": "m"}})
