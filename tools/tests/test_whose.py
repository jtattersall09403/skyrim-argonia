"""Whose room it is: every look can be furnished from held pieces, and a room shows its owner."""
from tools.places import whose

HALL = {"shows": [{"way": "hall", "faction": "The Sisei-Xul", "spaces": ["H"]}, {"way": "guards", "faction": "The Archwardens"}]}


def refs(*bases, n=whose.FURNISHED):
    return {"H": [{"base": "x:1", "layout": "run"} for _ in range(n)] + [{"base": b} for b in bases]}


def piece(owner, word):
    return next(k for t in whose.signature(owner) if word in t["what"] for k in t["pieces"].values())


def test_every_look_is_whole():
    for o in whose.owners().values():
        assert o["kind"] in ("faction", "people") and o["sources"] and len(o["signature"]) >= 2, o["id"]
        for k in ("shows", "hides", "colours", "light", "sound", "mark", "secret", "player"):
            assert o[k].strip(), (o["id"], k)
        for t in o["signature"]:
            assert t["pieces"] and t.get("side") in (None, *whose.SIDES), (o["id"], t["what"])
            assert not any("draugr" in e.lower() or "nord" in e.lower() for e in t["pieces"])


def test_the_page_is_written_from_the_looks():
    assert whose.DOC.read_text() == whose.document(whose.DOC.read_text()), "run python -m tools.places.whose --write"


def test_a_hall_says_whose_it_is():
    assert "needs \"whose\": \"sisei-xul\"" in whose.faults([{"room": "H"}], {}, HALL)[0]
    assert whose.faults([{"room": "H", "whose": "sisei-xul"}], {}, HALL) == []
    assert "no owner" in whose.faults([{"room": "H", "whose": "nobody"}], {}, {})[0]


def test_a_furnished_room_shows_its_owner():
    row = {"room": "H", "whose": "sisei-xul"}
    assert "nothing in it shows it" in whose.faults([row], refs(), {})[0]
    assert whose.faults([row], refs(n=2), {}) == []                       # not furnished yet
    assert whose.faults([{**row, "whose_owed": "urns"}], refs(), {}) == []
    urn = piece("sisei-xul", "urns")
    assert whose.faults([row], refs(urn), {}) == []
    assert "take whose_owed out" in whose.faults([{**row, "whose_owed": "urns"}], refs(urn), {})[0]


def test_a_front_never_shows_what_it_hides():
    row = {"room": "H", "whose": "house-cardruhn", "side": "front"}
    book, stake = piece("house-cardruhn", "Conjuration book"), piece("house-cardruhn", "grave-stakes")
    assert whose.faults([row], refs(book), {}) == []
    assert "shows what it hides" in whose.faults([row], refs(book, stake), {})[0]
    assert whose.faults([{**row, "side": "inner"}], refs(stake), {}) == []
