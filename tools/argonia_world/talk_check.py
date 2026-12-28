"""Talk read-back (docs/archive/talk.md): out/Argonia.esp against the talk tables, after `plugin.sh check` built it.

For every talker with written lines: each of their topics has one INFO gated GetIsReference to their placed ref (and
no other topic is), the two greetings gated on GetRelationshipRank with the player (< 1 a stranger, >= 1 a friend,
Skyrim's own Hello way); a talker whose name differs from the placed base's (`known_as`) has their ref overridden to a
base of our own carrying that name, templated on the old base; and the vendors we restock show their chest's stock.

Without the ESP (`--lines-only` runs these alone), the recipe's rules (docs/archive/4a-talk-to-everyone.md, recipe v2):
lines: every reply names only what its speaker's facts back; at most WARM_MAX warm address terms a person, none in
the stranger greeting; both greetings written. facts: a directions fact is a talk_route route; a lore-only fact makes
no physical claim the loaded world does not show (or contradicts); places carry the names the player sees. names
(35-cast.md section 54, 86-never-reuse-names.md): at most a third Verb-the-Noun names a settlement, an image once a
settlement, nothing from the never-reuse list, no canon name unless BM&V's base carries it, nothing Nordic.

    python3 -m tools.argonia_world.talk_check [--esp out/Argonia.esp] [--lines-only] [--settlement bmv.lilmoth ...]
"""
from __future__ import annotations

import argparse
import dataclasses
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

from tools.argonia_world import db, esm, owing

GET_IS_REFERENCE = 136
GET_STAGE = 58
QUEST_SOURCE = re.compile(r"^quest (ARG_\w+) stages? (\d+)(?:-(\d+))?;")    # 'stages A-B': heard while the quest runs
GET_RELATIONSHIP_RANK = 403     # Skyrim.esm's Hello INFOs: 148 gate on it with the player (>= 1 friend: 37 of them)
GREET = {"talk.greet-stranger": 4, "talk.greet-friend": 3}     # topic -> compare operator (< 1, >= 1)
WARM_MAX = 2
WARM = re.compile(r"(?i)\b(?:my (?:good |dear |old )?(?:friend|brother|sister|cousin)|friend|brother|sister|"
                  r"dear one|dearest|egg-kin|clutch-?mate)\b")

# Skyrim ingredient names a reply may say only when its speaker's own facts name them (owner ruling 2026-11-08: a
# plant stays only where BM&V places it, and a reply states only what its speaker's facts back).
INGREDIENTS = ("amanita", "parasol moss", "nightshade", "deathbell", "jazbay", "gleamblossom", "lavender", "juniper",
               "nirnroot", "lichen", "creep cluster", "glowing mushroom", "fungal pod", "mountain flower", "leek",
               "gourd", "thistle", "canis root", "frost mirriam", "snowberr")
_NAME = re.compile(r"(?<![.!?…] )(?<!^)\b[A-Z][A-Za-z]+(?:-[A-Za-z]+)*")
_SIDE = re.compile(r"\b(?:north|south|east|west)(?:-(?:north|south|east|west))* (?:side|edge|end)\b")


def unbacked(text: str, backing: str) -> list[str]:
    """What a reply names that its speaker's rows do not: a mid-sentence capitalised name, a Skyrim ingredient or a
    'south side'-style place, absent from `backing` (the speaker's facts and own row, as one string)."""
    back = backing.lower()
    out = [m.group(0) for m in _NAME.finditer(text) if m.group(0).lower() not in back]
    out += [i for i in INGREDIENTS if i in text.lower() and i not in back]
    out += [m.group(0) for m in _SIDE.finditer(text.lower()) if m.group(0) not in back]
    return out


def check_lines(w) -> int:
    """Every written reply's names, ingredients and sides against its speaker's facts and row; returns the count of
    problems. Directions replies are checked by the reviewing agent against the world, never here."""
    facts = {f.id: f.claim for f in w.rows("talk_fact")}
    bad = 0
    for t in w.rows("talker"):
        own = " ".join(facts[f.strip()] for tt in w.rows("talker_topic", talker=t.id)
                       for f in tt.facts.split(",") if f.strip() in facts)
        backing = own + " " + " ".join(str(v) for v in dataclasses.astuple(t))
        for ln in w.rows("talk_line", talker=t.id):
            miss = unbacked(ln.text, backing)
            if miss:
                bad += 1
                print(f"UNBACKED {t.id} {ln.topic} #{ln.ord}: {sorted(set(miss))}")
        lines = w.rows("talk_line", talker=t.id)
        if lines:
            warm = [(ln.topic, m.group(0)) for ln in lines for m in WARM.finditer(ln.text)]
            if len(warm) > WARM_MAX or any(tp == "talk.greet-stranger" for tp, _ in warm):
                bad += 1
                print(f"WARM {t.id} {t.known_as}: {len(warm)} warm address terms (max {WARM_MAX}, none to a "
                      f"stranger): {warm}")
            missing = set(GREET) - {ln.topic for ln in lines}
            if missing:
                bad += 1
                print(f"GREETING {t.id} {t.known_as}: no {sorted(missing)}")
    print(f"talk_check lines: {bad} problems (unbacked, warm address, greetings)")
    return bad


# --- facts: BM&V's world, not the lore's ----------------------------------------------------------------------------

# A physical thing a lore line may claim (a pattern over the claim), and the landmark kinds (talk_route) that show
# it in the loaded world; an empty set: nothing the census classes shows it, so a claim of it needs a cited ref.
PHYSICAL = {"ships?": {"ship", "wreck"}, "lighters?": {"boat", "rowboat"}, "boats?": {"boat", "rowboat", "ship"},
            "docks?": {"dock"}, "piers?": {"dock"}, "bridges?": {"bridge"}, "towers?": {"tower", "lighthouse"},
            "monument": {"statue"}, "statues?": {"statue"}, "xanmeer": {"ruin"}, "ruins?": {"ruin"},
            "mangroves?": {"bigtree"}, "hist (?:is|stands|grows|tree)|'s hist": {"hist"}, "stilts?": set(),
            "rice": set(), "padd(?:y|ies)": set(), "drakes?": set(), "crocodiles?": set(), "walls?": set(),
            "flotilla": {"boat", "rowboat"}}
# a negation a few words before the thing: "large ships cannot dock", "no lighters"
NEGATED = r"(?i)\b(?:no|not|cannot|can't|never|nor)\W+(?:\w+\W+){{0,3}}?(?:{w})\b"
FORM_KEY = re.compile(r"\b[0-9A-F]{6}\b")


def check_facts(w, settlements: list[str]) -> int:
    """Each fact of the settlements against the loaded world: routed directions, no lore-only physical claim the
    world does not show or contradicts, places by the names the player sees."""
    from tools.argonia_world import talk_route as tr
    names = tr.renames(w)
    W = tr.World(names=names)
    box = {}
    for t in w.rows("bmv_talker"):
        if t.settlement in settlements:
            b = box.setdefault(t.settlement, [t.x, t.y, t.x, t.y])
            b[:] = [min(b[0], t.x), min(b[1], t.y), max(b[2], t.x), max(b[3], t.y)]
    near = {s: [r for r in W.refs if r["lm"] and b[0] - 8192 <= r["x"] <= b[2] + 8192
                and b[1] - 8192 <= r["y"] <= b[3] + 8192] for s, b in box.items()}
    bad = 0
    for f in w.rows("talk_fact"):
        if f.settlement not in settlements:
            continue
        why = []
        if f.topic == "talk.directions" and not f.source.startswith("talk_route:"):
            why.append("directions not a talk_route route")
        elif f.topic == "talk.directions":
            why += [f"directions {p}" for p in tr.leg_problems(f.source, W)]
        if not FORM_KEY.search(f.source):
            low = f.claim.lower()
            for word, kinds in PHYSICAL.items():
                if not re.search(rf"\b(?:{word})\b", low):
                    continue
                seen = [r["key"] for r in near.get(f.settlement, []) if r["lm"][0] in kinds]
                if seen and re.search(NEGATED.format(w=word), f.claim):
                    why.append(f"contradicted: claims no '{word}', the world places {len(seen)} ({seen[0]})")
                elif seen:
                    why.append(f"lore-only physical claim '{word}': cite the ref that shows it ({seen[0]})")
                else:
                    why.append(f"lore-only physical claim '{word}' the world does not show")
        for old, new in names.items():
            if re.search(rf"\b{re.escape(old)}\b", f.claim):
                why.append(f"'{old}' is '{new}' to the player")
        if why:
            bad += 1
            print(f"FACT {f.id}: {'; '.join(why)}\n     {f.claim}")
    print(f"talk_check facts: {bad} problems")
    return bad


# --- names: 35-cast.md section 54 and 86-never-reuse-names.md ---------------------------------------------------------

IMAGES = {"water": r"water|shallow|rain|tide|river|pool|flood|wave|wade|swim|minnow|channel|current|stream",
          "reed": r"reed", "root": r"root", "stone": r"stone|rock|pebble", "shadow": r"shadow|shade|dark|night|lantern",
          "sky": r"cloud|sky|star|moon|sun", "boat": r"boat|oar|sail|hull", "blade": r"edge|blade|knife|sword",
          "eye": r"eye|sees|looks|watch|stare|peek", "hand": r"hand|lift|carr|fold|plait|weav"}
VERB_NOUN = re.compile(r"^[A-Z][a-z]+s-(?:[A-Z][a-z]+-)*[A-Z]?[a-z]+$")
NORDIC = re.compile(r"(?i)(son|sen|dottir)$|bj[oö]rn|ulf|grim|thor|sven|gunn|hild|stein|frey|sigur|ragn|vald|"
                    r"hroth|jarl|skald")
# Canon Argonians of the games (a nobody does not carry them); the lore files' hyphenated names are added.
CANON = {"deep-in-his-cups", "only-he-stands-there", "derkeethus", "nesh-deeka", "heita-meen", "na-kesh",
         "tsono-xuhil", "keshu", "nurwul", "nuetepa", "brand-shei", "shahvee", "scouts-many-marshes", "talen-jei",
         "keerava", "madesi", "wujeeta", "stands-in-shallows", "neetrenaza", "gulum-ei", "teeba-ei", "hides-his-heart",
         "hides-his-eyes", "veezara", "mere-glim", "dar-ma", "huleeya", "im-kilaya", "beem-ja", "xukas",
         "listens-by-smell", "lights-in-shadow", "drinks-ale"}


def never_reuse() -> set[str]:
    text = (db.REPO / "story/design/quests/86-never-reuse-names.md").read_text()
    out = set()
    for head in ("**Places:**", "**NPCs:**"):
        line = next((ln for ln in text.splitlines() if ln.startswith(head)), "")
        out |= {n.strip(" .").lower() for n in line[len(head):].split(",") if n.strip()}
    return out


def lore_names() -> set[str]:
    """Every hyphenated proper name the canon lore files carry (persons and places): not a nobody's name."""
    out = set()
    for p in (db.REPO / "story/lore").rglob("*.md"):
        if "extrapolation" not in p.parts:
            out |= {m.lower() for m in re.findall(r"\b[A-Z][a-z]+(?:-[A-Z][a-z]+){1,4}\b", p.read_text())}
    return out


def check_names(w, settlements: list[str]) -> int:
    banned, canon = never_reuse(), CANON | lore_names()
    bad = 0
    for s in settlements:
        people = [(t, w.get("bmv_talker", t.id)) for t in w.rows("talker")]
        people = [(t, c) for t, c in people if c and c.settlement == s]
        if not people:
            continue
        vn = [t.known_as for t, _ in people if VERB_NOUN.match(t.known_as)]
        if len(vn) * 3 > len(people):
            bad += 1
            print(f"NAMES {s}: {len(vn)} of {len(people)} Verb-the-Noun (max a third, {len(people) // 3}): {vn}")
        seen: dict[str, str] = {}
        for t, c in people:
            name = t.known_as
            own = (c.name or "").lower().replace(" ", "-") == name.lower().replace(" ", "-")
            why = []
            if name.lower() in banned:
                why.append("on the never-reuse list")
            if name.lower() in canon and not own:
                why.append("a canon name, not BM&V's base name")
            if NORDIC.search(name):
                why.append("Nordic element")
            for img, rx in IMAGES.items():
                if re.search(rf"(?i)(^|-)({rx})", name):
                    if img in seen and not own:
                        why.append(f"image '{img}' already in {seen[img]}")
                    seen.setdefault(img, name)
            if why:
                bad += 1
                print(f"NAME {s} {t.id} {name}: {'; '.join(why)}")
    print(f"talk_check names: {bad} problems")
    return bad


def check_place_names(place_id: str) -> int:
    """The names rules (rule 4) over one drafted place of the new world: its people source's names. A place with no
    people of its own (the proving ground) and no talk has nothing to check."""
    from tools.argonia_world.talk_place import Place
    root = Path(__file__).resolve().parents[2]
    if not (root / f"newworld/sources/people/{place_id}.json").exists():
        if (root / "newworld/story/talk" / place_id).is_dir():
            print(f"NAMES {place_id}: talk with no people source (newworld/sources/people/{place_id}.json)")
            return 1
        print(f"talk_check names {place_id}: no people of its own, no talk")
        return 0
    pl = Place(place_id)
    banned, canon = never_reuse(), CANON | lore_names()
    people = [p for p in pl.people if p.get("name")]
    bad = 0
    vn = [p["name"] for p in people if VERB_NOUN.match(p["name"])]
    if len(vn) * 3 > len(people):
        bad += 1
        print(f"NAMES {place_id}: {len(vn)} of {len(people)} Verb-the-Noun (max a third): {vn}")
    seen: dict[str, str] = {}
    for p in people:
        name, why = p["name"], []
        if name.lower() in banned:
            why.append("on the never-reuse list")
        if name.lower() in canon and not p.get("cast"):
            why.append("a canon name")
        if NORDIC.search(name):
            why.append("Nordic element")
        for img, rx in IMAGES.items():
            if re.search(rf"(?i)(^|-)({rx})", name):
                if img in seen:
                    why.append(f"image '{img}' already in {seen[img]}")
                seen.setdefault(img, name)
        if why:
            bad += 1
            print(f"NAME {place_id} {p['id']} {name}: {'; '.join(why)}")
    print(f"talk_check names {place_id}: {bad} problems")
    return bad


KIN_TIES = {"parent-of", "partner-of", "sibling-of", "kin-of"}
NAME_TOPIC = "talk.name:"   # a topic named for a person of the place (Talk.cs NameTopic): its prompt is their name


def always_hostile(place_id: str, root: Path | None = None) -> bool:
    """Whether the records make a place's people always hostile: its danger row's disposition is `hostile`
    (newworld/story/data/db/place_danger.jsonl). They get no dialogue and nothing checks it; a people that turns friendly
    when the player joins a faction is not `hostile` there and keeps its talk for the friendly state."""
    import json as _json
    root = root or Path(__file__).resolve().parents[2]
    f = root / "newworld/story/data/db/place_danger.jsonl"
    for line in (f.read_text().splitlines() if f.exists() else []):
        if line.strip():
            r = _json.loads(line)
            if r.get("place_id") == place_id:
                return r.get("disposition_id") == "hostile"
    return False


def hostile_faults(place_id: str, root: Path | None = None) -> list[str]:
    """In a place the records make always hostile, nobody is spoken to and everyone fights, as in Skyrim's bandit and
    Forsworn camps (a captive is a quest person, not of the place's people): no person of its people serves, greets or
    stands out of a fight (`fights` false), and no talk is checked there (no talk-seen.jsonl, no walk row of talk)."""
    import json as _json
    root = root or Path(__file__).resolve().parents[2]
    pdir = root / "newworld/places" / place_id
    out = []
    pf = pdir / "people.jsonl"
    for line in (pf.read_text().splitlines() if pf.exists() else []):
        if not line.strip():
            continue
        p = _json.loads(line)
        if p.get("services"):
            out.append(f"{p.get('name')} serves the player ({len(p['services'])} services): nobody here is traded with")
        if p.get("greets") or p.get("speaks_first") or p.get("greeting"):
            out.append(f"{p.get('name')} greets the player: nobody here is spoken to")
        if p.get("fights") is False:
            out.append(f"{p.get('name')} does not fight: every member of a hostile camp attacks on sight")
    if (pdir / "talk-seen.jsonl").exists():
        out.append("talk-seen.jsonl records a talk check: nobody here is spoken to, so no talk is checked")
    wf = pdir / "walk-faults.jsonl"
    for line in (wf.read_text().splitlines() if wf.exists() else []):
        if line.strip():
            r = _json.loads(line)
            if r.get("state") in ("open", "reopened", "new") and re.search(r"\b(talk|greet|greeting|speaks?|answers?)\b", r.get("what") or "", re.I):
                out.append(f"walk row {r['id']} checks talk: nobody here is spoken to")
    return out


def check_place_store(place_id: str, root: Path | None = None) -> int:
    """The place's talk store (talk-write loop step 7) against its people: each file is a person of the people source
    with a placed ref (`actor:<id>` in formids.json), each topic is in topics.json, a person who holds news tells it
    (talk.news), and a person tied to someone outside their kin names them somewhere in their lines (a quest's cast excepted: what
    they say of their ties is the quest's)."""
    import json as _json
    root = root or Path(__file__).resolve().parents[2]
    store = root / "newworld/story/talk" / place_id
    if always_hostile(place_id, root):
        lines = sorted(f.name for f in store.glob("*.tsv")) if store.is_dir() else []
        for name in lines:
            print(f"STORE {place_id} {name}: talk for people the records make always hostile (give them none)")
        rest = hostile_faults(place_id, root)
        for p in rest:
            print(f"HOSTILE {place_id}: {p}")
        print(f"talk_check store {place_id}: its people are always hostile: no talk, {len(lines) + len(rest)} problems")
        return len(lines) + len(rest)
    if not store.is_dir():
        print(f"talk_check store {place_id}: no talk yet")
        return 0
    src = root / f"newworld/sources/people/{place_id}.json"
    if not src.exists():
        return 0   # no people of its own: check_place_names says whether talk was written anyway
    people = {p["id"]: p for p in _json.loads(src.read_text())["people"]}
    rows_f = root / "newworld/places" / place_id / "people.jsonl"
    for ln in (rows_f.read_text().splitlines() if rows_f.exists() else []):
        r = _json.loads(ln) if ln.strip() else {}
        if r.get("id") in people:   # the factions the build gives them, which decide who says a shared answer
            people[r["id"]] = {**people[r["id"]], "factions": [f["faction"] for f in r.get("faction_ranks") or []]}
    topics = set(_json.loads((root / "newworld/story/talk/topics.json").read_text()))
    refs = set()
    for f in (root / "newworld/places" / place_id).glob("formids*.json"):
        refs |= set(_json.loads(f.read_text()))
    bad = 0
    for f in sorted(store.glob("*.tsv")):
        pid, why = f.stem, []
        lines = [l.split("\t", 2) for l in f.read_text().splitlines() if l.strip()]   # topic, text, gate
        p = people.get(pid)
        if pid.startswith("_"):  # the shared answer (_place: the town faction) or a pool (_<faction>): no greetings
            alone = refs and "fact:town" not in refs and "fact:guard" in refs   # a place of guards alone: its shared answer is theirs
            fact = ("fact:guard" if alone else "fact:town") if pid == "_place" else "fact:" + pid[1:].replace("household.", "household:", 1)
            why += ["a greeting (greetings are a person's own)" for t, *_ in lines if t.startswith("talk.greet-")]
            if refs and fact not in refs:
                why.append(f"no faction {fact} in formids.json")
        elif p is None:
            why.append("not a person of the people source (the file is named by the person's id)")
        elif refs and f"actor:{pid}" not in refs:
            why.append("no placed ref in formids.json")
        why += [f"topic {t!r} not in topics.json" for t, *_ in lines
                if t not in topics and not (t.startswith(NAME_TOPIC) and t[len(NAME_TOPIC):] in people)]
        if p is not None:
            said = " ".join(x[1] for x in lines if len(x) > 1)
            if any(n.get("aspect") == "news" for n in p.get("notes", [])) and not any(x[0] == "talk.news" for x in lines):
                why.append("holds news but tells none (talk.news)")
            why += owing.talk_faults(p, {x[0] for x in lines}, said) + (owing.row_faults(p) if p.get("owing") else [])
            for r in p.get("relations", []):
                other = people.get(r["to"], {}).get("name")
                if r["kind"] not in KIN_TIES and other and other not in said and not p.get("cast"):
                    why.append(f"never names {other}, whom they are {r['kind']}")
        if why:
            bad += 1
            print(f"STORE {place_id} {pid} ({(p or {}).get('name')}): {'; '.join(why)}")
    from tools.argonia_world.talk_names import hearing_faults
    for m in (says_self(store, people) + standing_topics(place_id, store, root) + hearing_faults(place_id, root)
              + walk_stand_faults(place_id, store, people, root) + long_answers(store) + names_as_saying(store)
              + whereabouts_faults(place_id, store, people, root)):
        bad += 1
        print(f"STORE {place_id} {m}")
    print(f"talk_check store {place_id}: {bad} problems")
    return bad


def pool_members(pid: str, people: dict) -> list[dict]:
    """Who says a shared answer: _place everyone of the place (its town faction and its guards), _guard its guards,
    _household.<id> that household."""
    if pid == "_place":   # Talk.cs: GetInFaction(town) OR GetInFaction(guard), by the factions people.jsonl gives
        return [p for p in people.values() if "factions" not in p
                or any(f.rsplit(".", 1)[-1] in ("town", "guard") for f in p["factions"])]
    if pid == "_guard":
        return [p for p in people.values() if p.get("role") == "guard"]
    if pid.startswith("_household."):
        hid = pid[len("_household."):]
        return [p for p in people.values() if (p.get("household") or {}).get("id") == hid]
    return []


def dealt(store: Path, people: dict) -> dict[str, dict[str, list[tuple[str, str, str]]]]:
    """What each person of the place says to each topic, dealt as the builder deals it (Talk.cs, Talk.Place): their
    own answer first, then each pool they belong to in file-name order (`_guard` before `_household.<id>`), then the
    place's shared answer: {person id: {topic: [(source file, text, gate)]}}, the first source that answers a topic."""
    files = {f.stem: [l.split("\t", 2) for l in f.read_text().splitlines() if l.strip()] for f in sorted(store.glob("*.tsv"))}
    pools = sorted(k for k in files if k.startswith("_") and k != "_place")
    out: dict = {}
    for pid, p in people.items():
        mine: dict = {}
        for src in [pid, *[k for k in pools + ["_place"] if p in pool_members(k, people)]]:
            got: dict = {}
            for t, *rest in files.get(src, []):
                if rest:
                    got.setdefault(t, []).append((src, rest[0], rest[1] if len(rest) > 1 else ""))
            for t, rows in got.items():
                mine.setdefault(t, rows)
        out[pid] = mine
    return out


def sheet(place_id: str, root: Path | None = None) -> str:
    """Each person of a place with what the game deals them, for the off-game review (talk-write loop, step 6): their
    people row (role, trade, household, home, work spot, shift, services) and, per topic, the answer they carry and
    where it comes from (their own, a pool, the place's shared answer)."""
    import json as _json
    root = root or Path(__file__).resolve().parents[2]
    src = {p["id"]: p for p in _json.loads((root / f"newworld/sources/people/{place_id}.json").read_text())["people"]}
    rows = {}
    f = root / f"newworld/places/{place_id}/people.jsonl"
    for line in (f.read_text().splitlines() if f.exists() else []):
        if line.strip():
            r = _json.loads(line)
            rows[r["id"]] = r
    prompts = _json.loads((root / "newworld/story/talk/topics.json").read_text())
    out = [f"# {place_id}: each person's talk as the game deals it (own answer, else their pool's, else the place's)", ""]
    for pid, topics in dealt(root / "newworld/story/talk" / place_id, src).items():
        p, r = src[pid], rows.get(pid, {})
        hh = r.get("household") or p.get("household") or {}
        out += [f"## {p.get('name')} ({pid})",
                f"role {r.get('role') or p.get('role')}; trade {p.get('trade')}; household {hh.get('id')} ({hh.get('relation')}); "
                f"home {r.get('home')}; work {_json.dumps(r.get('work'))}; shift {r.get('shift')}; "
                f"services {[s.get('kind') for s in r.get('services') or []]}"]
        for t in sorted(topics, key=lambda t: (not t.startswith("talk.greet"), t)):
            for src_f, text, gate in topics[t]:
                out.append(f"- [{prompts.get(t, t)}]{' (only if ' + gate + ')' if gate else ''} "
                           f"<{src_f if src_f.startswith('_') else 'own'}> {text}")
        out.append("")
    return "\n".join(out)


def standing_topics(place_id: str, store: Path, root: Path) -> list[str]:
    """The two standing topics a place's data asks for (talk-write rules 11 and 11b): every person of the place whose name a line
    says has a shared answer to their topic (`talk.name:<id>` in `_place.tsv`); once anyone gives a service
    (people.jsonl `services`) the place has a shared Services answer (`talk.services`), and every giver has their own
    Services answer or is told of in the shared one."""
    import json as _json
    from tools.argonia_world import talk_names as TN
    if root != Path(__file__).resolve().parents[2]:
        return []   # a fixture store: the place's data is the repo's
    shared = {}
    f = store / "_place.tsv"
    for line in (f.read_text().splitlines() if f.exists() else []):
        t, _, rest = line.partition("\t")
        shared[t] = shared.get(t, "") + " " + rest.split("\t")[0]
    out = [f"no shared answer to the topic of {TN.names(place_id)[pid]} ({TN.NAME_TOPIC}{pid}), whose name a line says"
           for pid in TN.heard(place_id) if TN.NAME_TOPIC + pid not in shared]
    pj = root / "newworld/places" / place_id / "people.jsonl"
    givers = {r["id"] for r in (_json.loads(x) for x in (pj.read_text().splitlines() if pj.exists() else []) if x.strip())
              if r.get("services")}
    nm = TN.names(place_id)

    def own_services(g: str) -> bool:
        f = store / f"{g}.tsv"
        return f.exists() and any(x.startswith("talk.services\t") for x in f.read_text().splitlines())
    if givers and "talk.services" not in shared:
        out.append("no shared Services answer (talk.services), though people of the place give services")
    out += [f"{nm[g]} gives a service but has no Services answer of their own and is not told of in the shared one"
            for g in sorted(givers) if g in nm and not own_services(g) and not TN.says(shared.get("talk.services", ""), nm[g])]
    return out


def says_self(store: Path, people: dict) -> list[str]:
    """No answer dealt to a person speaks of them by their own name, other than giving it ("I am Weeltul"): a shared
    answer that names one of the people who say it ("Weeltul is at the shrine", said by Weeltul) or their house
    ("go west past Dazhul-Tei's House", said by Dazhul-Tei). Give that person their own answer to the topic, told from
    where they stand (dialogue-write section 4, "A line makes sense said by this person, here, now"; talk-write rule 1)."""
    out = []
    for pid, topics in dealt(store, people).items():
        name = people[pid].get("name") or ""
        if not name:
            continue
        for t, rows in topics.items():
            if t == "talk.self" or t.startswith("talk.greet-") or t == NAME_TOPIC + pid:
                continue    # where a person gives their name
            for src, text, _gate in rows:
                rest = re.sub(rf"\b(?:I am|I'm|my name is|call me)\s+{re.escape(name)}\b", "", text, flags=re.I)
                if re.search(rf"\b{re.escape(name)}\b", rest):
                    out.append(f"{name}: {t} from {src} speaks of {name} by name, said by {name}")
    return out


MAX_RESPONSES = 8   # Talk.cs MaxResponses: no INFO of Skyrim.esm carries more (inspect responsecounts)
PACK = 120          # QuestForm.Pack: sentences are packed into one response up to this many characters
SENTENCE_MAX = 150  # QuestForm.SentenceMax: the most one response shows


def split_sentence(sentence: str) -> list[str]:
    """A sentence over SENTENCE_MAX split at a word boundary (QuestForm.Split): after the last comma, semicolon or
    dash before the limit, else at the last space; a word longer than the limit stays whole."""
    out: list[str] = []
    while len(sentence) > SENTENCE_MAX:
        head = sentence[:SENTENCE_MAX + 1]
        marks = [m.end() for m in re.finditer(r"[,;\u2013\u2014-](?=\s)", head)]
        cut = max(marks) if marks else head.rfind(" ")
        if cut <= 0:
            break
        out.append(sentence[:cut].rstrip())
        sentence = sentence[cut:].lstrip()
    return out + [sentence]


def responses(text: str) -> list[str]:
    """A line as the builder splits it into responses (QuestForm.Pieces)."""
    out: list[str] = []
    for s0 in re.split(r"(?<=[.!?])\s+", text.strip()):
        for s in split_sentence(s0):
            if out and len(out[-1]) + 1 + len(s) <= PACK:
                out[-1] += " " + s
            else:
                out.append(s)
    return out


def long_answers(store: Path) -> list[str]:
    """An answer (one file's rows of a topic and gate) the builder would make into more responses than any answer of
    Skyrim's own: such an answer is offered in the game and never said."""
    out = []
    for f in sorted(store.glob("*.tsv")):
        got: dict = {}
        for ln in f.read_text().splitlines():
            c = ln.split("\t")
            if len(c) > 1 and not c[0].startswith("talk.greet-"):
                got.setdefault((c[0], c[2] if len(c) > 2 else ""), []).extend(responses(c[1]))
        out += [f"{f.stem} {t}{' if ' + g if g else ''}: {len(r)} responses, more than {MAX_RESPONSES}: split it into a second topic; never drop a fact a player needs"
                for (t, g), r in got.items() if len(r) > MAX_RESPONSES]
    return out

def names_as_saying(store: Path) -> list[str]:
    """A line of the game's talk that uses "name" as the verb of telling, choosing or pointing out (B27, which fails in
    the game's text): put the sentence another way, whole (dialogue-write, owner-bar "Writing")."""
    import importlib.util
    import yaml as _yaml
    d = Path(__file__).resolve().parents[2] / ".claude/skills/dialogue-write"
    spec = importlib.util.spec_from_file_location("dlint", d / "lint.py")
    lint = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(d))
    spec.loader.exec_module(lint)
    ban = next(b for b in _yaml.safe_load((d / "bans.yaml").read_text()) if b["id"].startswith("B27"))
    out = []
    for f in sorted(store.glob("*.tsv")):
        for ln in f.read_text().splitlines():
            c = ln.split("\t")
            if len(c) > 1:
                out += [f"{f.stem} {c[0]}: names as a verb ({m!r}): put the sentence another way, whole (B27)"
                        for m, _t in lint.matches(ban, c[1])]
    return out


HOURS = {w: i for i, w in enumerate("midnight one two three four five six seven eight nine ten eleven".split())} | {"noon": 12, "midday": 12}
SPAN = re.compile(r"\bfrom\s+(\w+)(?:\s+(?:in the morning|at night|in the evening|in the afternoon|o'clock))?\s+(?:until|till|to)\s+(\w+)", re.I)
PLACED = re.compile(r"\b(?:I|he|she|[A-Z][\w'-]+(?:\s+of\s+the\s+\w+)?)\s+(?:stand|stands|keep watch|am posted|is posted)\s+(?:by|at|beside|outside|before)\b")
TIMED = re.compile(r"\b(?:until|till|from|noon|midday|morning|evening|night|by day|round|patrol|walk|walks)\b", re.I)


def whereabouts_faults(place_id: str, store: Path, people: dict, root: Path) -> list[str]:
    """A person's spoken place and hours come from their day (people.jsonl): a patroller is never placed at one spot
    with no word of when or of his round, and a service giver's own Services hours ("from eight until five") are the
    hours of a work block of their day. Read where the words can be read; the rest is the writer's (dialogue-write,
    "A person's whereabouts are their day's")."""
    import json as _json
    f = root / "newworld/places" / place_id / "people.jsonl"
    rows = {r["id"]: r for r in (_json.loads(x) for x in (f.read_text().splitlines() if f.exists() else []) if x.strip())}
    files = {g.stem: [ln.split("\t") for ln in g.read_text().splitlines() if ln.strip()] for g in store.glob("*.tsv")}
    out = []
    for pid, r in rows.items():
        name = (people.get(pid) or {}).get("name") or ""
        day = r.get("routine") or []
        if any(b.get("kind") == "patrol" for b in day) and name:
            for src, lines in files.items():
                for c in lines:
                    if len(c) < 2 or c[0].startswith("talk.greet-"):
                        continue
                    for sent in re.split(r"(?<=[.!?])\s+", c[1]):
                        m = PLACED.search(sent)
                        if not m or TIMED.search(sent):
                            continue
                        who = m.group(0).split()[0]
                        if (src == pid and who in ("I", "He", "She")) or who == name:
                            out.append(f"{src} {c[0]}: places {name}, who walks a patrol, at one spot with no word of when "
                                       f"or of the round: {sent!r}")
        if r.get("services"):
            spans: list[list[int]] = []   # the day's work, blocks that run on from each other joined
            for b in sorted((b for b in day if b.get("kind") == "work"), key=lambda b: b.get("start", 0)):
                a0, a1 = b.get("start", 0), b.get("start", 0) + b.get("hours", 0)
                if spans and spans[-1][1] == a0:
                    spans[-1][1] = a1
                else:
                    spans.append([a0, a1])
            work = [(a % 12, b % 12) for a, b in spans]
            # a stop's own end ends a span too: a smith sells in the shop 8 to 20 and works the yard forge after,
            # and says he sells until eight (the vendor faction's hours, tools/places/services_match.py)
            ends = {b % 12 for _, b in work} | {(s.get("start", 0) + s.get("hours", 0)) % 12
                                                for s in day if s.get("kind") == "work"}
            for c in files.get(pid, []):
                if len(c) < 2 or c[0] != "talk.services":
                    continue
                for a, b in SPAN.findall(c[1]):
                    if a.lower() in HOURS and b.lower() in HOURS:
                        span = (HOURS[a.lower()] % 12, HOURS[b.lower()] % 12)
                        # the whole day may be said at once (a break left out): its start begins a span, its end ends one
                        if work and not (any(w[0] == span[0] for w in work) and span[1] in ends):
                            out.append(f"{pid} talk.services: says {a} until {b}, which is no work block of their day {work}")
    return out


STAND_ASK = re.compile(r"\bask (?:a|an|another|a third|any) (guard|townsperson|person)\s+'([^']+)'", re.I)


def walk_stand_faults(place_id: str, store: Path, people: dict, root: Path) -> list[str]:
    """Each walk row whose stand asks a kind of speaker a topic ("ask a guard 'Services'", "ask another townsperson
    'Jeshun-Tal'") is one the talk gives: some person of that kind is dealt the topic, as the builder deals it (the
    talk read-back holds the built plugin to the store, speakers and all). A stand the talk cannot meet is a walk that
    fails in the game for a fault of the card, not of the place."""
    f = root / "newworld/places" / place_id / "walk-faults.jsonl"
    if not f.exists():
        return []
    import json as _json
    prompts = {v.lower(): k for k, v in _json.loads((root / "newworld/story/talk/topics.json").read_text()).items()}
    prompts |= {(p.get("name") or "").lower(): NAME_TOPIC + pid for pid, p in people.items() if p.get("name")}
    given = dealt(store, people)
    out = []
    for ln in f.read_text().splitlines():
        if not ln.strip():
            continue
        row = _json.loads(ln)
        for kind, ask in STAND_ASK.findall(row.get("what") or ""):
            topic = prompts.get(ask.lower())
            if topic is None:
                out.append(f"walk {row.get('id')}: its stand asks '{ask}', which is no topic of the place's talk")
                continue
            who = [pid for pid, p in people.items() if kind.lower() == "person" or (p.get("role") == "guard") == (kind.lower() == "guard")]
            if not any(topic in given.get(pid, {}) for pid in who):
                out.append(f"walk {row.get('id')}: its stand asks a {kind.lower()} '{ask}', and no {kind.lower()} of the place is given {topic}")
    return out


def check_rumours(w, pl, recs) -> int:
    """Each quest rumour (a talk.rumours fact whose source is 'quest ARG_X stage N; giver ...'): the quest is in the
    plugin, Start Game Enabled with N its start-up stage; the giver's opening INFO (a topic of the quest's own gated
    GetStage quest == N) exists; each talker citing the fact has an ARG_Talk_Rumours INFO gated to their ref carrying
    every GetStage condition of that opening, so it is offered only while the quest can start; and no talker is one of
    the quest's own people (a forced alias ref)."""
    quests = {r.edid: r for r in recs if r.sig == "QUST"}
    dial = {r.key: r for r in recs if r.sig == "DIAL"}

    def stages(r):  # [(quest key, op, value)] of the INFO's GetStage conditions
        return [(pl.form_key(struct.unpack_from("<I", d, 12)[0]), d[0] >> 5, struct.unpack_from("<f", d, 4)[0])
                for d in r.all("CTDA") if struct.unpack_from("<H", d, 8)[0] == GET_STAGE]

    def refs(r):
        return {pl.form_key(struct.unpack_from("<I", d, 12)[0]) for d in r.all("CTDA")
                if struct.unpack_from("<H", d, 8)[0] == GET_IS_REFERENCE}
    infos = [(dial.get(pl.form_key(r.parents[-1][1])), r) for r in recs if r.sig == "INFO"]
    bad = n = 0
    for f in w.rows("talk_fact"):
        m = QUEST_SOURCE.match(f.source or "") if f.topic == "talk.rumours" else None
        if not m:
            continue
        n += 1
        edid, start = m.group(1), int(m.group(2))
        why = []
        q = quests.get(edid)
        if q is None:
            print(f"RUMOUR {f.id}: {edid} not in the plugin")
            bad += 1
            continue
        flags = struct.unpack_from("<H", q.sub("DNAM"), 0)[0]
        idx = {struct.unpack_from("<H", d, 0)[0]: d[2] for d in q.all("INDX")}
        if m.group(3):  # a running line: stages A and B+1 are the quest's (BC02: the fire 20, the first ending 91)
            hi = int(m.group(3))
            if start not in idx or hi + 1 not in idx:
                why.append(f"stage {start} or {hi + 1} is not one of the quest's")
            gate = {(q.key, 3, float(start)), (q.key, 5, float(hi))}    # GetStage >= A, <= B
            for tt in w.rows("talker_topic", topic="talk.rumours"):
                if f.id not in [x.strip() for x in (tt.facts or "").split(",")]:
                    continue
                mine = [r for d, r in infos if d is not None and d.edid == "ARG_Talk_Rumours" and tt.talker in refs(r)]
                if len(mine) != 1:
                    why.append(f"{tt.talker}: {len(mine)} rumour INFOs")
                elif set(stages(mine[0])) != gate:
                    why.append(f"{tt.talker}: rumour gate {stages(mine[0])} is not {sorted(gate)}")
            print(f"RUMOUR {f.id}: {edid} stages {start}-{hi}" + (f"  PROBLEMS {'; '.join(why)}" if why else "  ok"))
            bad += bool(why)
            continue
        if not flags & 1:
            why.append("quest not Start Game Enabled")
        if start not in idx or not idx[start] & 2:
            why.append(f"stage {start} is not its start-up stage")
        own = [r for d, r in infos if d is not None and d.ref("QNAM") == q.key
               and (q.key, 0, float(start)) in stages(r)]
        if not own:
            why.append(f"no opening line of the quest gated on stage {start}")
        people = {pl.form_key(struct.unpack_from("<I", d, 0)[0]) for d in q.all("ALFR")}
        for tt in w.rows("talker_topic", topic="talk.rumours"):
            if f.id not in [x.strip() for x in (tt.facts or "").split(",")]:
                continue
            if tt.talker in people:
                why.append(f"{tt.talker} is one of the quest's own people")
            mine = [r for d, r in infos if d is not None and d.edid == "ARG_Talk_Rumours" and tt.talker in refs(r)]
            if len(mine) != 1:
                why.append(f"{tt.talker}: {len(mine)} rumour INFOs")
            elif own and not any(set(stages(o)) <= set(stages(mine[0])) for o in own):
                why.append(f"{tt.talker}: rumour gate {stages(mine[0])} lacks the opening's {stages(own[0])}")
        print(f"RUMOUR {f.id}: {edid} from stage {start}" + (f"  PROBLEMS {'; '.join(why)}" if why else "  ok"))
        bad += bool(why)
    print(f"talk_check rumours: {n} quest rumours, {bad} problems")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--esp", default="out/Argonia.esp")
    ap.add_argument("--lines-only", action="store_true", help="only the data checks (lines, facts, names; no ESP)")
    ap.add_argument("--settlement", action="append", help="the settlements whose facts and names are checked "
                    "(default: every settlement with a talker)")
    ap.add_argument("--place", action="append", help="a drafted place of the new world: its people's names")
    ap.add_argument("--sheet", metavar="DIR", help="with --place: write each place's review sheet (what the game deals "
                    "each person) to DIR/<place>.md for the off-game review, and check nothing")
    a = ap.parse_args()
    if a.place and a.sheet:
        Path(a.sheet).mkdir(parents=True, exist_ok=True)
        for p in a.place:
            (Path(a.sheet) / f"{p}.md").write_text(sheet(p))
            print(f"talk_check sheet {p}: {Path(a.sheet) / (p + '.md')}")
        return 0
    if a.place:
        return 1 if sum(check_place_names(p) + check_place_store(p) for p in a.place) else 0
    w = db.open()
    sets = a.settlement or sorted({w.get("bmv_talker", t.id).settlement for t in w.rows("talker")} - {None})
    nlines = check_lines(w) + check_facts(w, sets) + check_names(w, sets)
    if a.lines_only:
        print(f"talk_check: {nlines} problems")
        return 1 if nlines else 0
    pl = esm.Plugin.read(Path(a.esp))
    recs = pl.records()
    by_key = {r.key: r for r in recs}
    seen = Counter(r.key for r in recs)
    # the world (WRLD group label) or interior each record sits in, for the read-back over every world
    world_of = {r.key: next((pl.form_key(lab) for g, lab in r.parents if g == 1), "interior") for r in recs}
    worlds = Counter()
    dial = {r.key: r.edid for r in recs if r.sig == "DIAL"}
    topic_of = {}
    for t in w.rows("talk_topic"):
        topic_of["ARG_Talk_" + "".join(p.capitalize() for p in t.id.split(".")[1].split("-"))] = t.id
    gated = defaultdict(set)
    for r in recs:
        if r.sig != "INFO":
            continue
        edid = dial.get(pl.form_key(r.parents[-1][1]), "")
        if not edid.startswith("ARG_Talk_"):
            continue  # a quest's own topic gated on the same ref (LQ25, LQ30, MQ05) is not talk's
        topic = topic_of.get(edid, edid)
        for d in r.all("CTDA"):
            if struct.unpack_from("<H", d, 8)[0] == GET_RELATIONSHIP_RANK and edid == "ARG_Talk_Hello":
                op, v = d[0] >> 5, struct.unpack_from("<f", d, 4)[0]
                topic = next((g for g, o in GREET.items() if o == op and v == 1.0), f"Hello rank op {op} {v}")
        for d in r.all("CTDA"):
            if struct.unpack_from("<H", d, 8)[0] == GET_IS_REFERENCE:
                gated[pl.form_key(struct.unpack_from("<I", d, 12)[0])].add(topic)
    bad = nlines
    talkers = [t for t in w.rows("talker") if t.status in ("written", "built")]
    for t in talkers:
        c = w.get("bmv_talker", t.id)
        want = {tt.topic for tt in w.rows("talker_topic", talker=t.id)}
        got = gated.get(t.id, set())
        line = f"{t.id:32} {t.known_as:24} topics {len(got)}/{len(want)}"
        if got != want:
            line += f"  MISMATCH missing {sorted(want - got)} extra {sorted(got - want)}"
            bad += 1
        if t.known_as != c.name and not t.known_as.startswith("the "):
            ref = by_key.get(t.id)
            base = by_key.get(ref.ref("NAME")) if ref else None
            if base is None or base.zstr("FULL") != t.known_as or base.ref("TPLT") != c.npc:
                line += f"  NAME WRONG (ref {'overridden' if ref else 'not overridden'}, base {base.edid if base else None})"
                bad += 1
            elif seen[t.id] != 1 or seen[base.key] != 1:
                line += f"  DUPLICATE (ref x{seen[t.id]}, base x{seen[base.key]})"
                bad += 1
            else:
                worlds[world_of[t.id]] += 1
                line += f"  named: ref -> {base.edid} \"{base.zstr('FULL')}\" (template {c.npc})"
        print(line)
    for f in (r for r in recs if r.sig == "FACT" and r.ref("VENC")):
        chest = by_key.get(f.ref("VENC"))
        box = by_key.get(chest.ref("NAME")) if chest else None
        if box is None:
            print(f"{f.edid}: chest not ours"); bad += 1
            continue
        stock = [(pl.form_key(struct.unpack_from("<I", d, 0)[0]), struct.unpack_from("<i", d, 4)[0]) for d in box.all("CNTO")]
        print(f"{f.edid}: chest {chest.edid} -> {box.edid}: " + ", ".join(f"{k} x{n}" for k, n in stock))
    # Reachable on a new game: every talk INFO sits in ARG_Talk, which must be Start Game Enabled and listed in the
    # plugin's SEQ file (SEQ/<plugin>.seq beside it: the quests the engine starts before a new game's first frame; one
    # missing from it has no dialogue until a save is loaded, owner walk 4).
    seq_path = Path(a.esp).parent / "SEQ" / (Path(a.esp).stem + ".seq")
    seq = set(struct.unpack(f"<{seq_path.stat().st_size // 4}I", seq_path.read_bytes())) if seq_path.exists() else set()
    talk = next((r for r in recs if r.sig == "QUST" and r.edid == "ARG_Talk"), None)
    sge = talk is not None and struct.unpack_from("<H", talk.sub("DNAM"), 0)[0] & 1
    in_seq = talk is not None and talk.formid in seq
    ok = sum(1 for t in talkers if gated.get(t.id)) if (sge and in_seq) else 0
    print(f"talk_check: ARG_Talk start-game {bool(sge)}, in {seq_path.name} {in_seq}; talkers reachable on a new game {ok}/{len(talkers)}")
    if ok != len(talkers):
        bad += 1
    bad += check_rumours(w, pl, recs)
    print("talk_check names by world: " + ", ".join(f"{k} {n}" for k, n in sorted(worlds.items())))
    print(f"talk_check: {len(talkers)} talkers, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
