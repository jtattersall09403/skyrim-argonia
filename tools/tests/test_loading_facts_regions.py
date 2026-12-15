"""Every region id in the loading facts is a region of the new world."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_loading_fact_regions_exist():
    ids = {json.loads(l)["id"] for l in (ROOT / "newworld/story/data/db/region.jsonl").read_text().splitlines() if l.strip()}
    facts = json.loads((ROOT / "story/lore/loading-facts.json").read_text())["facts"]
    assert len(facts) == 875
    bad = [(f["id"], r) for f in facts for r in f["regions"] if r not in ids]
    assert not bad, f"fact id and unknown region: {bad[:10]}"
