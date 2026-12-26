"""No place carries a piece refused for what it shows, and no furnishing list offers one."""
import json

from tools.places.draft import io


def test_no_room_or_furnishing_list_holds_a_barred_piece():
    barred = io.barred()
    assert barred
    assert not {r["instead"] for r in barred.values()} & set(barred)
    held = [io.ROOT / "tools/places/placing/words.json", io.ROOT / "newworld/sources/art/whose-rooms.json",
            *(io.ROOT / "newworld/places").glob("*/spaces/*/refs.jsonl")]
    found = [f"{p.relative_to(io.ROOT)}: {b}" for p in held for b in barred if json.dumps(b) in p.read_text()]
    assert not found, found
