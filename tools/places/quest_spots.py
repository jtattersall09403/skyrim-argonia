"""The things the quest records put at a place, and where each stands (docs/design/quests-on-a-world.md, "Where a
quest's thing stands"; docs/design/place-studio.md, "Quest things").

A quest record's `placements` row anchored `{place: <place id>}` says what the quest puts there, in words (`need`,
`room`); the exact spot is the owner's, set in the studio, and kept in one row of the place's `quests.jsonl`:
`{id: "<quest id>/<ref>", quest, ref, space, pos: [x, y, z], rot: [0, 0, heading]}`. Nothing else holds a quest
thing's spot: the quest builder reads it from there as the form's `at`.

`payload(place_id)` is what the studio shows: every such thing with when it is in the world (the stage or ending that
switches it on and off, or from the start of the game), the words the record asks for, its spot or none yet, and
links into the story explorer at its quest and stage. A spot row whose placement has gone from the records is listed
too (`orphan`), so it is seen and cleared rather than kept by a record that no longer asks for it."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUESTS = ROOT / "newworld" / "story" / "quests"
PLACES = ROOT / "newworld" / "places"
SOURCES = ROOT / "newworld" / "sources"
EXPLORER = ROOT / "tools" / "newworld" / "story_explorer.json"
FILE = "quests.jsonl"
KIND_WORD = {"person": "person", "door": "door", "thing": "thing", "container": "container", "marker": "marker"}


def spot_id(quest: str, ref: str) -> str:
    return f"{quest}/{ref}"


def hash_id(code: str) -> str:
    """The story explorer's id of a quest in its address (story_explorer_page.html hashId)."""
    return re.sub(r"[^a-z0-9]+", "-", str(code).lower())


def explorer_url(path: Path = EXPLORER) -> str | None:
    try:
        return json.loads(path.read_text()).get("url")
    except (OSError, ValueError):
        return None


def link(url: str | None, code: str, stage=None) -> str | None:
    """The explorer's address of a quest, or of one stage of it (`#q-<quest>/s-<stage>`)."""
    if not url:
        return None
    return f"{url}#q-{hash_id(code)}" + (f"/s-{stage}" if stage is not None else "")


def _one(s) -> str:
    return " ".join(str(s or "").split())


def _short(s, n: int = 140) -> str:
    s = _one(s)
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def records(quests: Path = QUESTS) -> list[dict]:
    out = []
    for p in sorted(quests.glob("*/*.yaml")):
        q = _parsed(p.read_bytes())
        if isinstance(q, dict) and q.get("id"):
            out.append(q)
    if quests == QUESTS:    # the proving ground's stations place their things as quests do (docs/design/block-test.md)
        from tools.questform.provingground import stations
        out += stations.records()
    return out


_YAML: dict = {}
YAML_CACHE = Path(__file__).resolve().parents[2] / "out" / "places" / "cache" / "yaml"


def _parsed(b: bytes):
    """A record file's YAML, parsed once for each content (in this run, and on disk across runs): every place check
    reads every quest record, and the YAML reader is slow. A fresh copy each time, so no caller shares another's."""
    import copy
    import hashlib
    import os
    import pickle
    import yaml
    k = hashlib.sha256(b).hexdigest()
    if k not in _YAML:
        f = YAML_CACHE / f"{yaml.__version__}" / k[:2] / f"{k}.pkl"
        try:
            _YAML[k] = pickle.loads(f.read_bytes())
        except (OSError, pickle.UnpicklingError, EOFError, ValueError):
            _YAML[k] = yaml.safe_load(b.decode("utf-8")) or {}
            try:
                f.parent.mkdir(parents=True, exist_ok=True)
                tmp = f.with_suffix(f".{os.getpid()}.tmp")
                tmp.write_bytes(pickle.dumps(_YAML[k]))
                os.replace(tmp, f)
            except OSError:
                pass
    return copy.deepcopy(_YAML[k])


def switches(recs: list[dict]) -> dict[str, list[dict]]:
    """ref -> every switch of it in the records: {on: bool, quest, code, stage | None, ending | None, when}."""
    out: dict[str, list[dict]] = {}

    def walk(o, q, stage, ending):
        if isinstance(o, dict):
            for k in ("enableRef", "disableRef"):
                if isinstance(o.get(k), str):
                    out.setdefault(o[k], []).append({"on": k == "enableRef", "quest": q["id"], "code": q.get("code"),
                                                     "stage": stage, "ending": ending})
            for v in o.values():
                walk(v, q, stage, ending)
        elif isinstance(o, list):
            for v in o:
                walk(v, q, stage, ending)
    for q in recs:
        for s in q.get("stages") or []:
            walk(s, q, s.get("id"), None)
        for e in q.get("endings") or []:
            walk(e, q, None, e)
    return out


def _stage(q: dict, sid) -> dict:
    return next((s for s in q.get("stages") or [] if str(s.get("id")) == str(sid)), {})


def _when_words(sw: dict, by_id: dict[str, dict]) -> str:
    q = by_id.get(sw["quest"]) or {}
    name = f"{q.get('code')} {_one(q.get('title'))}"
    if sw["stage"] is not None:
        j = _short(_stage(q, sw["stage"]).get("journalText"), 110)
        return f"when {name} reaches stage {sw['stage']}" + (f" (“{j}”)" if j else "")
    return f"at an ending of {name}: {_short((sw['ending'] or {}).get('when'), 110)}"


def _rooms(place_dir: Path) -> dict[str, str]:
    """A room's name (lower case) -> its space id."""
    out = {}
    for sj in sorted((place_dir / "spaces").glob("*/space.json")) if (place_dir / "spaces").exists() else []:
        try:
            s = json.loads(sj.read_text())
        except ValueError:
            continue
        if s.get("name"):
            out[str(s["name"]).lower()] = sj.parent.name
    return out


def _cast(place_id: str, sources: Path) -> dict[str, dict]:
    """ref -> the place's people source row cast as it (a quest's person who is the place's person)."""
    p = sources / "people" / f"{place_id}.json"
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {r["cast"]: r for r in doc.get("people") or [] if isinstance(r, dict) and r.get("cast")}


def _person_spot(place_dir: Path, pid) -> dict | None:
    """Where the place's own person cast as a quest's person stands: their work spot in people.jsonl (moved with
    the People tool, not in quests.jsonl), marked `by: people`."""
    pf = Path(place_dir) / "people.jsonl"
    if not pf.exists():
        return None
    row = next((json.loads(ln) for ln in pf.read_text(encoding="utf-8").splitlines()
                if ln.strip() and json.loads(ln).get("id") == pid), None)
    at = (row or {}).get("work") or (row or {}).get("bed") or {}
    pos, space = at.get("pos"), at.get("space", "exterior")
    if not pos and at.get("ref"):
        for ln in (Path(place_dir) / "spaces" / space / "refs.jsonl").read_text(encoding="utf-8").splitlines() \
                if (Path(place_dir) / "spaces" / space / "refs.jsonl").exists() else []:
            r = json.loads(ln)
            if r.get("id") == at["ref"]:
                pos = r.get("pos")
                break
    return {"space": space, "pos": pos, "by": "people", "person": pid} if pos and len(pos) >= 2 else None


def read(place_dir: Path) -> list[dict]:
    p = Path(place_dir) / FILE
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _catalogue_rows(path: Path | None, bases) -> dict:
    """The asset catalogue's rows of these bases by the key each was asked by, its spelling's case aside ({} when this
    machine has none): these alone are read, for the whole catalogue parsed is 0.3 GB and three seconds of each page."""
    from tools.places import draft_bundle as D
    from tools.places.draft import io
    from tools.places.own_bases import own_rows
    try:
        p = Path(path or os.environ.get("PLACES_CATALOGUE") or D.CATALOGUE)
        if not p.exists():
            return {}
        own = {b["key"]: b for b in own_rows()}
        known = [*io._catalogue_index(p), *own]
        said = {b.lower(): [] for b in bases if isinstance(b, str)}
        for k in known:
            if (at := said.get(k.lower())) is not None:
                at.append(k)
        key = {}
        for b in bases:
            if isinstance(b, str):
                # a plugin spelled in lower case beside its true name is the same base (draft_bundle.one_spelling)
                true = [k for k in said[b.lower()] if k.split(":")[0] != k.split(":")[0].lower()] or said[b.lower()]
                key[b] = b if b in true or not true else true[0]
        got = io.catalogue_bases(set(key.values()), p)
        return {b: own.get(k) or got[k] for b, k in key.items() if k in own or k in got}
    except (OSError, ValueError, KeyError):
        return {}


def _catalogue_key(key: str | None) -> str | None:
    """A record's form key (`0BB951:Skyrim.esm`) as the catalogue keys it (`Skyrim.esm:0BB951`)."""
    m = re.fullmatch(r"([0-9A-Fa-f]{6}):(.+)", key or "")
    return f"{m.group(2)}:{m.group(1).upper()}" if m else key


MARKER_BASE = "Skyrim.esm:000034"   # XMarkerHeading: what a marker with no base of its own is drawn as


def model_of(base, rows: dict, kind: str | None = None) -> str | None:
    """The model path of a placement's base, or None. A base that is a catalogue key (`Skyrim.esm:0CE0AE`) resolves to
    its row's model; a base named in words (`a wooden ship door of Black Marsh.esm`, `to choose: ...`) does not."""
    if isinstance(base, dict):
        base = base.get("id")
    if not isinstance(base, str) or not base:
        base = MARKER_BASE if kind == "marker" else None
    if not base:
        return None
    row = rows.get(base) or next((r for k, r in rows.items() if k.lower() == base.lower()), None)
    if row is None and re.search(r"\b(note|letter)\b", base.replace(".", " ").replace("-", " ")):
        row = rows.get(NOTE_LOOK)   # a written thing of our own (its id is its ref) looks like Skyrim's note
    return (row or {}).get("model") or None


NOTE_LOOK = "Skyrim.esm:015421"   # HighPolyNote04


def payload(place_id: str, places: Path = PLACES, quests: Path = QUESTS, sources: Path = SOURCES,
            url: str | None = None, catalogue: Path | None = None) -> dict:
    """{items: [...], spots: [quests.jsonl rows], explorer}: every quest thing at the place (see the module's words)."""
    url = url if url is not None else explorer_url()
    place_dir = places / place_id
    recs = records(quests)
    by_id = {q["id"]: q for q in recs}
    sw = switches(recs)
    ref_base = {r["ref"]: r["base"] for q in recs for r in q.get("placements") or [] if r.get("ref") and r.get("base")}   # a ref placed again takes its base
    from tools.places import variant
    rec = variant.record_id(place_id)   # a variant's quests are its place's
    rooms, cast = _rooms(place_dir), _cast(rec, sources)
    spots = read(place_dir)

    def base_of(r):       # a thing picked from a plant stands as the plant (the quest builder's copy of it)
        return _catalogue_key(r.get("picked")) or r.get("base") or ref_base.get(r["ref"])
    here = [r for q in recs for r in q.get("placements") or [] if r.get("ref") and isinstance(r.get("anchor"), dict) and r["anchor"].get("place") == rec]
    rows = _catalogue_rows(catalogue, {MARKER_BASE, NOTE_LOOK} | {b.get("id") if isinstance(b, dict) else b for b in map(base_of, here)})
    have = {r["id"]: r for r in spots}
    items, seen = [], set()
    for q in recs:
        start = q.get("start") if q.get("start") is not None else ((q.get("stages") or [{}])[0].get("id"))
        for r in q.get("placements") or []:
            a = r.get("anchor") if isinstance(r.get("anchor"), dict) else {}
            if a.get("place") != rec or not r.get("ref"):
                continue
            sid = spot_id(q["id"], r["ref"])
            seen.add(sid)
            ons = [s for s in sw.get(r["ref"], []) if s["on"]]
            offs = [s for s in sw.get(r["ref"], []) if not s["on"]]
            if r.get("enabled", True):
                appears = {"words": f"In the world from the start of the game; {q.get('code')} uses it from stage {start}.",
                           "stage": start, "quest": q["id"], "code": q.get("code")}
            elif ons:
                first = ons[0]
                appears = {"words": f"Appears {_when_words(first, by_id)}.", "stage": first["stage"],
                           "quest": first["quest"], "code": first["code"]}
            else:
                appears = {"words": "Starts switched off, and no quest switches it on yet.", "stage": None,
                           "quest": q["id"], "code": q.get("code")}
            gone = [{"words": f"Goes {_when_words(s, by_id)}.", "stage": s["stage"], "quest": s["quest"], "code": s["code"],
                     "url": link(url, s["code"], s["stage"])} for s in offs]
            room = a.get("room")
            person = cast.get(r["ref"])
            name, role, stages = plain(q, r)
            items.append({
                "id": sid, "quest": q["id"], "code": q.get("code"), "title": _one(q.get("title")), "ref": r["ref"],
                "kind": r.get("kind"), "kind_word": KIND_WORD.get(r.get("kind"), r.get("kind")),
                "name": name, "role": role, "stages": stages,
                "about": about(name, r, q, a, role, stages),
                "base": (r.get("base") or {}).get("id") if isinstance(r.get("base"), dict) else r.get("base"),
                "model": model_of(base_of(r), rows, r.get("kind")) if r.get("kind") in ("thing", "container", "door", "marker") else None,
                "need": _one(a.get("need")), "room": room, "space": rooms.get(str(room).lower(), "exterior") if room else "exterior",
                "rule": a.get("rule"), "hostile": bool(r.get("hostile")), "enabled": bool(r.get("enabled", True)),
                "lock": r.get("lock"),
                "appears": appears | {"url": link(url, appears["code"], appears["stage"])}, "gone": gone,
                "quest_url": link(url, q.get("code")),
                "place_person": {"id": person.get("id"), "name": person.get("name")} if person else None,
                "spot": have.get(sid) or (_person_spot(place_dir, person.get("id")) if person else None)})
    for r in spots:
        if r["id"] not in seen:
            items.append({"id": r["id"], "quest": r.get("quest"), "ref": r.get("ref"), "name": _words(r.get("ref")), "orphan": True,
                          "spot": r, "appears": {"words": "No quest record places this here any more: clear its spot."},
                          "gone": [], "space": r.get("space", "exterior"), "kind": "thing", "kind_word": "thing", "model": None})
    return {"place_id": place_id, "explorer": url, "items": items, "spots": spots}


def _words(ref: str) -> str:
    """A ref's last part as words, for a thing the record names nowhere: thing.mn.sap-jar -> "Sap jar"."""
    w = str(ref).rsplit(".", 1)[-1].replace("-", " ").strip()
    return (w[:1].upper() + w[1:]) if w else str(ref)


def plain(q: dict, r: dict) -> tuple[str, str | None, list[dict]]:
    """(plain name, role, [{stage, text}]) of one placement of a quest record: its own name, else the name the record's
    things or cast give its ref, else its ref's last part in words (never the id alone); the cast's role; and each
    stage whose objective targets it."""
    ref = r.get("ref")
    thing = next((t for t in q.get("things") or [] if isinstance(t, dict) and t.get("id") == ref), {})
    who = next((c for c in q.get("cast") or [] if isinstance(c, dict) and ref in (c.get("id"), c.get("ref"))), {})
    persona = who.get("persona") if isinstance(who.get("persona"), dict) else {}
    name = r.get("name") or r.get("placeName") or thing.get("name") or who.get("name") or persona.get("name") or _words(ref)
    stages = []
    for st in q.get("stages") or []:
        for o in st.get("objectives") or [] if isinstance(st, dict) else []:
            if isinstance(o, dict) and o.get("target") == ref:
                stages.append({"stage": st.get("id"), "text": _one(o.get("objectiveText") or o.get("text") or "")})
    return str(name), _one(persona.get("role")) or None, stages


def about(name: str, r: dict, q: dict, anchor: dict, role: str | None, stages: list[dict]) -> str:
    """One plain sentence of what a quest thing is and what it is for: "Unbound Sap-Taker (hostile), MN03 The First
    Dream: at the reed hide ...; the player meets it at stage 20: ...". Never an id alone."""
    head = name + (" (hostile)" if r.get("hostile") else "")
    parts = [role if role and role.lower() != name.lower() else "", _one(anchor.get("need"))]
    what = "; ".join(p for p in parts if p)
    s = f"{head}, {q.get('code')} {_one(q.get('title'))}" + (f": {what}" if what else "")
    if stages:
        first = stages[0]
        s += f"; used at stage {first['stage']}" + (f": {first['text']}" if first["text"] else "")
    return s


def check(place_id: str, places: Path = PLACES, quests: Path = QUESTS) -> list[str]:
    """Problems with the place's quest spots: a row no record asks for, a row in a space the place lacks."""
    d = payload(place_id, places, quests, url="")
    spaces = {"exterior"} | {p.name for p in (places / place_id / "spaces").glob("*")}
    out = []
    for it in d["items"]:
        s = it.get("spot")
        if it.get("orphan"):
            out.append(f"{it['id']}: a spot no quest record asks for")
        elif s and s.get("space") not in spaces:
            out.append(f"{it['id']}: its spot is in {s.get('space')}, a space {place_id} does not have")
    return out
