"""Script finder of close Morrowind lines: `python3 -m tools.dialogue_review.find_close ANSWERS --out DIR`.

Input: a jsonl (or json list / {"answers": [...]}) of answers, each
`{id, race, sex (or speaker "race/sex"), topic, prompt, rows | text, subject, band, speaker_ref}`.
Output under --out (outside the repo): `models01.out.json` ({uNNNN: [group file, row id]}, what `save_models` takes),
`models01.tags.json` (per answer: the rows with score and close/related tag) and
`finds/<speaker>/<group>.txt` in corpus-find's `id | race/sex | band | text` shape. The index lives under
$ARGONIA_PRIVATE and the corpus text never enters the repo."""
import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from tools.dialogue_review import models

THEMES = Path(__file__).with_name("related_themes.yaml")
THRESHOLD = 4.0
MAX_CLOSE, MAX_RELATED = 4, 3
STOP = set("the and for you your with that this are was not have has but from they them his her she him its our out "
           "all can will who what when where there their then than into one any may too very just now".split())
TOKEN = re.compile(r"[a-z']+")


def tokens(text):
    out = []
    for w in TOKEN.findall(text.lower()):
        w = w.strip("'")
        if len(w) < 3 or w in STOP:
            continue
        out.append(w[:-1] if w.endswith("s") and len(w) > 3 else w)
    return out


def groups_dir(priv):
    return priv / "dialogue/morrowind/groups"


def build_index(priv, force=False):
    """Every non-comment group row with its columns; cached at $ARGONIA_PRIVATE/dialogue/morrowind/index.json."""
    gd, cache = groups_dir(priv), priv / "dialogue/morrowind/index.json"
    files = sorted(gd.glob("*.txt"))
    newest = max((f.stat().st_mtime for f in files), default=0)
    if cache.exists() and not force and cache.stat().st_mtime >= newest:
        return json.loads(cache.read_text(encoding="utf-8"))
    rows = []
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            p = line.split(" | ", 7)
            if len(p) < 8:
                continue
            rows.append({"group": f.name, "id": p[0].strip(), "kind": p[1], "rs": p[2], "faction": p[3],
                         "register": p[4], "band": p[5], "topic": p[6], "text": p[7], "tokens": tokens(p[7])})
    cache.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return rows


class Bm25:
    def __init__(self, rows):
        self.n = len(rows)
        df = Counter(t for r in rows for t in set(r["tokens"]))
        self.idf = {t: math.log(1 + (self.n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        self.avg = sum(len(r["tokens"]) for r in rows) / max(1, self.n)

    def score(self, q, row, k1=1.4, b=0.75):
        tf = Counter(row["tokens"])
        ln = len(row["tokens"]) or 1
        s = 0.0
        for t, w in q.items():
            f = tf.get(t)
            if f and t in self.idf:
                s += w * self.idf[t] * f * (k1 + 1) / (f + k1 * (1 - b + b * ln / self.avg))
        return s

    def ceiling(self, q):
        return sum(w * self.idf.get(t, 0) for t, w in q.items()) * 1.2 or 1.0


def purpose_groups(topic, race, kind=""):
    t = (topic + " " + kind).lower()
    gr = [f"greetings-{race}.txt", "greetings-any.txt"]
    if "greet" in t or "farewell" in t:
        return gr, []
    prim, sec = [], []
    if re.search(r"direction|where|find|route|way", t):
        prim.append("place-and-directions.txt")
    if re.search(r"work|service|trade|barter|shop|sell|buy|stall", t):
        prim.append("trade-and-service.txt")
    if re.search(r"news|rumou?r|advice", t):
        prim.append("rumours-and-advice.txt")
    if re.search(r"danger|creature|beast|monster", t):
        prim.append("creatures-and-danger.txt")
    if re.search(r"\bmn|quest|journal|offer|reminder|success|failure", t):
        prim.append("quest-arcs.txt")
    if not prim:
        prim.append("topics-general.txt")
    sec = ["topics-general.txt"] if "topics-general.txt" not in prim else []
    return prim, sec


# A topic's kind weighs first. Each kind lists the corpus rows' own topics it matches (`topics`), the shape a row's text
# must have where the kind has one (`shape`), and the groups searched. A kind with no corpus counterpart
# (corpus=False: owing, explain, hearing, name of a person) can only draw related rows, never close ones.
SELF_SHAPE = re.compile(r"^\W*((i am|i'm) (an? |the )?(?-i:[A-Z])|(i am|i'm) (an?|the) |my name is|my name's|name's|call me|i'll tell you who)", re.I)
ROUTE_SHAPE = re.compile(r"\b(go|head|follow|turn|find|past|across|inside|upstairs|north|south|east|west|left|right)\b", re.I)
KINDS = {
    "self": {"match": r"talk\.self|\bwho\b|yourself|who are you", "topics": r"my trade|background|duties|greetings|hello",
             "shape": SELF_SHAPE, "groups": ["trade-and-service.txt", "quest-arcs.txt", "topics-general.txt"]},
    "work": {"match": r"work|job|trade|duties|business", "topics": r"my trade|duties|jobs|business|services|orders|freelance|life as",
             "shape": None, "groups": ["trade-and-service.txt", "quest-arcs.txt"]},
    "services": {"match": r"service|barter|shop|sell|buy|stall|train", "topics": r"services|my trade|trade goods|silt strider",
                 "shape": None, "groups": ["trade-and-service.txt"]},
    "news": {"match": r"news|rumou?r|advice|gossip", "topics": r"rumou?rs|advice|secret",
             "shape": None, "groups": ["rumours-and-advice.txt"]},
    "place": {"match": r"talk\.place|this place|\b(camp|village|town|city|settlement)\b", "topics": r"specific place",
              "shape": None, "groups": ["place-and-directions.txt"]},
    "directions": {"match": r"direction|where|find|route|way to", "topics": r"specific place|someone in particular|who to talk to",
                   "shape": ROUTE_SHAPE, "groups": ["place-and-directions.txt"]},
    "name": {"match": r"talk\.name|name", "corpus": False},
    "owing": {"match": r"owing|sentence|debt|court", "corpus": False},
    "hearing": {"match": r"hearing|scene", "corpus": False},
    "explain": {"match": r"^what is|^what are|explain", "corpus": False},
}
KIND_ORDER = ["hearing", "self", "owing", "news", "services", "work", "directions", "place", "name", "explain"]


def kind_of(a):
    """The answer's kind from its topic id, its on-screen prompt and its own kind field; None when unknown."""
    t = str(a.get("topic", "")).lower()
    pr = (a.get("prompt") or "").lower()
    if "greet" in t or str(a.get("kind", "")).lower() in KINDS:
        return str(a.get("kind", "")).lower() if str(a.get("kind", "")).lower() in KINDS else None
    for k in KIND_ORDER:
        m = re.compile(KINDS[k]["match"], re.I)
        if m.search(t) or m.search(pr):
            return k
    return None


def kind_fit(kind, r):
    """Score of a row against the answer's kind, or None when the row is not of that kind."""
    k = KINDS[kind]
    topic_ok = bool(re.search(k["topics"], r["topic"], re.I))
    shape = k.get("shape")
    shape_ok = bool(shape and shape.search(r["text"]))
    if kind == "self":
        return (3.0 + (1.0 if topic_ok else 0.0)) if shape_ok else None
    if not topic_ok:
        return None
    return 3.0 + (1.0 if shape_ok else 0.0)


def speaker_of(a):
    rs = a.get("speaker")
    race, sex = a.get("race"), a.get("sex")
    if isinstance(rs, dict):
        race, sex = race or rs.get("race"), sex or rs.get("sex")
    elif isinstance(rs, str) and "/" in rs:
        race, sex = (race or rs.split("/")[0]), (sex or rs.split("/")[1])
    race = (race or "any").lower()
    sex = (sex or "any").lower()
    ref = a.get("speaker_ref") or (rs if isinstance(rs, str) and "/" not in rs else f"{race}-{sex}")
    return race, sex, re.sub(r"[^\w.-]+", "_", str(ref))


def legs(text):
    return len(re.findall(r"\b(then|turn|until|past|across|head|go|follow)\b", text.lower()))


def query_of(a):
    q = Counter()
    rows = a.get("rows") or ([a["text"]] if a.get("text") else [])
    for t in tokens(" ".join(rows) + " " + (a.get("prompt") or "")):
        q[t] += 1
    for t in tokens(" ".join(a.get("subject") or []) if isinstance(a.get("subject"), list) else a.get("subject") or ""):
        q[t] += 2
    return q, " ".join(rows)


def close_rows(a, index, bm):
    race, sex, _ = speaker_of(a)
    prim, sec = purpose_groups(a.get("topic", ""), race, a.get("kind", ""))
    kind = kind_of(a)
    if kind and KINDS[kind].get("corpus", True):
        prim, sec = KINDS[kind]["groups"], []
    elif kind:
        return []
    q, text = query_of(a)
    ceil = bm.ceiling(q)
    isdir = "place-and-directions.txt" in prim
    out = []
    for r in index:
        if r["group"] in prim:
            pur = 2.0
        elif r["group"] in sec:
            pur = 0.5
        else:
            continue
        kf = 0.0
        if kind:
            kf = kind_fit(kind, r)
            if kf is None:
                continue
        spk = 0.0
        if r["rs"].startswith(race):
            spk += 1.0
        if r["rs"].endswith("/" + sex):
            spk += 0.5
        if a.get("band") and a["band"] in r["band"]:
            spk += 0.5
        lex = 3.0 * min(1.0, bm.score(q, r) / ceil * 2)
        route = 0.5 if isdir and abs(legs(text) - legs(r["text"])) <= 1 else 0.0
        out.append((pur + spk + lex + route + kf, lex, r))
    out.sort(key=lambda x: -x[0])
    return out


def related_rows(a, index, bm, themes):
    q, text = query_of(a)
    hay = " ".join([a.get("topic", ""), str(a.get("subject") or ""), text, a.get("prompt") or ""])
    prim, _ = purpose_groups(a.get("topic", ""), speaker_of(a)[0], a.get("kind", ""))
    ceil, seen, out = bm.ceiling(q), set(), []
    for name, th in themes.items():
        if not re.search(th["trigger"], hay, re.I):
            continue
        terms = re.compile(th["terms"], re.I)
        cand = []
        for r in index:
            if r["group"].startswith("greetings") or r["group"][:-4] not in th["groups"] or not terms.search(r["text"]):
                continue
            hits = len(terms.findall(r["text"]))
            pur = 2.0 if r["group"] in prim else 0.0
            cand.append((pur + min(hits, 3) + 3.0 * min(1.0, bm.score(q, r) / ceil * 2), r))
        cand.sort(key=lambda x: -x[0])
        for sc, r in cand:
            if (r["group"], r["id"]) not in seen and len([o for o in out if o[2] == name]) < MAX_RELATED:
                seen.add((r["group"], r["id"]))
                out.append((sc, r, name))
    out.sort(key=lambda x: -x[0])
    return out[:MAX_RELATED]


def entry(sc, r, tag):
    return {"group": r["group"], "id": r["id"], "score": round(sc, 2), "tag": tag, "rs": r["rs"], "band": r["band"]}


def load_answers(path):
    txt = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix == ".jsonl":
        return [json.loads(l) for l in txt.splitlines() if l.strip()]
    d = json.loads(txt)
    return d["answers"] if isinstance(d, dict) and "answers" in d else (d["entries"] if isinstance(d, dict) else d)


def run(answers, priv, out, threshold=THRESHOLD):
    index = build_index(priv)
    bm = Bm25([r for r in index])
    themes = yaml.safe_load(THEMES.read_text(encoding="utf-8"))
    by_id = {(r["group"], r["id"]): r for r in index}
    picks, tags, finds = {}, {}, defaultdict(lambda: defaultdict(list))
    for a in answers:
        uid = a.get("id") or a.get("key")
        close = close_rows(a, index, bm)
        best = close[0][0] if close else 0.0
        chosen = [(sc, r, "close") for sc, lex, r in close[:MAX_CLOSE]]
        rel = related_rows(a, index, bm, themes) if best < threshold else []
        rows = chosen + [(sc, r, f"related: {n}") for sc, r, n in rel]
        tags[uid] = {"best_close": round(best, 2), "no_close": best < threshold, "rows": [entry(*x) for x in rows]}
        if rows:
            first = chosen[0] if not tags[uid]["no_close"] else (rel[0] if rel else chosen[0])
            picks[uid] = [first[1]["group"], first[1]["id"]]
        _, _, ref = speaker_of(a)
        for sc, r, tag in rows:
            finds[ref][r["group"]].append((a.get("topic", ""), tag, r))
    out.mkdir(parents=True, exist_ok=True)
    (out / "models01.out.json").write_text(json.dumps(picks, indent=1), encoding="utf-8")
    (out / "models01.tags.json").write_text(json.dumps(tags, indent=1), encoding="utf-8")
    for ref, gs in finds.items():
        for g, items in gs.items():
            d = out / "finds" / ref
            d.mkdir(parents=True, exist_ok=True)
            lines, cur = [], None
            for topic, tag, r in items:
                if (topic, tag) != cur:
                    cur = (topic, tag)
                    lines.append(f"## {topic} [{tag}]")
                lines.append(f"{r['id']} | {r['rs']} | {r['band']} | {r['text']}")
            (d / g).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return tags, by_id


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tools.dialogue_review.find_close")
    ap.add_argument("answers", type=Path, help="answers jsonl/json, or a brief json holding answers")
    ap.add_argument("--out", type=Path, required=True, help="run folder outside the repo")
    ap.add_argument("--threshold", type=float, default=THRESHOLD)
    ap.add_argument("--private", type=Path, default=None)
    ap.add_argument("--reindex", action="store_true")
    a = ap.parse_args(argv)
    priv = a.private or models.private()
    if a.reindex:
        build_index(priv, force=True)
    tags, _ = run(load_answers(a.answers), priv, a.out, a.threshold)
    n = sum(1 for t in tags.values() if t["no_close"])
    rel = sum(1 for t in tags.values() if any(r["tag"].startswith("related") for r in t["rows"]))
    print(f"find_close: {len(tags)} answers, {n} without a close match, {rel} with related rows -> {a.out}")


if __name__ == "__main__":
    sys.exit(main())
