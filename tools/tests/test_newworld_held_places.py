"""Every built place holds its ground in newworld/sources/terrain_held.json: a place with no row had the open country's
wild creatures standing in its streets (Gideon, 2026-12-23), since the ecology reads a place's cells there."""
import json

from tools.newworld import terrain_held as th


WAITS = {"imperial-ruin-m25-m85"}     # its builder is still at work on it: its row comes with its finished ground (lead, 2026-12-23)


def test_every_built_place_holds_the_cells_it_changes():
    held = json.loads(th.HELD.read_text())["places"]
    missing = {}
    for pid in set(th.built_places()) - WAITS:
        f = th.PLACES / pid / "land.jsonl"
        own = {tuple(json.loads(ln)["cell"]) for ln in f.read_text().splitlines() if ln.strip()} if f.exists() else set()
        gone = own - {tuple(c) for c in held.get(pid, {}).get("cells", [])}
        if pid not in held or gone:
            missing[pid] = sorted(gone)[:3]
    assert not missing, f"no held row, or cells it lacks, in {th.HELD.name}: {missing}"
