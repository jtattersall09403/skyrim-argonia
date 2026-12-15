"""Precision picks a creature's melee collisions by its race's body part data record (Precision_base.toml lines 38-39);
a copy the world file makes of a record it covers must be named in our own toml, or the creature loses them (owner,
#128 item 16: the giant snake's copy of Dragonborn's dragon body part data)."""
import json
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COVERED = {"013492:Skyrim.esm", "01BC4A:Dragonborn.esm", "0CDD85:Skyrim.esm", "00001D:Skyrim.esm"}


def test_every_copy_of_a_covered_body_part_data_is_named_in_our_precision_toml():
    ids = json.loads((REPO / "newworld/sources/world_formids.json").read_text())
    flat = {}
    def walk(o):
        for k, v in (o.items() if isinstance(o, dict) else []):
            if isinstance(v, str) and k.startswith("copy:"):
                flat[k[5:]] = int(v, 16)
            else:
                walk(v)
    walk(ids)
    row = next(m for m in json.loads((REPO / "mods/dependencies.json").read_text())["mods"] if m["id"] == "precision")
    named = set()
    for f in row.get("files", []):
        for d in tomllib.loads(f["text"]).get("AttackDefinitions", []):
            named |= {(b["FormID"], b["Plugin"]) for b in d["BodyPartDataFormIDs"]}
    assert COVERED & set(flat), "no copy found: the form id table changed shape"
    for src in COVERED & set(flat):
        assert (flat[src], "ArgoniaNewWorld.esm") in named, f"our copy of {src} ({flat[src]:06X}) has no Precision row"
