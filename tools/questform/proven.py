"""The proven set: the block shapes an owner's walk of the proving ground has proved in the engine, and the check
that a quest is built only from them.

A shape is proved by a station's PASS in a walk log (`ArgoniaProof-<station>-<utc>.log`, written by ArgoniaRecorder
on a new game and synced with the saves). Each proven shape keeps the hash of what it is built from: the generic
builder (`tools/ArgoniaPlugin/QuestForm.cs`) and the generic scripts its engine shape runs. A change to any of them
changes the hash, and the shape drops out of the set by itself: its station must be walked again.

    python3 -m tools.questform proven <form.json|dir> ...    a quest's shapes against the set
    python3 -m tools.questform proven [--records MN01 ...]   each main-quest record's shapes and joints, proven or not,
                                                             with the station to walk (all records when none named)
    python3 -m tools.questform proven --record <walk.log> ... record each passed station's shapes as proven
    python3 -m tools.questform proven --hand <station> <evidence>   record a station the walker passed by hand, the
                                                             evidence (film, stills, console reads) kept with it
    python3 -m tools.questform proven --strict               turn the rule on

The check reports while the set is in report mode (`"strict": false`) and refuses once it is strict. Recording a
station never turns it on: the set is walked in parts, and a strict set with only some stations walked would refuse
every quest built from a shape still waiting for its walk. `--strict` turns it on once the stations of the built
quests are all proven.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROVEN = REPO / "tools/questform/provingground/proven.json"
BUILDER = "tools/ArgoniaPlugin/QuestForm.cs"
SCRIPTS = {   # the generic scripts each family of shapes runs in the engine (blocks.md "Engine shape")
    "trigger.line": ["papyrus/ARG_LineEffects.psc", "papyrus/ARG_Effects.psc"],
    "trigger.take": ["papyrus/ARG_AliasEffects.psc", "papyrus/ARG_QuestStages.psc"],
    "trigger.use": ["papyrus/ARG_AliasEffects.psc", "papyrus/ARG_QuestStages.psc"],
    "trigger.open": ["papyrus/ARG_AliasEffects.psc", "papyrus/ARG_QuestStages.psc"],
    "trigger.death": ["papyrus/ARG_AliasEffects.psc", "papyrus/ARG_QuestStages.psc"],
    "trigger.quest_stage": ["papyrus/ARG_QuestStages.psc"],
    "start": ["papyrus/ARG_QuestStages.psc"],
    "result": ["papyrus/ARG_Effects.psc", "papyrus/ARG_QuestStages.psc"],
    "gate": [],
    "objective": ["papyrus/ARG_QuestStages.psc"],
    "ending": ["papyrus/ARG_QuestStages.psc"],
    "must_live": ["papyrus/ARG_AliasEffects.psc", "papyrus/ARG_QuestStages.psc"],
}
CREATURE_WORDS = ("crab", "crocodile", "snake", "viper", "slaughterfish", "wisp", "spider", "drake", "wolf", "bear",
                  "skeever", "dreugh", "netch", "kagouti", "guar", "wamasu", "creature", "beast")
REF_OPS = {"switch_on", "switch_off", "lock_door", "unlock_door", "give_ownership", "mark_on_map", "change_regard",
           "kill"}
GATE = {"stage_is": "gate.stage", "stage_at_least": "gate.stage", "stage_done": "gate.stage",
        "number_compare": "gate.number", "in_faction": "gate.rank", "rank_at_least": "gate.rank",
        "item_count_at_least": "gate.item", "gold_at_least": "gate.gold", "skill_at_least": "gate.skill",
        "alive": "gate.alive", "dead": "gate.dead", "regard_at_least": "gate.regard", "race_is": "gate.race",
        "sex_is": "gate.sex", "speaker_is": None, "spoken_before": "gate.spoken", "not_spoken_before": "gate.spoken"}


def family(shape: str) -> str:
    head = shape.split(":")[0]
    for f in sorted(SCRIPTS, key=len, reverse=True):
        if head == f or head.startswith(f + ".") or head.startswith(f):
            return f
    return head.split(".")[0]


def shape_hash(shape: str, repo: Path = REPO) -> str:
    """The hash of what the shape is built from: the builder and its family's generic scripts."""
    h = hashlib.sha256()
    for p in [BUILDER] + SCRIPTS.get(family(shape), []):
        f = repo / p
        h.update(p.encode() + b"\0" + (f.read_bytes() if f.exists() else b"missing") + b"\0")
    return h.hexdigest()[:16]


class _Refs:
    def __init__(self, form: dict):
        self.by = {r["id"]: r for r in form.get("refs") or []}

    def inside(self, rid: str | None) -> bool:
        r = self.by.get(rid or "")
        if not r:
            return False
        pl = r.get("placement") or {}
        up = pl.get("container") or pl.get("carried_by")
        if up:
            return self.inside(up)
        return bool((r.get("at") or {}).get("interior"))

    def where(self, rid) -> str:
        return "inside" if self.inside(rid) else "outside"

    def kind(self, rid) -> str:
        r = self.by.get(rid or "")
        if not r:
            return "thing"
        if r["kind"] == "person":
            words = (r["id"] + " " + (r.get("name") or "")).lower()
            return "creature" if any(w in words for w in CREATURE_WORDS) else "person"
        if r["kind"] in ("door", "marker"):
            return r["kind"]
        pl = r.get("placement") or {}
        base = (pl.get("base") or {}).get("kind")
        if "contents" in r:
            return "container"
        if base == "existing_base":
            return "activator"
        if r.get("text"):
            return "read:book"
        return "thing"


def form_shapes(form: dict) -> set[str]:
    """The shapes a quest form is built from, in the tally's words (tools/questform/provingground/tally.py)."""
    R = _Refs(form)
    out: set[str] = set()
    st = form["quest"]["start"]
    out.add({"game": "start.game", "quest_stage": "start.quest_stage", "start_quest": "start.game",
             "actor_dialogue": "start.actor_dialogue"}.get(st["by"], "start.game"))
    for r in form.get("refs") or []:
        if r.get("parent"):
            out.add("ref.enable_set")
        if r.get("allies"):
            out.add("ref.allies")
    for ln in form.get("lines") or []:
        for r in ln["results"]:
            if r.get("do") in ("take_made_potion", "play_scene", "bring_to_player"):
                out.add(f"result.{r['do']}")
        if ln["kind"] == "scene":           # a scene's line: its shape is the scene's (result.play_scene)
            continue
        if ln["first_stage"] == 0 and any(r.get("do") == "set_stage" for r in ln["results"]):
            out.add("start.line")
        kind = {"speaks_first": "speaks_first", "answer": "answer"}.get(ln["kind"], "topic")
        if any(r.get("do") == "set_stage" for r in ln["results"]) or kind != "topic":
            out.add(f"trigger.line:{kind}:{R.kind(ln['speaker'])}@{R.where(ln['speaker'])}")
        for c in ln.get("conditions") or []:
            g = GATE.get(c.get("is"))
            if g:
                out.add(g)
        for r in ln["results"]:
            if r.get("do") == "speaker_hostile":
                out.add("result.speaker_hostile")
        if any(r.get("do") not in ("set_stage", "speaker_hostile", "take_made_potion", "play_scene", "bring_to_player")
               for r in ln["results"]):
            out.add("line.results")        # a line that runs rows of its own (a topic's grants), not a stage's
    for t in form.get("triggers") or []:
        if t["kind"] == "quest_stage":
            out.add("trigger.quest_stage")
        elif t["kind"] == "take":
            pl = (R.by.get(t["ref"]) or {}).get("placement") or {}
            what = "container" if pl.get("container") and R.kind(t["ref"]) != "container" and not pl.get("carried_by") else "thing"
            out.add(f"trigger.take:{what}@{R.where(t['ref'])}")
        elif t["kind"] == "use":
            k = R.kind(t["ref"])
            out.add(f"trigger.use:{k}@{R.where(t['ref'])}")
        elif t["kind"] == "open":
            out.add(f"trigger.open:door@{R.where(t['ref'])}")
        elif t["kind"] == "death":
            out.add(f"trigger.death:{R.kind(t['ref'])}@{R.where(t['ref'])}")
        elif t["kind"] == "arrive":
            out.add(f"trigger.arrive:marker@{R.where(t['ref'])}")
        elif t["kind"] == "yield":
            out.add(f"trigger.yield:person@{R.where(t['ref'])}")
        elif t["kind"] in ("theft", "wake", "timer"):
            out.add(f"trigger.{t['kind']}")
        elif t["kind"] == "cast":
            out.add(f"trigger.cast:person@{R.where(t['ref'])}" if "sets" in t else "gate.cast")
        # a quest found at its site: running from the game's start at a hidden stage 0, a take or a death there moves it
        if st["by"] == "game" and st["stage"] == 0 and t.get("prerequisite") == 0 and t["kind"] in ("take", "death"):
            out.add("start.found:" + t["kind"])
    for s in form.get("stages") or []:
        if s.get("ending") in ("completed", "failed"):
            out.add(f"ending.{s['ending']}")
        res, black, behind, said = [], False, [], 0
        for r in s.get("results") or []:     # what a fade to black hides is one shape with the fade
            if r.get("do") == "fade":
                black = r["to"] == "black"
            elif black and r.get("do") in ("switch_on", "switch_off"):
                behind.append(r)
                continue
            elif black and r.get("do") == "show_message":
                said += 1
            res.append(r)
        if behind:
            out.add("result.ending_scene" if said >= 2 else "result.fade_gone")
        elif said >= 2 and any(r.get("do") == "fade" for r in res):
            out.add("result.ending_scene")
        for r in res:
            op = r.get("do")
            if op == "fight_to_yield":    # the fight's start: its shape is the yield trigger's
                continue
            if op == "set_stage":
                if s.get("shown") is not False or not r.get("if_held"):
                    out.add("result.set_stage") if not r.get("if_held") else None
            elif op == "teach_spell":
                out.add("result.teach_spell:load_order_spell")
            elif op in ("switch_on", "switch_off") and R.kind(r.get("ref")) == "marker":
                out.add(f"result.{op}:enable_parent@{R.where(r.get('ref'))}")
            elif op in REF_OPS:
                out.add(f"result.{op}:{R.kind(r.get('ref')).replace('read:book', 'thing')}@{R.where(r.get('ref'))}")
            elif op:
                out.add(f"result.{op}")
    for o in form.get("objectives") or []:
        for t in o.get("targets") or []:
            out.add(f"objective.marker:{R.kind(t).replace('read:', '')}")
    for m in form.get("must_live") or []:
        out.add("must_live.until" if "to" in m else "must_live.fail")
    return out


def load(path: Path | None = None) -> dict:
    path = path or PROVEN
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {"strict": False, "shapes": {}}


def save(doc: dict, path: Path | None = None) -> None:
    path = path or PROVEN
    doc["shapes"] = dict(sorted(doc["shapes"].items()))
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")


def faults(form: dict, doc: dict, repo: Path = REPO) -> list[str]:
    """One line per shape the quest uses that the set does not hold proven at its current hash, naming the
    station to walk."""
    from tools.questform.provingground import stations
    cov = stations.coverage()
    out = []
    for s in sorted(form_shapes(form)):
        row = doc["shapes"].get(s)
        if row and row.get("hash") == shape_hash(s, repo):
            continue
        where = ", ".join(cov.get(s, [])) or "none (a shape no station covers: add one, docs/design/block-test.md)"
        why = "its builder or scripts changed since it was proven" if row else "not proven"
        out.append(f"{form['quest']['id']}: {s} is {why}: walk station {where}")
    return out


_LOG = re.compile(r"^(\S+) PASS (\S+)$")


def record(logs: list[Path], doc: dict, repo: Path = REPO) -> list[str]:
    """Each station a log passes: its covered shapes proven at today's hashes, with the log that proved them."""
    from tools.questform.provingground import stations
    by = {st["id"]: st for st in stations.STATIONS}
    done = []
    for log in logs:
        for line in log.read_text(encoding="utf-8").splitlines():
            m = _LOG.match(line.strip())
            if not m:
                continue
            st = by.get(re.sub(r"[a-z]$", "", m.group(1))) or by.get(m.group(1))
            if not st:
                continue
            for s in st["covers"]:
                doc["shapes"][s] = {"hash": shape_hash(s, repo), "station": st["id"], "log": log.name}
            done.append(st["id"])
    return done


def record_hand(station: str, evidence: str, doc: dict, repo: Path = REPO) -> list[str]:
    """A station the walker passed by hand, its shapes proven at today's hashes with the evidence named."""
    from tools.questform.provingground import stations
    st = next((x for x in stations.STATIONS if x["id"] == station), None)
    if not st:
        raise SystemExit(f"proven: no station {station}")
    if not evidence.strip():
        raise SystemExit("proven: a hand pass names its evidence (film, stills, console reads)")
    for s in st["covers"]:
        doc["shapes"][s] = {"hash": shape_hash(s, repo), "station": st["id"], "log": "hand: " + evidence.strip()}
    return list(st["covers"])


def record_shapes(codes: list[str] | None = None) -> dict[str, list[str]]:
    """Each main-quest record's shapes and joints (the tally's reading of newworld/story/quests/main)."""
    from tools.questform.provingground import tally
    shapes, adj = tally.from_records()
    out: dict[str, set] = {}
    for k, used in list(shapes.items()) + list(adj.items()):
        for code in used:
            out.setdefault(code, set()).add(k)
    want = {c.upper() for c in codes or []}
    return {c: sorted(v) for c, v in sorted(out.items()) if not want or c.upper() in want}


def records_report(doc: dict, codes: list[str] | None = None, repo: Path = REPO) -> list[str]:
    from tools.questform.provingground import stations
    cov = stations.coverage()
    lines = []
    for code, used in record_shapes(codes).items():
        ok = [s for s in used if (doc["shapes"].get(s) or {}).get("hash") == shape_hash(s, repo)]
        lines.append(f"{code}: {len(ok)} of {len(used)} shapes and joints proven")
        for s in used:
            row = doc["shapes"].get(s)
            if s in ok:
                lines.append(f"  proven     {s} ({row['station']})")
            else:
                why = "changed since proven" if row else "not proven"
                lines.append(f"  {why:<10} {s}: walk {', '.join(cov.get(s, [])) or 'no station covers it'}")
    return lines


def main(argv: list[str]) -> int:
    doc = load()
    if argv and argv[0] == "--record":
        done = record([Path(p) for p in argv[1:]], doc)
        save(doc)
        print(f"proven: {len(done)} station(s) recorded ({', '.join(done) or 'none'}); "
              f"{len(doc['shapes'])} shapes proven; strict {doc['strict']}")
        return 0
    if argv and argv[0] == "--hand":
        if len(argv) < 3:
            raise SystemExit("proven --hand <station> <evidence>")
        n = record_hand(argv[1], " ".join(argv[2:]), doc)
        save(doc)
        print(f"proven: {argv[1]} recorded by hand ({len(n)} shapes and joints); {len(doc['shapes'])} proven")
        return 0
    if argv and argv[0] == "--strict":
        doc["strict"] = True
        save(doc)
        print("proven: strict; a quest with an unproven shape is refused")
        return 0
    if not argv or argv[0] == "--records":
        lines = records_report(doc, argv[1:])
        print("\n".join(lines) if lines else "proven: no main-quest record found")
        return 0 if lines else 1
    files = [f for p in map(Path, argv) for f in (sorted(p.glob("*.json")) if p.is_dir() else [p])]
    bad = []
    for f in files:
        bad += faults(json.loads(f.read_text()), doc)
    for b in bad:
        print(("FAIL " if doc["strict"] else "report ") + b)
    mode = "refuses" if doc["strict"] else "reports (strict once `proven --strict` turns it on)"
    print(f"proven: {len(files)} quest(s), {len(bad)} shape(s) not proven; the check {mode}")
    if not files:     # a check over no quest proves nothing: the caller pointed it at the wrong place
        print("FAIL proven: no quest form to check in " + " ".join(argv))
        return 1
    return 1 if bad and doc["strict"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
