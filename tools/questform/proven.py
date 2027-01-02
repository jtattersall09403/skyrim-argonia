"""The proven set: the block shapes the game has shown working, and the report of a quest's shapes against it.

A shape is proven by a walk in the game: a station of the proving ground (made only to narrow down a fault a quest
walk found and could not explain), or a quest walk that passed using the shape. Nothing refuses a quest for a shape
no station has walked: the check reports and the quest's own walk is the proof.

A station's proof keeps the key of what the game ran for it: the station's built records in the walked plugin (every
record whose editor id names the station, and each topic's lines; their bytes, canonical and hashed) and the content
of every generic script those records attach. The check compares it with the same key of the station as built today
(`plugin.sh pg-test` writes each built station's records hash, per builder, to the machine's `state/pg-keys.json`).
A builder or script change that leaves a station's records and scripts as they were stales nothing; one that changes
them returns exactly that station's shapes to it. A quest walk's proof is the walk itself and stands as recorded.

    python3 -m tools.questform proven <form.json|dir> ...    a quest's shapes against the set (a report, never a refusal)
    python3 -m tools.questform proven [--records MN01 ...]   each main-quest record's shapes and joints, proven or not,
                                                             with the station to walk (all records when none named)
    python3 -m tools.questform proven --record <walk.log> ... record each passed station's shapes as proven
    python3 -m tools.questform proven --hand <station> [--shapes a,b] <evidence>   record a station the walker passed
                                                             by hand (or only the shapes named, as each is seen), the
                                                             evidence (film, stills, console reads) kept with it
    python3 -m tools.questform proven --quest-walk <form.json> <evidence>   record every shape of a quest whose walk
                                                             in the game passed, the evidence kept with it
    python3 -m tools.questform proven --rekey               re-key proofs from the kept plugin files they were walked on
    python3 -m tools.questform proven --note-build <esp> <station>...   key the stations a pg-test built (plugin.sh)
"""
from __future__ import annotations

import hashlib
import json
import time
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


def _records(esp: bytes):
    """(type, editor id or the topic's for a line, data) of every record of a plugin, its compressed ones opened."""
    import struct
    import zlib
    dial: dict[int, str] = {}

    def walk(off: int, end: int, topic: int | None):
        while off < end:
            typ, size = esp[off:off + 4], struct.unpack_from("<I", esp, off + 4)[0]
            if typ == b"GRUP":
                label, gtype = struct.unpack_from("<Ii", esp, off + 8)
                yield from walk(off + 24, off + size, label if gtype == 7 else topic)
                off += size
                continue
            flags, fid = struct.unpack_from("<II", esp, off + 8)
            data = esp[off + 24:off + 24 + size]
            if flags & 0x40000:
                data = zlib.decompress(data[4:])
            ed, o = None, 0
            while o + 6 <= len(data):
                t, n = data[o:o + 4], struct.unpack_from("<H", data, o + 4)[0]
                if t == b"EDID":
                    ed = data[o + 6:o + 6 + n].rstrip(b"\0").decode("utf-8", "replace")
                    break
                o += 6 + n
            if typ == b"DIAL" and ed:
                dial[fid] = ed
            if ed is None and typ == b"INFO" and topic is not None:
                ed = dial.get(topic)
            yield typ.decode(), ed, data
            off += 24 + size
    return list(walk(0, len(esp), None))


def _station_re(station: str) -> re.Pattern:
    tail = "" if station[-1].isalpha() else "[a-z]?"
    return re.compile(rf"(?:^|_){re.escape(station)}{tail}(?:_|$)", re.I)


def station_records(esp: bytes, station: str) -> tuple[str, list[str]]:
    """(hash of the station's built records, the generic scripts they attach): the records whose editor id names
    the station (a topic's lines by their topic), sorted by type and editor id."""
    want = _station_re(station)
    h = hashlib.sha256()
    scripts: set[str] = set()
    for typ, ed, data in sorted((r for r in _records(esp) if r[0] != "TES4" and r[1] and want.search(r[1])),
                                key=lambda r: (r[0], r[1], r[2])):
        h.update(typ.encode() + b"\0" + ed.encode() + b"\0" + data)
        scripts |= {m.decode() for m in re.findall(rb"ARG_[A-Za-z0-9_]+", data)}
    return h.hexdigest()[:16], sorted(scripts)


def scripts_hash(scripts: list[str], repo: Path = REPO) -> str:
    h = hashlib.sha256()
    for n in scripts:
        f = repo / "papyrus" / f"{n}.psc"
        if f.exists():
            h.update(n.encode() + b"\0" + f.read_bytes())
    return h.hexdigest()[:16]


def station_key(rec_hash: str, scripts: list[str], repo: Path = REPO) -> str:
    return hashlib.sha256(f"{rec_hash}:{scripts_hash(scripts, repo)}".encode()).hexdigest()[:16]


def builder_hash(repo: Path = REPO) -> str:
    """The builder by its source (every file of tools/ArgoniaPlugin): which build's station keys hold for this tree."""
    h = hashlib.sha256()
    for f in sorted((repo / "tools/ArgoniaPlugin").glob("*.cs")):
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    return h.hexdigest()[:16]


def keys_path() -> Path:
    import os
    return Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "pg-keys.json"


def note_build(esp: Path, stations_built: list[str], repo: Path = REPO) -> dict[str, dict]:
    """After `plugin.sh pg-test`: each built station's records hash and scripts, under today's builder."""
    data = esp.read_bytes()
    got = {}
    for st in stations_built:
        h, sc = station_records(data, st)
        got[st] = {"records": h, "scripts": sc, "at": time.time()}
    p = keys_path()
    doc = json.loads(p.read_text()) if p.exists() else {}
    doc.setdefault(builder_hash(repo), {}).update(got)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    return got


def current_key(station: str, repo: Path = REPO) -> str | None:
    """The station's key as built on this tree's builder, or None when it has not been built on it."""
    p = keys_path()
    row = (json.loads(p.read_text()) if p.exists() else {}).get(builder_hash(repo), {}).get(station)
    return station_key(row["records"], row["scripts"], repo) if row else None


def last_keys(station: str, repo: Path = REPO) -> set[str]:
    """The station's keys as it was last built on any builder, under today's scripts: the newest timed note's, or
    every builder's while none is timed (notes before times were kept). What the game ran for it at its last build,
    before this tree's builder rebuilt it."""
    p = keys_path()
    rows = [b[station] for b in (json.loads(p.read_text()) if p.exists() else {}).values() if station in b]
    newest = max((r.get("at", 0) for r in rows), default=0)
    return {station_key(r["records"], r["scripts"], repo) for r in rows if r.get("at", 0) == newest}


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
        if base == "existing_base":   # a base of the load order's, by its record type: a mat a thing, a lever an activator
            from tools.questform.provingground.tally import thing_kind
            return thing_kind((base_index().get((pl.get("base") or {}).get("id") or "") or {}).get("sig") or "ACTI")
        if r.get("text"):
            return "read:book"
        return "thing"


_BASES: dict | None = None


def base_index() -> dict:
    """The load order's bases by form key (tools/questform/baseindex.py), read once."""
    global _BASES
    if _BASES is None:
        from tools.questform import baseindex
        _BASES = baseindex.new_world()
    return _BASES


def form_shapes(form: dict) -> set[str]:
    """The shapes a quest form is built from, in the tally's words (tools/questform/provingground/tally.py)."""
    R = _Refs(form)
    out: set[str] = set()
    st = form["quest"]["start"]
    out.add({"game": "start.game", "quest_stage": "start.quest_stage", "start_quest": "start.game",
             "actor_dialogue": "start.actor_dialogue"}.get(st["by"], "start.game"))
    if st.get("when"):
        out.add("start.actor_dialogue.when")
    if any(ln.get("player_within") for ln in form.get("lines") or []):
        out.add("scene.overheard")
    for r in form.get("refs") or []:
        if r.get("parent"):
            out.add("ref.enable_set")
        if r.get("allies"):
            out.add("ref.allies")
        if r.get("held"):
            out.add("ref.held")
        if r.get("freed"):
            out.add("ref.held.freed")
        if r.get("waits"):
            out.add("ref.waits")
        if r.get("picked"):
            out.add("ref.thing.picked")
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
            if "seen" in t:
                out.add("trigger.take.seen")
        elif t["kind"] == "use":
            k = R.kind(t["ref"])
            out.add(f"trigger.use:{k}@{R.where(t['ref'])}")
        elif t["kind"] == "open":
            out.add(f"trigger.open:{'door' if R.kind(t['ref']) == 'door' else 'container'}@{R.where(t['ref'])}")
        elif t["kind"] == "death":
            out.add(f"trigger.death:{R.kind(t['ref'])}@{R.where(t['ref'])}")
        elif t["kind"] == "arrive":
            out.add(f"trigger.arrive:marker@{R.where(t['ref'])}")
        elif t["kind"] == "yield":
            out.add(f"trigger.yield:person@{R.where(t['ref'])}")
        elif t["kind"] in ("theft", "wake", "timer"):
            out.add(f"trigger.{t['kind']}")
        elif t["kind"] == "cast":
            out.add(f"trigger.cast:person@{R.where(t['ref'])}" if "sets" in t else
                    "gate.cast-beside" if t.get("beside") else "gate.cast")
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
                if not r.get("if_held") and not r.get("if_number"):
                    out.add("result.set_stage")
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
        return {"shapes": {}}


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
        if row and row.get("quest"):    # a quest walk passed using it
            continue
        now = current_key(row["station"], repo) if row and row.get("station") else None
        if row and now and row.get("hash") == now:
            continue
        where = ", ".join(cov.get(s, [])) or "none (a shape no station covers: add one, docs/design/block-test.md)"
        why = ("its station is not built on this builder yet (plugin.sh pg-test " + row["station"] + ")" if row and not now
               else "its station's built records or scripts changed since it was proven" if row else "not proven")
        out.append(f"{form['quest']['id']}: {s} is {why}: walk it in the quest, or station {where} to narrow a fault")
    return out


_LOG = re.compile(r"^(\S+) PASS (\S+)$")


def walked_plugin() -> Path:
    """The proof plugin the play machine holds now: staged.json, which infra/gpu-box/proof_plugin.sh writes each time
    it stages a plugin or finds it current. latest.json names only the last green pg-test, which may be a partial run
    of another lane's and was never staged."""
    d = keys_path().parent / "proof"
    staged = d / "staged.json"
    if not staged.exists():
        raise SystemExit("proven: no staged.json: run infra/gpu-box/proof_plugin.sh (walk_ready.sh --proof) first, or "
                         "name the plugin walked on")
    return Path(json.loads(staged.read_text())["esp"])


def walked_row(station: str, esp: Path, log: str, repo: Path = REPO) -> dict:
    """The proof of a station walked on `esp`: its key from that very file, and the file's sha kept with it."""
    data = esp.read_bytes()
    h, sc = station_records(data, station)
    return {"hash": station_key(h, sc, repo), "station": station, "log": log,
            "esp": esp.name, "esp_sha": hashlib.sha256(data).hexdigest()[:16]}


def rekey(doc: dict, proof_dir: Path | None = None, repo: Path = REPO) -> list[str]:
    """Proofs re-keyed from the very plugin file that was walked, while it is kept (the same walk, never a computed
    pass): the file named in the proof (`esp`, or "plugin <sha>" in a hand proof's evidence)."""
    proof_dir = proof_dir or keys_path().parent / "proof"
    done = []
    for s, row in doc["shapes"].items():
        name = row.get("esp")
        m = re.search(r"plugin ([0-9a-f]{12})", row.get("log", ""))
        if not name and m:
            name = f"ArgoniaProvingGround-{m.group(1)}.esp"
        f = proof_dir / name if name else None
        if f and f.exists() and row.get("station"):
            new = walked_row(row["station"], f, row.get("log", ""), repo)
            if row.get("esp_sha") and row["esp_sha"] != new["esp_sha"]:
                continue   # the file kept under that name is not the one walked
            doc["shapes"][s] = new
            done.append(s)
    return done


def _fields(data: bytes) -> dict[str, list[bytes]]:
    """A record's fields by signature, each in its order (a repeated field, as a person's factions, is a list)."""
    import struct
    out: dict[str, list[bytes]] = {}
    o = 0
    while o + 6 <= len(data):
        t, n = data[o:o + 4].decode("latin-1"), struct.unpack_from("<H", data, o + 4)[0]
        out.setdefault(t, []).append(data[o + 6:o + 6 + n])
        o += 6 + n
    return out


# a field whose parts are told apart: a person's ACBS, its template flags (which parts it takes from its template:
# its factions among them) at bytes 18-19 apart from its level, stats and other flags
_PARTS = {("NPC_", "ACBS"): {"template": (18, 20)}}


def _part(typ: str, f: str, a: list[bytes] | None, b: list[bytes] | None) -> str:
    parts = _PARTS.get((typ, f))
    if parts and a and b and len(a) == len(b) == 1 and len(a[0]) == len(b[0]):
        x, y = a[0], b[0]
        diff = [i for i in range(len(x)) if x[i] != y[i]]
        for name, (lo, hi) in parts.items():
            if all(lo <= i < hi for i in diff):
                return f"{typ}.{f}.{name}"
    return f"{typ}.{f}"


def _masters(esp: bytes) -> list[str]:
    """A plugin's masters in order: a form id's top byte indexes them, and the plugin itself is the next index."""
    import struct
    size = struct.unpack_from("<I", esp, 4)[0]
    return [m[:-1].decode("latin-1") for m in _fields(esp[24:24 + size]).get("MAST", [])]


def _same_but_renumbered(x: bytes, y: bytes, remap: dict[int, int]) -> bool:
    """x and y differ only in form ids whose master index the two plugins number differently (a master added before
    another moves its index): every differing byte is the top byte of a 4-byte id whose low bytes agree and whose
    index maps from x's numbering to y's."""
    if len(x) != len(y):
        return False
    for i in (i for i in range(len(x)) if x[i] != y[i]):
        if i < 3 or x[i - 3:i] != y[i - 3:i] or remap.get(x[i]) != y[i]:
            return False
    return True


def _vmad_bare(vmad: bytes):
    """A VMAD's scripts with every array property that has no entries left out, and the bytes after them as they are:
    the game refuses an empty array property at load and leaves it None, so a VMAD that differs from another only
    by such properties runs the same. None when it cannot be read (then it is compared as bytes)."""
    import struct

    def ws(i):
        n = struct.unpack_from("<H", vmad, i)[0]
        return vmad[i + 2:i + 2 + n], i + 2 + n

    def val(i, t):
        if t == 1:
            return vmad[i:i + 8], i + 8
        if t == 2:
            return ws(i)
        if t in (3, 4):
            return vmad[i:i + 4], i + 4
        if t == 5:
            return vmad[i:i + 1], i + 1
        if 11 <= t <= 15:
            n = struct.unpack_from("<I", vmad, i)[0]
            out, i = [], i + 4
            for _ in range(n):
                v, i = val(i, t - 10)
                out.append(v)
            return tuple(out), i
        raise ValueError(t)
    try:
        _, _, count = struct.unpack_from("<hhH", vmad, 0)
        i, scripts = 6, []
        for _ in range(count):
            name, i = ws(i)
            status, n = vmad[i], struct.unpack_from("<H", vmad, i + 1)[0]
            i += 3
            props = []
            for _ in range(n):
                pname, i = ws(i)
                t, s = vmad[i], vmad[i + 1]
                v, i = val(i + 2, t)
                if not (11 <= t <= 15 and v == ()):
                    props.append((pname, t, s, v))
            scripts.append((name, status, props))
        return vmad[:4], scripts, vmad[i:]
    except (ValueError, struct.error, IndexError):
        return None


def station_diff(old: bytes, new: bytes, station: str, same: set[str] | None = None) -> set[str]:
    """The (record type, field) pairs that differ between a station's records in two plugins, as `NPC_.SNAM`; a record
    on one side only is `<type>.+record` or `<type>.-record`. A form id the two plugins only number differently (their
    master lists differ) is the same form, never a difference. A field judged the same though its bytes differ is
    added to `same` with why."""
    want = _station_re(station)
    om, nm = _masters(old), _masters(new)
    remap = {i: nm.index(m) for i, m in enumerate(om) if m in nm and nm.index(m) != i}
    if len(om) != len(nm):
        remap[len(om)] = len(nm)       # the plugin's own forms

    def by(esp):
        got: dict[tuple, list[bytes]] = {}
        for typ, ed, data in _records(esp):
            if typ != "TES4" and ed and want.search(ed):
                got.setdefault((typ, ed), []).append(data)
        return got
    a, b = by(old), by(new)
    out: set[str] = set()
    for k in set(a) | set(b):
        typ = k[0]
        if k not in a:
            out.add(f"{typ}.+record")
        elif k not in b:
            out.add(f"{typ}.-record")
        elif sorted(a[k]) != sorted(b[k]):
            if len(a[k]) != len(b[k]):
                out.add(f"{typ}.+record" if len(b[k]) > len(a[k]) else f"{typ}.-record")
                continue
            for x, y in zip(sorted(a[k]), sorted(b[k])):
                fx, fy = _fields(x), _fields(y)
                for f in set(fx) | set(fy):
                    u, v = fx.get(f), fy.get(f)
                    if f == "VMAD" and u and v and len(u) == len(v) == 1 and (bare := _vmad_bare(u[0])) is not None \
                            and bare == _vmad_bare(v[0]):
                        if same is not None:
                            same.add(f"{typ}.VMAD: only empty array properties differ (the game leaves them None)")
                        continue
                    if u != v and not (u and v and len(u) == len(v)
                                       and all(_same_but_renumbered(p, q, remap) for p, q in zip(u, v))):
                        out.add(_part(typ, f, u, v))
    return out


def note_exercised(doc: dict, esp: Path, station: str, fields: list[str]) -> None:
    """A hand walk on `esp` names the record fields it exercised in the game (`NPC_.SNAM`: a person's factions)."""
    sha = hashlib.sha256(esp.read_bytes()).hexdigest()[:16]
    row = doc.setdefault("exercised", {}).setdefault(sha, {"esp": esp.name, "fields": {}})
    for f in fields:
        if not re.fullmatch(r"[A-Z0-9_]{4}\.(?:[A-Z0-9_]{4}(?:\.[a-z]+)?|[+-]record)", f):
            raise SystemExit(f"proven: field {f} is no <record type>.<field signature> (NPC_.SNAM, NPC_.CRIF)")
        row["fields"].setdefault(f, [])
        if station not in row["fields"][f]:
            row["fields"][f].append(station)


def rekey_by_diff(doc: dict, new: Path, proof_dir: Path | None = None, repo: Path = REPO,
                  write: bool = True) -> list[tuple[str, list[str], str]]:
    """Each proven station carried to the plugin `new` when its records there differ from those it was walked on only
    in fields a station hand-walked on `new` exercised, and its generic scripts are the same: (station, changed fields,
    verdict) per station. A station with any other change keeps its old key and is walked."""
    proof_dir = proof_dir or keys_path().parent / "proof"
    nd = new.read_bytes()
    sha = hashlib.sha256(nd).hexdigest()[:16]
    ex = set((doc.get("exercised", {}).get(sha) or {}).get("fields", {}))
    rows: dict[str, list[str]] = {}
    for s, row in doc["shapes"].items():
        rows.setdefault(row.get("station", ""), []).append(s)
    out = []
    for st, shapes in sorted(rows.items()):
        olds = {doc["shapes"][s].get("esp") for s in shapes}
        if any(doc["shapes"][s].get("esp_sha") == sha for s in shapes) and len(olds) == 1:
            out.append((st, [], "walked on it"))
            continue
        verdicts, alike = [], set()
        for s in shapes:
            row = doc["shapes"][s]
            if row.get("esp_sha") == sha:
                continue
            f = proof_dir / (row.get("esp") or "-")
            od = f.read_bytes() if f.exists() else None
            if od is None or hashlib.sha256(od).hexdigest()[:16] != row.get("esp_sha"):
                verdicts.append((s, None, "walk: the plugin it was walked on is not kept"))
                continue
            oh, osc = station_records(od, st)
            nh, nsc = station_records(nd, st)
            if station_key(oh, osc, repo) != row["hash"]:
                verdicts.append((s, None, "walk: its generic scripts changed since it was walked"))
                continue
            if osc != nsc:
                verdicts.append((s, None, "walk: it attaches other generic scripts"))
                continue
            d = sorted(station_diff(od, nd, st, alike))
            rest = [x for x in d if x not in ex]
            verdicts.append((s, d, f"walk: {', '.join(rest)} changed and no walk on it exercised them" if rest
                             else "rekeyed"))
        fields = sorted({x for _, d, _ in verdicts if d for x in d})
        bad = [v for _, _, v in verdicts if v != "rekeyed"]
        if bad:
            out.append((st, fields, bad[0]))
            continue
        out.append((st, fields, "rekeyed"))
        if write:
            for s, _, _ in verdicts:
                old = doc["shapes"][s]
                doc["shapes"][s] = walked_row(st, new, old.get("log", ""), repo) | {
                    "rekeyed_from": old.get("esp"), "rekeyed_fields": fields} | (
                    {"rekeyed_alike": sorted(alike)} if alike else {})
    return out


def eye_steps(station: str) -> list[str]:
    """The station's steps the walker judges by eye (its expect file's `eye` lines): none of them is in a log."""
    from tools.questform.provingground import stations
    f = stations.EXPECT / f"{station}.txt"
    return [ln for ln in f.read_text(encoding="utf-8").splitlines() if ln.startswith("eye ")] if f.exists() else []


def record(logs: list[Path], doc: dict, repo: Path = REPO, esp: Path | None = None) -> list[str]:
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
            if not st or eye_steps(st["id"]):  # a station with steps judged by eye is proven only by hand
                continue
            for s in st["covers"]:
                doc["shapes"][s] = walked_row(st["id"], esp or walked_plugin(), log.name, repo)
            done.append(st["id"])
    return done


def record_hand(station: str, evidence: str, doc: dict, repo: Path = REPO, esp: Path | None = None,
                only: list[str] | None = None) -> list[str]:
    """A station the walker passed by hand, its shapes (or only those named, the moment the game shows each) proven at
    today's hashes with the evidence named."""
    from tools.questform.provingground import stations
    st = next((x for x in stations.STATIONS if x["id"] == station), None)
    if not st:
        raise SystemExit(f"proven: no station {station}")
    if not evidence.strip():
        raise SystemExit("proven: a hand pass names its evidence (film, stills, console reads)")
    covers = [s for s in st["covers"] if not only or s in only]
    if only and (bad := sorted(set(only) - set(st["covers"]))):
        raise SystemExit(f"proven: {station} does not cover {', '.join(bad)} (it covers {', '.join(st['covers'])})")
    esp = esp or walked_plugin()
    if not station_records(esp.read_bytes(), st["id"])[1]:
        raise SystemExit(f"proven: {esp.name} holds no records of {station}: it is not the plugin {station} was walked on")
    for s in covers:
        doc["shapes"][s] = walked_row(st["id"], esp, "hand: " + evidence.strip(), repo)
    return covers


def record_quest_walk(form: dict, evidence: str, doc: dict) -> list[str]:
    """Every shape of a quest whose walk in the game passed, proven by that walk with the evidence kept."""
    if not evidence.strip():
        raise SystemExit("proven: a quest walk names its evidence (walk sheet, stills, console reads)")
    qid = form["quest"]["id"]
    shapes = sorted(form_shapes(form))
    for s in shapes:
        if not (doc["shapes"].get(s) or {}).get("quest"):
            doc["shapes"][s] = {"quest": qid, "log": "quest walk: " + evidence.strip()}
    return shapes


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
        ok, last = [], []
        for s in used:
            r = doc["shapes"].get(s) or {}
            if r.get("quest"):
                ok.append(s)
            elif r.get("hash") and (now := current_key(r.get("station", ""), repo)) is not None:
                if r["hash"] == now:
                    ok.append(s)
            elif r.get("hash") and r["hash"] in last_keys(r.get("station", ""), repo):
                last.append(s)
        tail = f"; {len(last)} more as last built, not yet rebuilt on this builder (plugin.sh pg-test)" if last else ""
        lines.append(f"{code}: {len(ok)} of {len(used)} shapes and joints proven{tail}")
        for s in used:
            row = doc["shapes"].get(s)
            if s in ok:
                lines.append(f"  proven     {s} ({row.get('station') or 'quest walk'})")
            elif s in last:
                lines.append(f"  as built   {s} ({row['station']}): proven on its last build; not built on this builder")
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
              f"{len(doc['shapes'])} shapes proven")
        return 0
    if argv and argv[0] == "--hand":
        only = None
        if len(argv) > 3 and argv[2] == "--shapes":
            only = argv[3].split(",")
            argv = argv[:2] + argv[4:]
        fields = None
        if len(argv) > 3 and argv[2] == "--fields":
            fields = argv[3].split(",")
            argv = argv[:2] + argv[4:]
        if len(argv) < 3:
            raise SystemExit("proven --hand <station> [--shapes a,b] [--fields NPC_.SNAM,..] <evidence>")
        n = record_hand(argv[1], " ".join(argv[2:]), doc, only=only)
        if fields:
            note_exercised(doc, walked_plugin(), argv[1], fields)
        print(f"proven: {argv[1]} recorded by hand ({len(n)} shapes and joints); {len(doc['shapes'])} proven")
        if fields:   # the fields this walk exercised carry every other station whose records differ only in them
            got = rekey_by_diff(doc, walked_plugin())
            for st, fl, v in got:
                if v != "walked on it":
                    print(f"  {st}: {v}" + (f" ({' '.join(fl)})" if fl and v == "rekeyed" else ""))
            print(f"proven: {sum(v == 'rekeyed' for _, _, v in got)} more station(s) carried by diff; the rest named "
                  "above are walked")
        save(doc)
        return 0
    if argv and argv[0] == "--rekey-by-diff":
        dry = "--dry" in argv
        rest = [a for a in argv[1:] if a != "--dry"]
        got = rekey_by_diff(doc, Path(rest[0]) if rest else walked_plugin(), write=not dry)
        if not dry:
            save(doc)
        print("| station | changed fields | verdict |\n|---|---|---|")
        for st, fields, v in got:
            print(f"| {st} | {' '.join(fields) or '-'} | {v} |")
        n = sum(v == "rekeyed" for _, _, v in got)
        print(f"proven: {n} of {len(got)} stations rekeyed by diff{' (dry run: nothing written)' if dry else ''}")
        return 0
    if argv and argv[0] == "--rekey":
        n = rekey(doc)
        save(doc)
        print(f"proven: {len(n)} shapes re-keyed from the plugin files they were walked on")
        return 0
    if argv and argv[0] == "--note-build":
        got = note_build(Path(argv[1]), argv[2:])
        print(f"proven: {len(got)} station(s) keyed on builder {builder_hash()}")
        return 0
    if argv and argv[0] == "--quest-walk":
        got = record_quest_walk(json.loads(Path(argv[1]).read_text()), " ".join(argv[2:]), doc)
        save(doc)
        print(f"proven: {len(got)} shape(s) proven by the walk of {argv[1]}")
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
        print("report " + b)
    print(f"proven: {len(files)} quest(s), {len(bad)} shape(s) not yet walked; the check reports and never refuses")
    if not files:     # a check over no quest proves nothing: the caller pointed it at the wrong place
        print("FAIL proven: no quest form to check in " + " ".join(argv))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
