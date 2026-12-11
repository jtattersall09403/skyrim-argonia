"""python3 -m tools.dialogue_review.sample --seed N --out FILE: a seeded sample of the tree's lines for the owner."""
import argparse
import json
import random
import re
from pathlib import Path

import yaml

from tools.dialogue_review import store

OWING = re.compile(r"\bOwing\b|\b(sentence|sentenced|debt)\b.*\b(days|labour)\b|\b(days|labour)\b.*\b(sentence|sentenced|debt)\b", re.I)
ROUTE = re.compile(r"direction|where|route|road|way\b", re.I)


def spoken(l):
    """What a person says: a talk line, a quest line (never the player's prompt) or a scene line; never a journal or objective."""
    i = l["id"]
    if l["store"] == "talk":
        return True
    if l["store"] == "quest_lines":
        return not i.endswith("/prompt")
    return l["store"] == "scene" and "/lines[" in i


def is_direction(l):
    return spoken(l) and l["store"] in ("talk", "quest_lines") and bool(ROUTE.search(l["topic"]))


KINDS = [("greeting", 3, lambda l: spoken(l) and l["store"] == "talk" and "greet" in l["topic"].lower()),
         ("direction", 3, is_direction),
         ("rumour", 2, lambda l: spoken(l) and l["store"] == "talk" and re.search(r"rumou?r|news|gossip", l["topic"], re.I)),
         ("trade", 2, lambda l: spoken(l) and l["store"] == "talk" and re.search(r"work|services|trade|barter", l["topic"], re.I)),
         ("quest offer", 3, lambda l: spoken(l) and l["store"] == "quest_lines" and "/mn" in l["id"].lower()
          and not is_direction(l)),
         ("journal", 1, lambda l: l["store"] == "quest" and l["id"].endswith("journalText"))]


def place(l):
    f = Path(l["id"].split("#")[0].split(":")[0])
    return f.parent.name if l["store"] == "talk" else f.stem if l["store"] == "scene" else "-"


def _people(root):
    out = {}
    for p in sorted((root / "newworld/places").glob("*/people*.jsonl")):
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                out.setdefault(r["id"], (r.get("name"), r.get("role")))
                out.setdefault(r["id"].split(".")[-1], (r.get("name"), r.get("role")))
    return out


def _cast(root):
    out = {}
    for p in sorted((root / "newworld/story/quests").glob("*/*.yaml")):
        for c in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("cast") or []:
            if isinstance(c, dict) and c.get("id"):
                pers = c.get("persona")
                out.setdefault(c["id"], (c.get("name"), pers.get("role") if isinstance(pers, dict) else None))
    return out


def who(l, people, cast):
    """The speaker as `Name, trade`: a place person by their people row, a quest person by their cast record."""
    s = l["speaker"]
    if l["store"] in ("talk", "scene") and s in people:
        n, r = people[s]
        return f"{n}, {r}"
    if l["store"] == "talk":
        return "a townsperson (the place's shared answer)"
    n, r = cast.get(s, (None, None))
    if s and not n:
        n = str(s).split(".")[-1].replace("-", " ").title()
    return f"{n}, {r}" if r else (n or "-")


def _origin(l):
    return place(l) if l["store"] == "talk" else Path(l["id"].split("#")[0]).stem


def _take(pool, n, rnd, used, seen_text):  # pool: answers
    """n lines at random, a fresh place or quest and a fresh wording each time while any remain."""
    pool = [l for l in pool if l["id"] not in used]
    rnd.shuffle(pool)
    got, origins = [], set()
    for fresh in (True, False):
        for l in pool:
            if len(got) == n:
                break
            if l in got or l["text"] in seen_text:
                continue
            if fresh and _origin(l) in origins:
                continue
            got.append(l); origins.add(_origin(l)); seen_text.add(l["text"])
    return got


# The owner's own two lines, which he has already read: never sampled back to him.
DEFAULT_EXCLUDE = ["nobody locks a criminal in a cell", "I wronged a household, and the elders"]


def pick(lines, seed, exclude, n_owing=8, prompts=None):
    """Whole answers: the rows of one answer travel together, a greeting's row alone."""
    rnd = random.Random(seed)
    lines = [l for l in store.answers(lines, prompts) if not any(x in l["text"] for x in exclude)]
    chosen, used, seen = [], set(), set()
    for l in _take([l for l in lines if spoken(l) and OWING.search(l["text"])], n_owing, rnd, used, seen):
        chosen.append(("owing", l)); used.add(l["id"])
    for kind, n, f in KINDS:
        for l in _take([l for l in lines if f(l)], n, rnd, used, seen):
            chosen.append((kind, l)); used.add(l["id"])
    return chosen


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", type=Path, default=None, help="default: print to the terminal")
    ap.add_argument("--tree", type=Path, default=store.TREE_DEFAULT)
    ap.add_argument("--exclude-text", action="append", default=[])
    a = ap.parse_args(argv)
    ch = pick(store.collect(a.tree), a.seed, a.exclude_text or DEFAULT_EXCLUDE, prompts=store.topic_prompts(a.tree))
    people, cast = _people(a.tree), _cast(a.tree)
    out = [f"# Sample of answers (seed {a.seed})\n"]
    for kind, l in ch:
        rows = "\n".join(f"  > {i}. {r['text']}" for i, r in enumerate(l["rows"], 1))
        out.append(f"- **{kind}** | speaker: {who(l, people, cast)} | place: {place(l)} | topic: {l['topic']}"
                   f" | prompt: {l['prompt'] or '(none)'}\n{rows}\n")
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text("\n".join(out), encoding="utf-8")
        print(f"sample: {len(ch)} answers -> {a.out}")
    else:
        print("\n".join(out))


if __name__ == "__main__":
    main()
