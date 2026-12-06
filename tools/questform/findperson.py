"""A named person as a topic of the place's people (blocks.md, "Ask for a person"; owner-bar: "most people in that
place have that person's name as one of their general topics").

    python3 -m tools.questform.findperson plan <record> <stage> <person ref>     who answers, and who does not know
    python3 -m tools.questform.findperson add <record> <stage> <person ref> [--also STAGE ...]   write the rows

While a stage sends the player to a named person at a place, most of the place's talkers hold a topic named for the
person: each tells, in their own words, what they would know of the person and the way to them inside the place
(the building and the quarter or landmark it stands by, from the place's design); a few, where it fits who they are,
say they do not know. The rows are the form's own vocabulary, as the ask-around block's: each teller a ref of the
record placed on the drafted place's person, one topic id `topic.<code>-find-<person>` with the person's name as its
prompt, `stages` the stages it is open at, and `tells: {person, place, within, knows}`.

Who: the place's people with lines (the people source), never the quest's cast or the person sought; SHARE of them,
the place's travel operators, innkeepers, merchants and guards first (who meets strangers), then residents in the
people source's order; of those, about one in FEW does not know (residents only, never a guard, an innkeeper or the
person's own household). A place of three or fewer: all of them.
"""
from __future__ import annotations

import argparse
import math
import re
import sys

import yaml

from tools.questform import askaround as A
from tools.questform import directions as D

SHARE = 0.6        # "most people in that place": three in five of the place's talkers
FEW = 6            # about one in six of those does not know
FIRST = ("boatman", "innkeeper", "root-tender", "carter", "merchant", "trader", "guard", "apothecary", "smith",
         "spell-trader", "trainer")


def target(q: dict, ref: str) -> dict:
    p = next((p for p in q.get("placements") or [] if p["ref"] == ref), None)
    if not p:
        raise SystemExit(f"findperson: {ref} is not placed by {q['id']}")
    a = p.get("anchor") or {}
    place = a.get("place") or (p.get("formKey") or "").split(":")[0]
    room = a.get("room") or ""
    name = p.get("name") or next((c.get("name") for c in q.get("cast") or [] if c["id"] == ref), ref)
    return {"ref": ref, "name": name, "place": place, "room": room}


def plan(q: dict, ref: str) -> dict:
    t = target(q, ref)
    cast_ids = {c["id"] for c in q.get("cast") or []}
    placed = {(p.get("formKey") or "").rsplit(":", 1)[-1] for p in q.get("placements") or [] if p["ref"] in cast_ids
              and not str(p["ref"]).startswith(f"npc.{q['code'].lower()}.find-")}
    ppl = [p for p in A.people(t["place"]) if not p.get("cast") and p["id"] not in placed and p["name"] != t["name"]]
    ppl.sort(key=lambda p: (0 if p.get("role") in FIRST else 1))
    n = len(ppl) if len(ppl) <= 3 else math.ceil(SHARE * len(ppl))
    got, k = [], 0
    for p in ppl[:n]:
        knows = True
        if p.get("role") == "resident":
            k += 1
            knows = k % FEW != 0
        got.append({"person": p["id"], "name": p["name"], "role": p.get("role"), "trade": p.get("trade"),
                    "household": (p.get("household") or {}).get("id"), "knows": knows,
                    "race": (p.get("race") or "").replace("Race", ""), "sex": p.get("sex")})
    return {"target": t, "of": len(ppl), "tellers": got}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def block(q: dict, stages: list[int], ref: str) -> dict:
    """The record rows: touches, cast, placements and topics."""
    p = plan(q, ref)
    t, code = p["target"], q["code"].lower()
    topic = f"topic.{code}-find-{slug(t['name'])}"
    rows = {"touches": [], "cast": [], "placements": [], "topics": []}
    for g in p["tellers"]:
        r = f"npc.{code}.find-{slug(g['name'])}"
        rows["touches"].append({"id": r, "access": "read"})
        rows["cast"].append({"id": r, "persona": {"status": f"existing in the {D.name(t['place'])} draft "
                                                            f"(newworld/sources/people/{t['place']}.json)",
                                                  "race": g["race"], "sex": g["sex"],
                                                  "role": f"{g['trade'] or g['role']} of {D.name(t['place'])}"},
                             "name": g["name"]})
        rows["placements"].append({"ref": r, "kind": "person", "formKey": f"{t['place']}:actor:{g['person']}",
                                   "enabled": True, "name": g["name"]})
        say = ("what they would know of " + t["name"] + " and the way to " + (t["room"] or "them") + " from where "
               "they stand, by the place's streets and landmarks") if g["knows"] else (
            "that they do not know " + t["name"] + ", in a way that fits who they are, and who might")
        rows["topics"].append({"id": topic, "label": t["name"], "person": r, "stages": stages, "essential": False,
                               "intent": f"{g['name']}, {g['trade'] or g['role']} of {D.name(t['place'])}, asked about "
                                         f"{t['name']} while the player is sent to them. Tells, in their own words: "
                                         f"{say}. Ask for a person (blocks.md): nothing of the quest. Checks: "
                                         f"nothing. Does: nothing.",
                               "tells": {"person": ref, "place": t["place"], "within": t["room"],
                                         "knows": g["knows"]}, "new": True})
    return rows


def insert(text: str, key: str, items: list[dict]) -> str:
    """Append items to a top-level list of a record view, keeping the rest of the text as it is."""
    if not items:
        return text
    class NoAlias(yaml.SafeDumper):
        def ignore_aliases(self, data):
            return True
    dump = yaml.dump(items, Dumper=NoAlias, sort_keys=False, allow_unicode=True, width=120)
    lines = text.split("\n")
    i = next(n for n, ln in enumerate(lines) if ln == f"{key}:")
    j = next((n for n in range(i + 1, len(lines)) if lines[n] and not lines[n].startswith((" ", "-"))), len(lines))
    while j > i + 1 and not lines[j - 1].strip():
        j -= 1
    return "\n".join(lines[:j] + dump.rstrip("\n").split("\n") + lines[j:])


def faults(q: dict) -> list[str]:
    """Each find topic's building exists in its place's design, and most of the place's talkers answer it."""
    out, by = [], {}
    for tp in q.get("topics") or []:
        tl = tp.get("tells") or {}
        if "person" not in tl:
            continue
        by.setdefault((tl["person"], tl["place"]), []).append(tl)
        room = tl.get("within") or ""
        if room:
            dfile = D.PLACES / tl["place"] / "design.md"
            words = [w for w in re.findall(r"[\w'-]+", room) if len(w) > 3 and w.lower() not in ("room", "house")]
            text = dfile.read_text(encoding="utf-8") if dfile.exists() else ""
            if words and not any(w.lower() in text.lower() for w in words):
                out.append(f"{tp['id']} ({tp['person']}): '{room}' is not a building of {tl['place']}'s design")
    for (ref, place), tl in by.items():
        p = plan(q, ref)
        knowing = sum(1 for x in tl if x.get("knows"))
        if p["of"] > 3 and knowing * 2 <= p["of"]:
            out.append(f"{ref} at {place}: {knowing} of {p['of']} talkers tell the way; most should")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["plan", "add"])
    ap.add_argument("record")
    ap.add_argument("stage", type=int)
    ap.add_argument("ref")
    ap.add_argument("--also", type=int, nargs="*", default=[])
    a = ap.parse_args(argv)
    text = open(a.record, encoding="utf-8").read()
    q = yaml.safe_load(text)
    if a.cmd == "plan":
        p = plan(q, a.ref)
        print(f"{p['target']['name']} at {p['target']['place']} ({p['target']['room']}): "
              f"{len(p['tellers'])} of {p['of']} talkers")
        for g in p["tellers"]:
            print(f"  {g['name']:24} {g['role']:12} {g['trade'] or '':30} {'knows' if g['knows'] else 'does not know'}")
        return 0
    rows = block(q, [a.stage, *a.also], a.ref)
    have = {(t["id"], t["person"]) for t in q.get("topics") or []}
    rows["topics"] = [t for t in rows["topics"] if (t["id"], t["person"]) not in have]
    known = {c["id"] for c in q.get("cast") or []}
    for k in ("touches", "cast", "placements"):
        rows[k] = [r for r in rows[k] if (r.get("id") or r.get("ref")) not in known]
    for k in ("touches", "cast", "placements", "topics"):
        text = insert(text, k, rows[k])
    open(a.record, "w", encoding="utf-8").write(text)
    print(f"findperson: {len(rows['topics'])} topic rows added to {a.record}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
