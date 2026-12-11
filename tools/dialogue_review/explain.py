"""explain-back and explain-check: does a line, read with the line before it and nothing else, say a concept's facts?
The tool writes batches and counts "?" answers; the reader agent judges, the tool never does."""
import json
from pathlib import Path

from tools.dialogue_review import store

CONCEPTS = store.TREE_DEFAULT / "story/lore/concepts.json"
HEAD = ("You have only the prompt the player picked (BEFORE), the answer (LINE: its numbered rows, said in order) and the "
        "writing rules (story/design/owner-bar.md, \"People and talk\"). No lore, no brief. Answer each question only from the text; where the text does not say, "
        "answer missing. Write one JSON object per line to the matching .out.jsonl, copying this template exactly: "
        "{\"id\": ..., \"answers\": {\"<q>\": {\"state\": \"stated\" | \"inferred\" | \"missing\", "
        "\"quote\": \"<the exact words of the answer or the prompt that state it, empty if none>\", "
        "\"answer\": \"<in your words>\"}}}. \"stated\" only when words in the text say it plainly to a stranger; "
        "\"inferred\" when you had to work it out; \"missing\" when the text does not say it.\n\n")


def concepts(path=CONCEPTS):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def rows(list_file: Path, run: Path, root: Path):
    """(row id, concept, answer text, prompt, rows): a listed id names a row; the whole answer holding it is read."""
    allj = json.loads((run / "all.json").read_text(encoding="utf-8")) if (run / "all.json").exists() \
        else store.collect(root)
    by_row = {}
    for a in store.answers(allj, store.topic_prompts(root)):
        for r in a["rows"]:
            by_row[r["id"]] = a
    out = []
    for raw in Path(list_file).read_text(encoding="utf-8").splitlines():
        c = raw.split("\t")
        if len(c) < 2 or not c[0].strip():
            continue
        id_, concept = c[0].strip(), c[1].strip()
        if len(c) >= 3 and c[2].strip():
            text, before = c[2], (c[3] if len(c) > 3 else "")
            rs = [text]
        else:
            a = by_row.get(id_)
            if a is None:
                raise SystemExit(f"explain-back: {id_} is not a row of the tree")
            rs = [r["text"] for r in a["rows"]]
            text, before = " ".join(rs), a["prompt"] or ""
        out.append((id_, concept, text or "", before or "", rs))
    return out


def explain_back(run: Path, root: Path, list_file: Path, size=40, concepts_path=CONCEPTS):
    cs = concepts(concepts_path)
    rs = rows(list_file, run, root)
    for _, c, _, _, _ in rs:
        if c not in cs:
            raise SystemExit(f"explain-back: unknown concept {c}")
    made = 0
    for k, i in enumerate(range(0, len(rs), size), 1):
        p = run / f"eb{k:02d}.txt"
        if p.exists():
            continue
        blocks = []
        for id_, c, text, before, rws in rs[i:i + size]:
            qs = "\n".join(f"  {q}: {t}" for q, t in cs[c]["questions"].items())
            shown = text if len(rws) == 1 else " / ".join(f"{n}: {t}" for n, t in enumerate(rws, 1))
            blocks.append(f"id: {id_}\nBEFORE: {before or '(none)'}\nLINE: {shown}\nQUESTIONS:\n{qs}\n")
        p.write_text(HEAD + "\n".join(blocks), encoding="utf-8")
        made += 1
    (run / "explain.list.json").write_text(
        json.dumps([{"id": a, "concept": b, "text": t, "before": bf, "rows": r} for a, b, t, bf, r in rs], indent=1), encoding="utf-8")
    print(f"explain-back: {len(rs)} lines, {len(list(run.glob('eb[0-9]*.txt')))} batches ({made} new) in {run}")


def _norm(t):
    return " ".join(str(t).split()).lower()


def _state(a, texts):
    """The state of one answer: old format (a string, "?" or empty = missing, else stated) or the object."""
    if not isinstance(a, dict):
        return "missing" if str(a).strip() in ("", "?") else "stated"
    st = str(a.get("state", "")).strip().lower()
    if st == "stated":
        q = _norm(a.get("quote", ""))
        return "stated" if q and any(q in t for t in texts) else "quote-not-in-text"
    return st if st in ("inferred", "missing") else "missing"


def explain_check(run: Path, concepts_path=CONCEPTS):
    cs = concepts(concepts_path)
    listed = json.loads((run / "explain.list.json").read_text(encoding="utf-8"))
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
    for e in listed:
        id_, c = e["id"], e["concept"]
        texts = [_norm(e.get("text", "")), _norm(e.get("before", ""))]
        ans = got.get(id_)
        states = {q: "missing" if ans is None else _state(ans.get(q, "?"), texts) for q in cs[c]["questions"]}
        failed = {q: s for q, s in states.items() if s != "stated"}
        res.append({"id": id_, "concept": c, "missing": list(failed), "failed": failed})
    (run / "explain.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    bad = [r["id"] for r in res if r["failed"]]
    for r in res:
        if r["failed"]:
            print(f"  {r['id']}: " + ", ".join(f"{q} {s}" for q, s in r["failed"].items()))
    print(f"explain-check: passed {len(res) - len(bad)}, failed {len(bad)} {bad} -> {run/'explain.json'}")
