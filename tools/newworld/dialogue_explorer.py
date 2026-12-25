"""The story explorer's Dialogue page: every line a build reads (tools/dialogue_review/store.py), grouped into answers.

    python3 -m tools.newworld.dialogue_explorer build [<out dir>]      the data alone (the explorer's build runs it too)
    python3 -m tools.newworld.dialogue_explorer trial load <sample.md> [--source NAME]
        reads a trial sample (sections `## Lnn. <speaker> | topic <topic> | ...`, a `**(1) Standing:** <row>` and any
        number of `**(k) <label> (... models mw01, mw02):** <text>`) into the trial manifest, matching each standing
        row to its answer; the Morrowind models are kept as ids only.
    python3 -m tools.newworld.dialogue_explorer trial list              the manifest's rows, by answer

An answer is what the player sees after choosing one prompt: the rows of one topic of one speaker, in order (talk:
the rows of a file's topic under one condition; quest lines: one info's lines; a greeting's rows are alternatives
the game picks one of). A scene is overheard talk, its lines in order with each speaker. Journal entries and
objectives belong to their quest's stages.

The trial manifest (`~/.argonia/state/dialogue-trial.jsonl`, ARGONIA_DIALOGUE_TRIAL overrides): one row per trial
text, `{answer, row, status: trial|rewritten, label, text, models, source, at}`; `row` is the store id of the row the
text replaces, or null when the text is the whole answer (rows split by blank lines). It lives off main: the rewrite
trial is iterated on its own branch until the owner says.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import yaml

from tools.places.variant import place_folders

ROOT = Path(__file__).resolve().parents[2]
TRIAL = Path(os.environ.get("ARGONIA_DIALOGUE_TRIAL", Path.home() / ".argonia" / "state" / "dialogue-trial.jsonl"))
UNPLACED = "written-not-placed"
ROLE_WORDS = {"patron", "debtor", "steward", "fetcher", "mother", "gatekeeper", "speaker", "killer", "boss", "envoy", "master"}
GREETS = {"talk.greet-stranger": "Greeting to a stranger", "talk.greet-friend": "Greeting to someone they count a friend"}
SERVICE_ROLES = {"merchant", "apothecary", "spell-trader", "innkeeper", "smith", "boatman", "trainer"}
OFFICE = re.compile(r"\b(elder|naheesh|council|assembly|envoy|tree-minder|root-herald|gang-master|speaks for)\b", re.I)
FIELD_LABEL = {"decided": "What was decided", "told": "What people are told of it", "own": "What a party says of it"}


def store_lines(root: Path) -> list[dict]:
    sys.path.insert(0, str(root))
    from tools.dialogue_review.store import collect
    return collect(root)


def _jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")


def aid(*parts) -> str:
    """An answer's id: stable while its file, topic and condition stand (row numbers are not part of it)."""
    return "a" + hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:12]


class Lines:
    """Line numbers in the store files, for notes: talk rows carry theirs; json and yaml rows are found by text."""

    def __init__(self, root: Path):
        self.root, self.cache, self.used = root, {}, defaultdict(int)

    def find(self, rel: str, text: str, after_key: str = "") -> int | None:
        if rel not in self.cache:
            self.cache[rel] = (self.root / rel).read_text(encoding="utf-8").split("\n")
        ls = self.cache[rel]
        probes = [json.dumps(text, ensure_ascii=False)[1:41], text[:40], text.split(".")[0][:30]]
        start = 0
        if after_key:
            start = next((i for i, x in enumerate(ls) if after_key in x), 0)
        for pr in probes:
            if not pr.strip():
                continue
            for i in range(start, len(ls)):
                if pr in ls[i]:
                    return i + 1
        return None


def row_of(line: dict, lines: Lines, key: str = "") -> dict:
    rid = line["id"]
    if "#" not in rid:
        f, n = rid.rsplit(":", 1)
        return {"id": rid, "text": line["text"], "file": f, "line": int(n)}
    f = rid.split("#")[0]
    return {"id": rid, "text": line["text"], "file": f, "line": lines.find(f, line["text"], key)}


def people_index(root: Path) -> tuple[dict, dict, dict]:
    """person id -> record (db person rows with the place source's household names and services); place id -> name;
    place id -> {name slug: person id}."""
    db = root / "newworld/story/data/db"
    names = {r["id"]: r["name"] for r in _jl(db / "place.jsonl")}
    persons = {}
    for r in _jl(db / "person.jsonl"):
        persons[r["id"]] = {"id": r["id"], "name": r["name"], "place": r["place_id"], "sex": r.get("sex"),
                            "race": (r.get("race_id") or "").replace("Race", ""), "role": r.get("person_role_id"),
                            "trade": r.get("trade"), "household": r.get("household_id"),
                            "hrole": r.get("household_role_id")}
    for p in [d / "people.jsonl" for d in place_folders(root / "newworld/places") if (d / "people.jsonl").exists()]:
        for r in _jl(p):
            if r["id"] in persons and r.get("services"):
                persons[r["id"]]["services"] = True
    by_name = defaultdict(dict)
    for p in persons.values():
        by_name[p["place"]][slug(p["name"])] = p["id"]
    return persons, names, by_name


def quests(root: Path) -> list[dict]:
    out = []
    for p in sorted((root / "newworld/story/quests").glob("*/*.yaml")):
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if d.get("code"):
            out.append({"path": p.relative_to(root).as_posix(), **d})
    return sorted(out, key=lambda q: (q.get("group") != "main", q["code"]))


def cond_words(cond: str, scenes_by_quest: dict, topics: dict) -> str:
    """A talk row's condition in plain words."""
    out = []
    for c in cond.split(","):
        neg = c.startswith("!")
        kind, _, rest = c.lstrip("!").partition(":")
        if kind == "stage":
            q, _, st = rest.rpartition(":")
            sc = scenes_by_quest.get(q)
            if sc:
                out.append(f"{'Before' if neg else 'Once'} the hearing over {sc} {'is' if neg else 'has been'} held")
            else:
                out.append(f"{'Before' if neg else 'Once'} {q} reaches stage {st}")
        elif kind == "faction":
            who = rest.split(".")[-1].replace("-", " ")
            out.append(f"{'To someone outside' if neg else 'To a member of'} the {who}")
        else:
            out.append(c)
    return "; ".join(out)


def build(root: Path = ROOT, trial_path: Path | None = None) -> dict:
    trial_path = TRIAL if trial_path is None else trial_path
    lines = Lines(root)
    collected = store_lines(root)
    persons, place_names, by_name = people_index(root)
    tp = root / "newworld/story/talk/topics.json"
    topics = json.loads(tp.read_text(encoding="utf-8")) if tp.exists() else {}
    qs = quests(root)
    qorder = {q["code"].lower(): i for i, q in enumerate(qs)}

    # scenes, their quest names (ARG_SC_<Place>_<Words>) and the hearing titles
    scene_docs = {}
    for p in sorted((root / "newworld/story/scenes").glob("*.yaml")):
        scene_docs[p.stem] = (p.relative_to(root).as_posix(), yaml.safe_load(p.read_text(encoding="utf-8")) or {})
    scenes_by_quest = {}
    for place, (_, d) in scene_docs.items():
        for sc in d.get("scenes") or []:
            words = "".join(w.capitalize() for w in sc["id"].split("-"))
            title = (sc.get("outcome") or {}).get("topic") or sc["id"].replace("-", " ")
            scenes_by_quest[f"ARG_SC_{''.join(w.capitalize() for w in place.split('-'))}_{words}"] = f"“{title}”"

    speakers: dict[str, dict] = {}

    def speaker(sid: str, **kw) -> dict:
        if sid not in speakers:
            speakers[sid] = {"id": sid, "answers": [], "scenes": [], "quests": [], **kw}
        return speakers[sid]

    def person_speaker(pid: str) -> dict:
        p = persons.get(pid)
        if not p:
            place = pid.split(".")[0]
            return speaker(pid, name=pid, place=place, role="", trade="", group="Others")
        return speaker(pid, name=p["name"], place=p["place"], role=p["role"], trade=p["trade"], sex=p["sex"],
                       race=p["race"], household=p["household"], hrole=p["hrole"], services=p.get("services", False))

    # quest people: npc.<line>.<name> or npc.<code>.find-<name>
    cast = {}
    for q in qs:
        for c in q.get("cast") or []:
            if isinstance(c, dict) and isinstance(c.get("persona"), dict):
                cast.setdefault(c["id"], {**c["persona"], "quest": q["code"]})

    def quest_speaker(nid: str, q: dict) -> dict:
        if nid in persons:
            return person_speaker(nid)
        tail = nid.split(".")[-1].removeprefix("find-")
        pers = cast.get(nid, {})
        homes = [pers.get("home"), q.get("settlement"), *(q.get("anchorPlaces") or [])]
        for h in [h for h in homes if h] + list(by_name):
            if tail in by_name.get(h, {}):
                return person_speaker(by_name[h][tail])
        race = pers.get("race") or ""
        name = ("-" if race in ("", "Argonian") else " ").join(w.capitalize() for w in tail.split("-"))
        home = re.sub(r"\s*\(.*$", "", pers.get("home") or q.get("settlement") or "") or UNPLACED
        return speaker(nid, name=name, place=home, role="",
                       trade=pers.get("role") or "", sex=pers.get("sex"), race=race, questOnly=True)

    answers: dict[str, dict] = {}
    seen_ids: set[str] = set()

    def answer(a_id: str, sp: dict, **kw) -> dict:
        if a_id not in answers:
            answers[a_id] = {"id": a_id, "speaker": sp["id"], "rows": [], **kw}
            sp["answers"].append(a_id)
        return answers[a_id]

    # talk: one answer per (file, topic, condition)
    shared_names = {}
    for p in sorted((root / "newworld/story/talk").glob("*/*.tsv")):
        rel, place = p.relative_to(root).as_posix(), p.parent.name
        stem = p.stem
        if stem == "_place":
            sp = speaker(f"{place}._place", name=f"Anyone in {place_names.get(place, place)}", place=place,
                         shared="place", trade="the answers any townsperson gives", group="shared")
        elif stem == "_guard":
            sp = speaker(f"{place}._guard", name=f"Any guard of {place_names.get(place, place)}", place=place,
                         shared="guard", trade="the answers every guard gives", group="shared")
        elif stem.startswith("_household."):
            hh = stem.removeprefix("_household.")
            sp = speaker(f"{place}.{stem}", place=place, shared="household", household=hh, name="", group="shared",
                         trade="the answers anyone of this household gives")
            shared_names[sp["id"]] = hh
        else:
            sp = person_speaker(stem)
        for n, raw in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            c = raw.split("\t")
            if len(c) < 2 or not c[1].strip():
                continue
            topic, cond = c[0], (c[2] if len(c) > 2 else "")
            if topic in GREETS:
                kind, prompt = "greeting", GREETS[topic]
            elif topic.startswith("talk.name:"):
                who = topic.split(":", 1)[1]
                kind, prompt = "topic", (persons.get(who) or {}).get("name", who)
            else:
                kind, prompt = "topic", topics.get(topic, topic)
            a = answer(aid(rel, topic, cond), sp, topic=topic, kind=kind, prompt=prompt,
                       cond=cond_words(cond, scenes_by_quest, topics) if cond else "", alt=kind == "greeting",
                       store="talk", file=rel)
            a["rows"].append({"id": f"{rel}:{n}", "text": c[1], "file": rel, "line": n})
            seen_ids.add(f"{rel}:{n}")
    for sid, hh in shared_names.items():
        head = sorted((p for p in persons.values() if p["household"] == hh),
                      key=lambda p: (p["hrole"] != "head", p["name"]))
        speakers[sid]["name"] = f"Anyone of {head[0]['name']}'s household" if head else f"Anyone of household {hh}"

    by_id = {x["id"]: x for x in collected}

    # quest lines: one answer per info, the prompt its own row (the player's words)
    q_by_code = {q["code"].lower(): q for q in qs}
    infos = []
    for x in collected:
        if x["store"] == "quest_lines":
            rel, path = x["id"].split("#")
            k = (rel, path.split("/")[1], int(re.search(r"infos\[(\d+)\]", path).group(1)))
            if k not in infos:
                infos.append(k)
    for rel, topic, i in infos:
        q = q_by_code[Path(rel).stem]
        x = by_id.get(f"{rel}#/{topic}/infos[{i}]/prompt")
        body = json.loads((root / rel).read_text(encoding="utf-8"))[topic]
        info = body["infos"][i]
        sp = quest_speaker(body.get("speaker") or "", q)
        qt = next((t for t in q.get("topics") or [] if t.get("id") == topic.split("@")[0]), {})
        st = qt.get("stages") or []
        cond = []
        if info.get("variant") == "fail":
            cond.append("When the attempt falls short")
        if st:
            cond.append(f"Asked at stage {st[0]}" if len(st) == 1 else f"Asked at stages {', '.join(map(str, st))}")
        a = answer(aid(rel, topic, i), sp, topic=topic, kind="greeting" if qt.get("kind") == "greeting" else "topic",
                   prompt=x["text"] if x else "(no prompt: the speaker says this unasked)", cond=" · ".join(cond), alt=False, store="quest_lines", file=rel,
                   quest=q["code"], stages=st, gives=info.get("gives") or [])
        if x:
            a["promptRow"] = row_of(x, lines, f'"{topic}"')
            seen_ids.add(x["id"])
        for j in range(len(info.get("lines") or [])):
            rid = f"{rel}#/{topic}/infos[{i}]/lines[{j}]"
            if rid in by_id:
                a["rows"].append(row_of(by_id[rid], lines, f'"{topic}"'))
                seen_ids.add(rid)
        if q["code"] not in sp["quests"]:
            sp["quests"].append(q["code"])

    # quest lines written for quests that have no record yet: no build reads them; shown as written, not in the game
    written_ids, unbuilt = set(), []
    for p in sorted((root / "story/data/quest_lines").glob("*.json")):
        if p.stem in q_by_code:
            continue
        rel, code = p.relative_to(root).as_posix(), p.stem.upper()
        brief = next(iter(sorted((root / "story/data/dialogue-writer/quest" / p.stem).glob("*-journal.md"))), None)
        m = re.search(rf"{code}\s+(.+)", brief.read_text(encoding="utf-8").split("\n")[0]) if brief else None
        qs_ = {"code": code, "title": m.group(1).strip() if m else code, "settlement": "", "anchorPlaces": [],
               "topics": [], "group": "written", "path": rel}
        unbuilt.append(qs_)
        for topic, body in json.loads(p.read_text(encoding="utf-8")).items():
            if topic.startswith("_") or not isinstance(body, dict):
                continue
            for i, info in enumerate(body.get("infos") or []):
                sid = body.get("speaker") or ""
                fresh = sid not in speakers
                sp = quest_speaker(sid, qs_)
                if fresh and sp.get("questOnly"):
                    tail = sid.split(".")[-1]
                    named = {slug(re.sub(r"^# Dialogue brief: ([^(]+).*", r"\1", b.read_text(encoding="utf-8").split("\n")[0]).strip()): b
                             for b in (root / "story/data/dialogue-writer/quest").glob("*/*.md")}
                    role = bool(ROLE_WORDS & set(tail.split("-")))
                    sp["name"] = (sp["name"] if tail in named else
                                  "The " + tail.replace("-", " ").removesuffix(" camped causeway") if role else
                                  " ".join(w.capitalize() for w in tail.split("-")))
                    sp["trade"] = (f"a person of {code}, written before the quest's record, which will give the name"
                                   if role else f"a person of {code}, written before the quest's record")
                    if tail in named:
                        sp["trade"] = f"a person of {code}, written before the quest's record"
                pr = info.get("prompt")
                a = answer(aid(rel, topic, i), sp, topic=topic, kind="topic",
                           prompt=pr or "(no prompt: the speaker says this unasked)",
                           cond="Written, not yet in the game" + (" · when the attempt falls short" if info.get("variant") == "fail" else ""),
                           alt=False, store="written", file=rel, quest=code, stages=[], gives=info.get("gives") or [])
                if isinstance(pr, str) and pr.strip():
                    rid = f"{rel}#/{topic}/infos[{i}]/prompt"
                    a["promptRow"] = {"id": rid, "text": pr, "file": rel, "line": lines.find(rel, pr, f'"{topic}"')}
                    written_ids.add(rid)
                for j, t in enumerate(info.get("lines") or []):
                    if isinstance(t, str) and t.strip():
                        rid = f"{rel}#/{topic}/infos[{i}]/lines[{j}]"
                        a["rows"].append({"id": rid, "text": t, "file": rel, "line": lines.find(rel, t, f'"{topic}"')})
                        written_ids.add(rid)
                if code not in sp["quests"]:
                    sp["quests"].append(code)

    # scenes
    scenes = []
    for place, (rel, d) in scene_docs.items():
        for sc in d.get("scenes") or []:
            oc = sc.get("outcome") or {}
            who = []
            rows = []
            for k, pair in enumerate(sc.get("lines") or []):
                rid = f"{rel}#{sc['id']}/lines[{k}][1]"
                if rid not in by_id:
                    continue
                sp = person_speaker(pair[0])
                if sp["id"] not in who:
                    who.append(sp["id"])
                r = row_of(by_id[rid], lines, f"id: {sc['id']}")
                rows.append({**r, "speaker": sp["id"], "name": sp["name"]})
                seen_ids.add(rid)
            notes = []
            for f in ("decided", "told", "own"):
                for pre, src in (("", sc), ("outcome/", oc)):
                    rid = f"{rel}#{sc['id']}/{pre}{f}"
                    if rid in by_id:
                        notes.append({**row_of(by_id[rid], lines, f"id: {sc['id']}"), "label": FIELD_LABEL[f]})
                        seen_ids.add(rid)
            kind = sc.get("kind") or "town"
            names = [speakers[s]["name"] for s in who]
            title = (f"The hearing over {oc['topic']}" if kind == "hearing" and oc.get("topic")
                     else "Strangers arrive" if kind == "arrival"
                     else "Talk in the street: " + " and ".join(names[:3]))
            space = sc.get("space")
            where = f"Inside, in {re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', space)}" if space else f"Outdoors in {place_names.get(place, place)}"
            s_id = aid(rel, sc["id"])
            scenes.append({"id": s_id, "key": sc["id"], "place": place, "kind": kind, "title": title, "where": where,
                           "about": oc.get("topic") or "", "speakers": who, "rows": rows, "notes": notes, "file": rel})
            for s in who:
                speakers[s]["scenes"].append(s_id)

    # journal entries and objectives, per quest stage
    jrows = {}
    for x in collected:
        if x["store"] == "quest":
            jrows[x["id"]] = x
    quest_out = []
    for q in unbuilt:
        meet = defaultdict(list)
        for a in answers.values():
            if a.get("quest") == q["code"]:
                meet[a["speaker"]].append(a["id"])
        quest_out.append({"code": q["code"], "title": q["title"], "group": "written", "place": "", "file": q["path"],
                          "steps": [{"stage": "written", "journal": None, "objectives": [],
                                     "meet": [{"speaker": k, "answers": v} for k, v in meet.items()]}],
                          "people": list(meet), "scenes": []})
    for q in qs:
        steps = []
        met = set()
        tops = {t["id"]: t for t in q.get("topics") or []}
        qa = [answers[a] for a in answers if answers[a].get("quest") == q["code"]]
        for i, stg in enumerate(q.get("stages") or []):
            sid = stg.get("id")
            j = jrows.get(f"{q['path']}#stages[{i}]/journalText")
            objs = []
            for k in range(len(stg.get("objectives") or [])):
                o = jrows.get(f"{q['path']}#stages[{i}]/objectives[{k}]/objectiveText")
                if o:
                    objs.append(row_of(o, lines, f"id: {sid}"))
                    seen_ids.add(o["id"])
            if j:
                seen_ids.add(j["id"])
            meet = defaultdict(list)
            for a in qa:
                st = a.get("stages") or []
                first = min(st) if st else None
                if first == sid or (first is None and i == 0):
                    meet[a["speaker"]].append(a["id"])
            meet_l = [{"speaker": s, "answers": v} for s, v in meet.items()]
            met |= set(meet)
            steps.append({"stage": sid, "journal": row_of(j, lines, f"id: {sid}") if j else None,
                          "objectives": objs, "meet": meet_l})
        quest_out.append({"code": q["code"], "title": q.get("title", ""), "group": q.get("group", ""),
                          "place": q.get("settlement", ""), "file": q["path"], "steps": steps,
                          "people": [s for st in steps for s in (m["speaker"] for m in st["meet"])],
                          "scenes": [s["id"] for s in scenes if s["place"] == q.get("settlement")
                                     and s["kind"] in ("hearing", "arrival")]})
        del tops

    # the trial manifest
    trial = _jl(trial_path) if trial_path.exists() else []
    flagged = defaultdict(list)
    for t in trial:
        if t.get("answer") in answers:
            flagged[t["answer"]].append({k: t.get(k) for k in ("row", "status", "label", "text", "models", "source")})
    sc_by = {s["id"]: s for s in scenes}
    st_by = {f"journal:{q['code']}:{st['stage']}": st for q in quest_out for st in q["steps"]}
    for t in trial:
        k = t.get("answer") or ""
        tgt = sc_by.get(k.removeprefix("scene:")) or st_by.get(k)
        if tgt is not None:
            tgt.setdefault("trial", []).append({k2: t.get(k2) for k2 in ("row", "status", "label", "text", "models", "source")})
            tgt["flag"] = "trial"
    for a_id, ts in flagged.items():
        answers[a_id]["trial"] = ts
        answers[a_id]["flag"] = "rewritten" if all(t["status"] == "rewritten" for t in ts) else "trial"

    # every line on the page, against the store, per store
    want = {x["id"] for x in collected}
    missing, extra = want - seen_ids, seen_ids - want
    if missing or extra:
        raise SystemExit(f"dialogue explorer: {len(missing)} store lines not on the page "
                         f"({sorted(missing)[:5]}), {len(extra)} on the page not in the store ({sorted(extra)[:5]})")
    per_store = Counter(x["store"] for x in collected)

    # order each speaker's answers: greetings, then the place's topics, then quests in order
    torder = {t: i for i, t in enumerate(topics)}
    for sp in speakers.values():
        sp["answers"].sort(key=lambda a: (answers[a]["kind"] != "greeting", answers[a].get("quest") is not None,
                                          qorder.get((answers[a].get("quest") or "").lower(), 0),
                                          torder.get(answers[a]["topic"], 999), answers[a]["topic"]))

    # a place's people, grouped
    places = defaultdict(list)
    for sp in speakers.values():
        places[sp["place"]].append(sp["id"])
    place_out = []
    for pl, ids in sorted(places.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        groups = group_place(pl, ids, speakers, persons)
        place_out.append({"id": pl, "name": place_names.get(pl, "People of quests written but not yet in the game" if pl == UNPLACED else pl), "groups": groups,
                          "scenes": [s["id"] for s in scenes if s["place"] == pl]})

    totals = {"store": dict(per_store), "storeAll": len(collected), "page": len(seen_ids), "written": len(written_ids),
              "answers": len(answers), "speakers": len(speakers), "scenes": len(scenes),
              "flagged": len(flagged) + sum(1 for x in [*scenes, *st_by.values()] if x.get("flag"))}
    return {"answers": answers, "speakers": speakers, "scenes": {s["id"]: s for s in scenes}, "quests": quest_out,
            "places": place_out, "totals": totals}


def group_place(pl: str, ids: list[str], speakers: dict, persons: dict) -> list[dict]:
    """The people of a place in groups a visitor meets them by: the place's shared answers, the officials and elders,
    the traders and services, the guards, each household (named by its head), and the people of the quests alone.
    From the people source: person_role_id (guard, merchant and the other service roles), the services a person
    gives, the trade's words for an office, and household_id with its head."""
    G = {"shared": [], "office": [], "trade": [], "guard": [], "quest": []}
    hh = defaultdict(list)
    for s in ids:
        sp = speakers[s]
        if sp.get("shared"):
            G["shared"].append(s)
        elif sp.get("questOnly"):
            G["quest"].append(s)
        elif sp.get("role") == "guard":
            G["guard"].append(s)
        elif OFFICE.search(sp.get("trade") or ""):
            G["office"].append(s)
        elif sp.get("role") in SERVICE_ROLES or sp.get("services"):
            G["trade"].append(s)
        else:
            hh[sp.get("household") or "none"].append(s)
    name = lambda s: speakers[s]["name"]   # noqa: E731
    out = [
        ("Answers anyone here gives", "The shared answers of the place, its guards and its households.", G["shared"]),
        ("Officials and elders", "People whose trade is an office: elders, the assembly, the council, tree-minders.", G["office"]),
        ("Traders and services", "People who sell, train, heal, ferry or let a room.", G["trade"]),
        ("Guards", "The levy and the watch.", G["guard"]),
    ]
    res = [{"title": t, "why": w, "speakers": sorted(v, key=name)} for t, w, v in out if v]
    for h, v in sorted(hh.items(), key=lambda kv: min(name(s) for s in kv[1])):
        heads = [s for s in v if speakers[s].get("hrole") == "head"] or sorted(v, key=name)
        res.append({"title": f"{name(heads[0])}'s household" if h != "none" else "Others",
                    "why": "", "speakers": sorted(v, key=lambda s: (s not in heads, name(s)))})
    if G["quest"]:
        res.append({"title": "People of the quests", "why": "People the quests bring here.", "speakers": sorted(G["quest"], key=name)})
    return res


def write(data: dict, out: Path, version: str) -> dict:
    """data/dialogue/: index.json (the speakers, places, quests, scenes' titles and the flagged answers), one file per
    place (its speakers' answers and its scenes) and one per quest (its stages and the answers it gives)."""
    d = out / "data" / "dialogue"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    A, S, SC = data["answers"], data["speakers"], data["scenes"]

    def sp_meta(s):
        sp = S[s]
        return {k: sp.get(k) for k in ("id", "name", "place", "role", "trade", "sex", "race", "shared", "questOnly",
                                       "household", "quests")} | {"n": len(sp["answers"]), "scenes": sp["scenes"]}
    files = {}
    for pl in data["places"]:
        ids = [s for g in pl["groups"] for s in g["speakers"]]
        body = {"place": pl["id"], "answers": {a: A[a] for s in ids for a in S[s]["answers"]},
                "scenes": {s: SC[s] for s in pl["scenes"]}}
        files[f"place-{slug(pl['id'])}.json"] = body
    for q in data["quests"]:
        ids = sorted({a for st in q["steps"] for m in st["meet"] for a in m["answers"]})
        files[f"quest-{q['code'].lower()}.json"] = {"quest": q, "answers": {a: A[a] for a in ids},
                                                     "scenes": {s: SC[s] for s in q["scenes"]}}
    index = {"version": version, "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
             "totals": data["totals"],
             "speakers": {s: sp_meta(s) for s in S},
             "places": [{"id": p["id"], "name": p["name"], "groups": p["groups"], "scenes": p["scenes"]} for p in data["places"]],
             "quests": [{k: q[k] for k in ("code", "title", "group", "place", "people")} for q in data["quests"]],
             "scenes": {s: {k: v[k] for k in ("id", "place", "kind", "title", "speakers")} for s, v in SC.items()},
             "flagged": [{"answer": a, "who": S[A[a]["speaker"]]["name"], "prompt": A[a]["prompt"], "flag": A[a]["flag"],
                          "href": f"#dl-p-{A[a]['speaker']}/{a}"} for a in A if A[a].get("flag")]
             + [{"answer": s, "who": v["title"], "prompt": "Overheard", "flag": v["flag"], "href": f"#dl-sc-{s}"}
                for s, v in SC.items() if v.get("flag")]
             + [{"answer": f"journal:{q['code']}:{st['stage']}", "who": f"{q['code']} {q['title']}",
                 "prompt": f"Journal, stage {st['stage']}", "flag": st["flag"], "href": f"#dl-q-{q['code'].lower()}/{st['stage']}"}
                for q in data["quests"] for st in q["steps"] if st.get("flag")]}
    files["index.json"] = index
    for body in files.values():
        for a in body.get("answers", {}).values():
            for r in a["rows"]:
                if r.get("file") == a.get("file"):
                    r.pop("file")
    for name, body in files.items():
        (d / name).write_text(json.dumps(body, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return index


# ---- the trial manifest ---------------------------------------------------------------------------------------

SECTION = re.compile(r"^## (L\d+)\.\s*(.*)$", re.M)
ENTRY = re.compile(r"^\*\*\((\d+)\)\s*([^*]*?):\*\*\s*(.*)$")


def parse_sample(text: str) -> list[dict]:
    out = []
    parts = SECTION.split(text)
    for k in range(1, len(parts), 3):
        key, head, body = parts[k], parts[k + 1], parts[k + 2]
        items = []
        lines = body.split("\n")
        for i, ln in enumerate(lines):
            m = ENTRY.match(ln.strip())
            if not m:
                continue
            txt = m.group(3).strip()
            if not txt:
                continue   # a Morrowind model block: its text is never taken, only ids named in a label
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].lstrip().startswith(("- ", "**", "Judgement")):
                txt += "\n\n" + lines[j].strip()
                j += 1
            items.append({"n": int(m.group(1)), "label": m.group(2).strip(), "text": txt})
        out.append({"key": key, "head": head.strip(), "items": items})
    return out


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def match_row(standing: str, data: dict, head: str = "") -> tuple[str, str | None] | None:
    """(answer id, row id) for a standing text: exact, then the closest row (ratio at least 0.85)."""
    want, best = _norm(standing), (0.0, None)
    for a in data["answers"].values():
        for r in a["rows"]:
            t = _norm(r["text"])
            if t == want:
                return a["id"], r["id"]
    for s in data["scenes"].values():
        for r in s["rows"]:
            if _norm(r["text"]) == want:
                return f"scene:{s['id']}", r["id"]
    for q in data["quests"]:
        for st in q["steps"]:
            if st["journal"] and _norm(st["journal"]["text"]) == want:
                return f"journal:{q['code']}:{st['stage']}", st["journal"]["id"]
    for a in data["answers"].values():
        for r in a["rows"]:
            ratio = difflib.SequenceMatcher(None, want, _norm(r["text"])).ratio()
            if ratio > best[0]:
                best = (ratio, (a["id"], r["id"]))
    return best[1] if best[0] >= 0.85 else None


def trial_load(sample: Path, source: str, root: Path = ROOT, path: Path = TRIAL) -> tuple[int, list[str]]:
    data = build(root, trial_path=Path("/nonexistent"))
    rows, missed = _jl(path), []
    keep = [r for r in rows if r.get("source") != source]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    added = 0
    for sec in parse_sample(sample.read_text(encoding="utf-8")):
        stand = next((i for i in sec["items"] if i["label"].lower().startswith("standing")), None)
        if not stand:
            continue
        hit = match_row(stand["text"], data, sec["head"])
        if not hit:
            missed.append(f"{sec['key']} ({sec['head'][:60]})")
            continue
        for it in sec["items"]:
            if it is stand:
                continue
            models = re.findall(r"\bmw\d+\b", it["label"])
            label = re.sub(r",?\s*models?\s+[mw\d,\s]+", "", it["label"]).replace("()", "").strip()
            keep.append({"answer": hit[0], "row": hit[1], "status": "trial", "label": f"{sec['key']}: {label}",
                         "text": it["text"], "models": models, "source": source, "at": now})
            added += 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    return added, missed


def main(argv: list[str]) -> int:
    if argv[:1] == ["build"]:
        out = Path(argv[1]) if len(argv) > 1 else ROOT / "out" / "story-explorer"
        data = build()
        idx = write(data, out, "local")
        print(json.dumps(idx["totals"]))
        return 0
    if argv[:2] == ["trial", "load"] and len(argv) >= 3:
        src = argv[argv.index("--source") + 1] if "--source" in argv else Path(argv[2]).stem
        n, missed = trial_load(Path(argv[2]), src)
        print(f"{n} trial texts from {argv[2]} into {TRIAL}" + (f"; no standing row found for {', '.join(missed)}" if missed else ""))
        return 1 if missed else 0
    if argv[:2] == ["trial", "list"]:
        for r in _jl(TRIAL):
            print(f"{r['answer']}  {r.get('row') or 'whole'}  {r['status']}  {r['label']}  models {','.join(r.get('models') or [])}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
