"""explain-back and explain-check: does a line, read with the line before it and nothing else, say a concept's facts?
The tool writes batches and counts "?" answers; the reader agent judges, the tool never does."""
import json
import re
from pathlib import Path

from tools.dialogue_review import store

CONCEPTS = store.TREE_DEFAULT / "story/lore/concepts.json"
HEAD = ("You have only these two lines (the line before, and the line) and the writing rules (story/design/owner-bar.md, "
        "\"People and talk\"). No lore, no brief. Answer each question only from the text; where the text does not say, "
        "answer ?. Write one JSON object per line to the matching .out.jsonl, copying this template exactly: "
        "{\"id\": ..., \"answers\": {\"<q>\": \"<answer in your words, or ?>\"}}\n\n")


def concepts(path=CONCEPTS):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def previous_id(id_: str, root: Path) -> str | None:
    m = re.search(r"lines\[(\d+)\](\[1\])?$", id_)
    if m:
        n = int(m.group(1)) - 1
        return id_[:m.start()] + f"lines[{n}]{m.group(2) or ''}" if n >= 0 else None
    if "#" not in id_:
        f, ln = id_.rsplit(":", 1)
        for n in range(int(ln) - 1, 0, -1):
            if store.read_text(root, f"{f}:{n}"):
                return f"{f}:{n}"
    return None


def rows(list_file: Path, run: Path, root: Path):
    allj = {l["id"]: l for l in json.loads((run / "all.json").read_text(encoding="utf-8"))} \
        if (run / "all.json").exists() else {}
    out = []
    for raw in Path(list_file).read_text(encoding="utf-8").splitlines():
        c = raw.split("\t")
        if len(c) < 2 or not c[0].strip():
            continue
        id_, concept = c[0].strip(), c[1].strip()
        if len(c) >= 3 and c[2].strip():
            text, before = c[2], (c[3] if len(c) > 3 else "")
        else:
            text = allj[id_]["text"] if id_ in allj else store.read_text(root, id_)
            pid = previous_id(id_, root)
            before = (allj[pid]["text"] if pid in allj else store.read_text(root, pid)) if pid else ""
        out.append((id_, concept, text or "", before or ""))
    return out


def explain_back(run: Path, root: Path, list_file: Path, size=40, concepts_path=CONCEPTS):
    cs = concepts(concepts_path)
    rs = rows(list_file, run, root)
    for _, c, _, _ in rs:
        if c not in cs:
            raise SystemExit(f"explain-back: unknown concept {c}")
    made = 0
    for k, i in enumerate(range(0, len(rs), size), 1):
        p = run / f"eb{k:02d}.txt"
        if p.exists():
            continue
        blocks = []
        for id_, c, text, before in rs[i:i + size]:
            qs = "\n".join(f"  {q}: {t}" for q, t in cs[c]["questions"].items())
            blocks.append(f"id: {id_}\nBEFORE: {before or '(none)'}\nLINE: {text}\nQUESTIONS:\n{qs}\n")
        p.write_text(HEAD + "\n".join(blocks), encoding="utf-8")
        made += 1
    (run / "explain.list.json").write_text(
        json.dumps([{"id": a, "concept": b} for a, b, _, _ in rs], indent=1), encoding="utf-8")
    print(f"explain-back: {len(rs)} lines, {len(list(run.glob('eb[0-9]*.txt')))} batches ({made} new) in {run}")


def explain_check(run: Path, concepts_path=CONCEPTS):
    cs = concepts(concepts_path)
    listed = json.loads((run / "explain.list.json").read_text(encoding="utf-8"))
    concept = {e["id"]: e["concept"] for e in listed}
    got = {}
    for p in sorted(run.glob("eb*.out.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("{"):
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                got[o.get("id")] = o.get("answers") or {}
    res = []
    for id_, c in concept.items():
        ans = got.get(id_)
        missing = [q for q in cs[c]["questions"]
                   if ans is None or str(ans.get(q, "?")).strip() in ("", "?")]
        res.append({"id": id_, "concept": c, "missing": missing})
    (run / "explain.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    bad = [r["id"] for r in res if r["missing"]]
    print(f"explain-check: passed {len(res) - len(bad)}, failed {len(bad)} {bad} -> {run/'explain.json'}")
