"""python3 -m tools.dialogue_review.sample --seed N --out FILE: a seeded sample of the tree's lines for the owner."""
import argparse
import random
import re
from pathlib import Path

from tools.dialogue_review import store

OWING = re.compile(r"owing|sentence|debt|bought", re.I)
KINDS = [("greeting", 3, lambda l: "greet" in l["topic"].lower()),
         ("direction", 3, lambda l: "direction" in l["topic"].lower() or re.search(r"\b(road|gate)\b", l["text"], re.I)),
         ("rumour", 2, lambda l: "rumour" in l["topic"].lower() or "rumor" in l["topic"].lower()),
         ("trade", 2, lambda l: re.search(r"trade|services|barter", l["topic"], re.I)),
         ("quest offer", 3, lambda l: l["store"] == "quest_lines" and "/mn" in l["id"].lower()),
         ("journal", 1, lambda l: l["store"] == "quest" and "journalText" in l["id"])]


def place(l):
    return Path(l["id"].split("#")[0].split(":")[0]).parent.name if l["store"] == "talk" else "-"


# The owner's own two lines, which he has already read: never sampled back to him.
DEFAULT_EXCLUDE = ["nobody locks a criminal in a cell", "I wronged a household, and the elders"]


def pick(lines, seed, exclude, n_owing=8):
    rnd = random.Random(seed)
    lines = [l for l in lines if not any(x in l["text"] for x in exclude)]
    chosen, used = [], set()
    pool = [l for l in lines if OWING.search(l["text"])]
    for l in rnd.sample(pool, min(n_owing, len(pool))):
        chosen.append(("owing", l)); used.add(l["id"])
    for kind, n, f in KINDS:
        pool = [l for l in lines if f(l) and l["id"] not in used]
        for l in rnd.sample(pool, min(n, len(pool))):
            chosen.append((kind, l)); used.add(l["id"])
    return chosen


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tree", type=Path, default=store.TREE_DEFAULT)
    ap.add_argument("--exclude-text", action="append", default=[])
    a = ap.parse_args(argv)
    ch = pick(store.collect(a.tree), a.seed, a.exclude_text or DEFAULT_EXCLUDE)
    out = [f"# Sample of lines (seed {a.seed})\n"]
    for kind, l in ch:
        out.append(f"- **{kind}** | speaker: {l['speaker']} | place: {place(l)} | topic: {l['topic']}\n  > {l['text']}\n")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(out), encoding="utf-8")
    print(f"sample: {len(ch)} lines -> {a.out}")


if __name__ == "__main__":
    main()
