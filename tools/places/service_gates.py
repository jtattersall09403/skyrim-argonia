"""A service opened by a quest number (newworld/story/data/service_gates.json): which people's trade or training a
quest opens. The places build keeps such a person out of our barter / trainer faction (people.py), so none of ServiceTalk's
lines passes for them; the quest seed (tools/ArgoniaPlugin/ServiceGate.cs) adds the one line that does, conditioned on
the quest number. One row per give of a place record, by place and seq."""
import json
from pathlib import Path

GATES = Path(__file__).resolve().parents[2] / "newworld" / "story" / "data" / "service_gates.json"


def rows(path: Path = GATES) -> list[dict]:
    return json.loads(path.read_text())["gates"] if path.exists() else []


def opened_by(place: str, seq, path: Path = GATES) -> str | None:
    """The quest number that opens the give at this seq of the place, or None."""
    return next((g["number"] for g in rows(path) if g["place"] == place and g["seq"] == seq), None)


def person_edids(path: Path = GATES) -> set[str]:
    """The built editor ids (ANP_<place>_<person>) of every person with a gated service."""
    return {"ANP_%s_%s" % (g["place"], "".join(c if c.isalnum() else "_" for c in g["person"].split(".")[-1])) for g in rows(path)}
