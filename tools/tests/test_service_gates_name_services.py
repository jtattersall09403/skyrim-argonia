"""Every row of service_gates.json points at a trade or training of its place's own table (place_give.jsonl).

A place whose table is rewritten gives its rows new numbers; the quest build stops on a gate that then points at
something else (ServiceGate.cs), so it is caught here, beside the data."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "newworld" / "story" / "data"


def test_every_gate_points_at_a_trade_or_a_training():
    gives = {(r["place_id"], r["seq"]): r["give_kind_id"] for r in
             map(json.loads, (DATA / "db" / "place_give.jsonl").read_text().splitlines())}
    gates = json.loads((DATA / "service_gates.json").read_text())["gates"]
    wrong = [(g["place"], g["seq"], gives.get((g["place"], g["seq"]))) for g in gates
             if not (gives.get((g["place"], g["seq"])) or "").startswith(("trader", "trainer"))]
    assert gates and not wrong
