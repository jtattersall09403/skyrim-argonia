"""The Argonian room kit index: every piece resolves in the catalogue; every layout names a piece of the index."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "newworld/sources/rooms/argonian-kit.json"
CATALOGUE_CANDIDATES = [ROOT / "out/places/catalogue/bases.jsonl", Path.home() / "skyrim-argonia/out/places/catalogue/bases.jsonl"]


def _kit():
    return json.loads(KIT.read_text())


def _catalogue():
    for p in CATALOGUE_CANDIDATES:
        if p.exists():
            return {json.loads(l)["key"]: json.loads(l) for l in p.open()}
    pytest.skip("catalogue bases.jsonl absent")


def _pieces(kit):
    for s in kit["shells"]:
        yield s
        if s.get("exterior"):
            yield s["exterior"]
    yield from kit["partitions"]


def test_every_key_resolves_in_the_catalogue():
    kit, cat = _kit(), _catalogue()
    for p in _pieces(kit):
        assert p["key"] in cat, p
        row = cat[p["key"]]
        assert row["edid"] == p["edid"] and row["model"] == p["model"], p["key"]


def test_layouts_name_only_indexed_pieces():
    kit = _kit()
    names = {p["edid"] for p in kit["partitions"]}
    for s in kit["shells"]:
        assert s["layouts"] and s["layouts"][0]["name"] == "open", s["edid"]
        assert 1 <= len(s["layouts"]) <= 4
        for lay in s["layouts"]:
            for pc in lay["pieces"]:
                assert pc["piece"] in names, (s["edid"], lay["name"], pc)
                assert len(pc["pos"]) == 3 and pc["heading"] in (0, 90, 180, 270)


def test_wealth_is_a_known_band():
    assert {s["wealth"] for s in _kit()["shells"]} <= {"poor", "middle", "rich"}
