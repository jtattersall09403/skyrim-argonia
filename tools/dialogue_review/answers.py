"""Whole-answer measures: the facts an answer states, the check that a later row restates an earlier one, and the
drift guard that compares an answer before and after a rewrite."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.dialogue_review import store

JOINERS = {"and", "but", "so", "because", "which", "when", "then", "while", "though", "although", "if", "until",
           "since", "where"}
NUMWORDS = {w: str(n) for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty".split())}
NUMWORDS.update({"thirty": "30", "forty": "40", "fifty": "50", "sixty": "60", "seventy": "70", "eighty": "80",
                 "ninety": "90", "hundred": "100", "thousand": "1000", "dozen": "12"})
STOP = set("""a an the and or but so of to in on at by for with from as is are was were be been am do does did have has had
i me my we us our you your he him his she her it its they them their this that these those there here then than not no
if when while which who whom what will would can could shall should may might must just only also very too into out up
down over under about after before again now one some any all each every more most such own same other""".split())
SENT = re.compile(r"(?<=[.!?])\s+")


def words(t: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", t)


def sentences(t: str) -> list[str]:
    return [s for s in SENT.split(t.strip()) if s.strip()]


def _canon(w: str) -> str:
    w = w.lower().replace("’", "'")
    w = re.sub(r"'s$", "", w)
    return NUMWORDS.get(w, w)


def facts(t: str) -> set[str]:
    """Named facts: capitalised words not at the start of a sentence, digits, and number words."""
    out = set()
    for s in sentences(t):
        ws = words(s)
        for k, w in enumerate(ws):
            if re.search(r"\d", w) or w.lower() in NUMWORDS:
                out.add(_canon(w))
            elif k > 0 and w[0].isupper() and w != "I" and not w.startswith("I'"):
                out.add(_canon(w))
    return out


def content(s: str) -> set[str]:
    return {_canon(w) for w in words(s) if _canon(w) not in STOP and len(w) > 2}


def measure(rows: list[str]) -> dict:
    t = " ".join(rows)
    ws = [w.lower() for w in words(t)]
    return {"words": len(ws), "sentences": len(sentences(t)), "joiners": sum(w in JOINERS for w in ws),
            "facts": facts(t)}


def repeat_pairs(rows: list[str], share=0.6) -> list[tuple[int, int, str, str]]:
    """(earlier row, later row, earlier sentence, later sentence) where a later sentence shares a named fact with an
    earlier row's sentence and at least `share` of the content words of the shorter of the two."""
    out = []
    for j in range(1, len(rows)):
        for sj in sentences(rows[j]):
            fj, cj = facts(sj), content(sj)
            for i in range(j):
                for si in sentences(rows[i]):
                    ci = content(si)
                    if not (fj & facts(si)) or not ci or not cj:
                        continue
                    if len(ci & cj) / min(len(ci), len(cj)) >= share:
                        out.append((i + 1, j + 1, si, sj))
    return out


def repeats(root: Path, only_file: str | None = None) -> list[dict]:
    res = []
    for a in store.answers(store.collect(root), store.topic_prompts(root)):
        if only_file and store._file_of(a["id"]) != only_file:
            continue
        rows = [r["text"] for r in a["rows"]]
        if len(rows) < 2:
            continue
        for i, j, si, sj in repeat_pairs(rows):
            res.append({"id": a["id"], "topic": a["topic"], "earlier": i, "later": j, "earlier_sentence": si,
                        "later_sentence": sj})
    return res


def run_repeats(path: Path, tree: Path, out: Path | None = None):
    path = path.resolve()
    if path.is_dir():
        res, line = repeats(path), str(path)
    else:
        rel = path.relative_to(tree.resolve()).as_posix()
        res, line = repeats(tree, rel), rel
    text = "".join(f"{r['id']} | {r['topic']} | row {r['later']} restates row {r['earlier']}\n"
                   f"    {r['earlier']}: {r['earlier_sentence']}\n    {r['later']}: {r['later_sentence']}\n" for r in res)
    text += f"repeats: {len(res)} pairs in {len({r['id'] for r in res})} answers ({line})\n"
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(text if not out else text.splitlines()[-1] + f" -> {out}")
    return res


# -- drift -----------------------------------------------------------------------------------------------------

def compare(pairs: dict[str, tuple[list[str], list[str]]], allow=()) -> dict:
    """pairs: answer id -> (rows before, rows after). Returns per-answer measures, the joining words removed and
    added across the batch, and the answers that dropped a named fact (not those in `allow`)."""
    rep, rem, add, drops = [], 0, 0, []
    for k, (b, a) in pairs.items():
        mb, ma = measure(b), measure(a)
        rem += max(0, mb["joiners"] - ma["joiners"])
        add += max(0, ma["joiners"] - mb["joiners"])
        lost = sorted(mb["facts"] - ma["facts"])
        if lost and k not in allow:
            drops.append((k, lost))
        rep.append({"id": k, "words": (mb["words"], ma["words"]), "sentences": (mb["sentences"], ma["sentences"]),
                    "joiners": (mb["joiners"], ma["joiners"]), "lost": lost})
    return {"rows": rep, "removed": rem, "added": add, "drops": drops}


def verdict(c: dict) -> list[str]:
    bad = [f"{k}: drops {', '.join(lost)}" for k, lost in c["drops"]]
    if c["removed"] > c["added"]:
        bad.append(f"batch: joining words removed {c['removed']} > added {c['added']}")
    return bad


def _resolve(spec: str) -> dict[str, list[str]]:
    p = Path(spec)
    if p.is_dir():
        return _tree_answers(p)
    if p.is_file():
        out = {}
        for ln in p.read_text(encoding="utf-8").splitlines():
            c = ln.split("\t")
            if len(c) >= 2:
                out[c[0]] = c[1:]
        return out
    with tempfile.TemporaryDirectory() as d:
        ar = subprocess.run(["git", "archive", spec, "--", "newworld/story", "story/data/quest_lines"],
                            capture_output=True, cwd=store.TREE_DEFAULT)
        if ar.returncode:
            raise SystemExit(f"drift: {spec} is not a folder, a tsv or a git revision")
        subprocess.run(["tar", "-x", "-C", d], input=ar.stdout, check=True)
        return _tree_answers(Path(d))


def _tree_answers(root: Path) -> dict[str, list[str]]:
    return {a["id"]: [r["text"] for r in a["rows"]] for a in store.answers(store.collect(root))}


def run_drift(before: str, after: str, allow=()):
    b, a = _resolve(before), _resolve(after)
    pairs = {k: (b[k], a[k]) for k in b if k in a and b[k] != a[k]}
    c = compare(pairs, allow)
    for r in c["rows"]:
        print(f"{r['id']}: words {r['words']} sentences {r['sentences']} joiners {r['joiners']}"
              + (f" lost {r['lost']}" if r["lost"] else ""))
    bad = verdict(c)
    print(f"drift: {len(pairs)} answers changed, joining words removed {c['removed']} added {c['added']}, "
          f"{len(c['drops'])} drop a fact")
    for m in bad:
        print("  REFUSE " + m, file=sys.stderr)
    return not bad
