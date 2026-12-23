"""Every source a drafted place still copies a room from, or is made from, stays declared."""
import json

from tools.places import build as B, variant


def test_every_source_a_drafted_place_names_is_declared():
    """2026-12-23: a clear-out of the mined sources took the rows of two Helstrom's rooms are copied from, and its
    plan failed on main: a source leaves the list only when no drafted place names it."""
    have, owed = B.sources(), []
    for pid in variant.game_places(B.PLACES):
        for f in sorted((B.PLACES / pid / "spaces").glob("*/space.json")):
            copy = json.loads(f.read_text()).get("copy_of") or ""
            src = copy.split("/", 1)[0]
            if src and not src.lower().endswith((".esm", ".esp", ".esl")) and src not in have:
                owed.append(f"{pid}/{f.parent.name}: {copy}")
        src = json.loads((B.PLACES / pid / "place.json").read_text()).get("source_id") or ""
        if src and not src.startswith("kit.") and src not in have:
            owed.append(f"{pid}: its source {src}")
    assert not owed, owed
