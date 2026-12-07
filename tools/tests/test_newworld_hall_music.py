"""Hall music (docs/design/music.md "Hall music"): Skyrim's measured relationship is whole, a hall piece names a made
town piece and is built louder by the relationship's gap, and the fit judges a take against its town's target."""
import json
from pathlib import Path

from tools.newworld.music import hall
from tools.places import room_music

REPO = Path(__file__).resolve().parents[2]
PIECES = json.loads((REPO / "newworld/sources/music/pieces.json").read_text())["pieces"]
REL = json.loads(hall.relation_file("hall").read_text())


def test_the_relationship_is_whole():
    for kind, k in hall.KINDS.items():
        rel = json.loads(hall.relation_file(kind).read_text())
        assert set(rel["ratio"]) == set(k["ratio"]) and rel["room"] and rel["town"] and rel["kind"] == kind
        assert rel["rules"] == {"bass": k["bass"], "mode": k["mode"]}
    assert REL["modes"] == ["minor"] and 0 < REL["bass_share"][0] <= REL["bass_share"][1] < 1


def test_room_pieces_name_their_town_piece_and_level():
    ids = {p["id"]: p for p in PIECES}
    for kind in hall.KINDS:
        rel = json.loads(hall.relation_file(kind).read_text())
        rooms = [p for p in PIECES if p["role"] == f"{kind} music"]
        assert rooms, kind
        for p in rooms:
            town = ids[p["town_piece"]]
            assert town.get("place", town["region"]) in (p["place"], p["region"]) and not town.get("pending"), p["id"]
            assert abs(p["target_lufs"] - (town.get("target_lufs", -21.7) + rel["lufs_gap"])) <= 0.1, p["id"]
            # the owner, 2026-12-07: no high floaty reed flute in a new piece
            assert "flute" not in p["axes"].lower().replace("no high flute", "").replace("no flute of any kind", ""), p["id"]


def test_a_band_in_a_room_is_produced_close():
    from tools.newworld import fal_pending
    style = json.loads((REPO / "newworld/sources/music/pieces.json").read_text())
    for p in PIECES:
        if p["role"] == "tavern music":
            s = fal_pending.style(style, p)
            assert "close and dry" in s and "canopy at night" not in s and s.startswith(style["style"][:40]), p["id"]
    assert "never a high, floaty flute" in style["style"]


def _row(**k):
    base = {"seconds": 180, "lra_lu": 8, "centroid_hz": 400, "onsets_per_s": 2, "percussive": 0.1, "high_share": 0.2,
            "bass_share": 0.3, "mode": "major"}
    return {**base, **k}


def test_fit_passes_a_take_on_target_and_fails_one_off_it():
    town = _row()
    tg = hall.target(town, REL)
    on = _row(**{k: tg[k] for k in hall.RATIO}, bass_share=0.7, mode="minor")
    assert hall.fit(on, town, 0.3, REL)["fails"] == []
    off = hall.fit(_row(mode="minor", bass_share=0.7), town, 0.3, REL)
    assert "centroid_hz" in off["fails"] and off["score"] > 0
    assert "tonal_distance" in hall.fit(on, town, 0.05, REL)["fails"]


def test_made_reads_the_pieces():
    for kind in room_music.KIND_IDS:
        assert room_music.made(kind) == {p["place"] for p in PIECES if p["role"] == f"{kind} music" and not p.get("pending")}
