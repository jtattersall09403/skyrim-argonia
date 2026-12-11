"""The review's steps. Each reads and writes files of one run folder, skips work whose output exists, and prints
counts and paths only, never line text."""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

from tools.dialogue_review import models, store

TEMPLATE_READ = "uNNNN | ban id | why (one short phrase)"
HEAD_READ = ("Read every entry below as an editor against the writing rules. Report each fault, every one, no cap, "
             "one row each, copying this template exactly: " + TEMPLATE_READ + ". An entry with no fault gets no row.\n\n")
HEAD_RW = ("Rewrite each entry whole so every flag is resolved together, keeping its facts. Each entry carries its "
           "Morrowind `model` (the closest Morrowind line) and the speaker's brief is under `briefs`: model cadence "
           "and shape on the model, take every fact from the entry and the brief, never squeeze to the model's length. "
           "Return one JSON object {\"uNNNN\": \"new text\"}, one key per entry below.\n\n")


def _w(run: Path, name: str, obj) -> Path:
    p = run / name
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def _r(run: Path, name: str):
    return json.loads((run / name).read_text(encoding="utf-8"))


def uid(n: int) -> str:
    return f"u{n:04d}"


def norm_id(s: str) -> str | None:
    m = re.search(r"u\s*(\d+)", s, re.I)
    return uid(int(m.group(1))) if m else None


def collect(run, root, force=False):
    if (run / "all.json").exists() and not force:
        print(f"collect: skipped, {run/'all.json'} exists")
        return
    lines = store.collect(root)
    _w(run, "all.json", lines)
    c = collections.Counter(l["store"] for l in lines)
    print(f"collect: {len(lines)} lines {dict(c)} -> {run/'all.json'}")


def fold(run, force=False):
    if (run / "folded.json").exists() and not force:
        print(f"fold: skipped, {run/'folded.json'} exists")
        return
    by = {}
    for l in _r(run, "all.json"):
        by.setdefault(l["text"].strip(), []).append(l)
    out = [{"key": uid(i), "text": t, "copies": [x["id"] for x in ls], "speaker": ls[0]["speaker"],
            "topic": ls[0]["topic"]} for i, (t, ls) in enumerate(by.items(), 1)]
    _w(run, "folded.json", out)
    n = sum(len(e["copies"]) for e in out)
    print(f"fold: lines {n} unique {len(out)} surplus {n - len(out)} -> {run/'folded.json'}")


def _batches(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


def batch_read(run, size):
    folded = _r(run, "folded.json")
    made = 0
    for k, b in enumerate(_batches(folded, size), 1):
        p = run / f"read{k:02d}.txt"
        if p.exists():
            continue
        p.write_text(HEAD_READ + "\n".join(f"{e['key']} | {e['speaker']} | {e['topic']} | {e['text']}" for e in b) + "\n",
                     encoding="utf-8")
        made += 1
    print(f"batch-read: size {size}, {len(list(run.glob('read[0-9]*.txt')))} batches ({made} new) in {run}")


ROW = re.compile(r"^\W*\[?\s*(u\s*\d+)\s*\]?\s*\|\s*([^|]*?)\s*\|\s*(.*?)\s*$", re.I)


def gather(run, force=False):
    known = {e["key"] for e in _r(run, "folded.json")}
    flags, unmatched, rows = {}, [], 0
    for p in sorted(run.glob("read*.out")):
        for line in p.read_text(encoding="utf-8").splitlines():
            m = ROW.match(line.strip())
            if not m:
                continue
            u = norm_id(m.group(1))
            ban = m.group(2).strip()
            if ban.lower() in ("", "none", "ok"):
                continue
            rows += 1
            if u not in known:
                unmatched.append(m.group(1))
                continue
            flags.setdefault(u, []).append({"ban": ban, "why": m.group(3)})
    _w(run, "flags.json", flags)
    print(f"gather: {rows} flag rows, {len(flags)} entries flagged, {len(unmatched)} unmatched ids {unmatched[:20]} "
          f"-> {run/'flags.json'}")


def _model_of(e, root):
    """The reference saved for an entry, found through any of its copies."""
    for cid in e["copies"]:
        r = models.find(root, cid, e["text"])
        if r:
            return r
    return None


def _items(run):
    flags = _r(run, "flags.json")
    return [dict(e, flags=flags[e["key"]]) for e in _r(run, "folded.json") if e["key"] in flags]


def find_models(run, root, size=40):
    """Entries with no saved model: lists for corpus-find agents (speaker, topic, text), no corpus text."""
    miss = [e for e in _items(run) if _model_of(e, root) is None]
    for k, b in enumerate(_batches(miss, size), 1):
        _w(run, f"models{k:02d}.json", {"instructions": "Find each entry's closest Morrowind line with corpus-find; "
                                        "write `{uNNNN: [corpus file, corpus line id]}` to the matching .out.json.",
                                        "entries": [{"id": e["key"], "speaker": e["speaker"], "topic": e["topic"],
                                                    "text": e["text"]} for e in b]})
    print(f"find-models: {len(miss)} entries without a saved model, {len(_batches(miss, size))} lists in {run}")


def save_models(run, root):
    """Record each pick of the corpus-find agents as a reference in the sidecar of every copy: file and id only."""
    folded = {e["key"]: e for e in _r(run, "folded.json")}
    n = bad = 0
    for p in sorted(run.glob("models*.out.json")):
        for k, (corpus, mid) in json.loads(p.read_text(encoding="utf-8")).items():
            u = norm_id(k)
            ref = {"corpus": corpus, "model": mid}
            if u not in folded or models.corpus_text(ref) is None:
                bad += 1
                continue
            for cid in folded[u]["copies"]:
                models.save(root, cid, folded[u]["text"], corpus, mid)
                n += 1
    print(f"save-models: {n} references saved, {bad} picks refused (unknown id or not in the corpus)")


def batch_rewrite(run, size, root=None, briefs=None):
    """Each entry carries its Morrowind model (looked up from $ARGONIA_PRIVATE by the saved reference, written only
    here in the run folder) and the batch carries the speaker briefs (the files `talk_place briefs` writes, one per
    speaker, for the talk stores); an entry with no saved model has `model` null and is listed by find-models."""
    root = root or store.TREE_DEFAULT
    items = _items(run)
    made = 0
    for k, b in enumerate(_batches(items, size), 1):
        p = run / f"rw{k:02d}.json"
        if p.exists():
            continue
        entries, bf = [], {}
        for e in b:
            ref = _model_of(e, root)
            entries.append({"id": e["key"], "text": e["text"], "speaker": e["speaker"], "topic": e["topic"],
                            "flags": e["flags"], "model": models.corpus_text(ref) if ref else None})
            bp = Path(briefs) / f"{e['speaker']}.md" if briefs else None
            if bp and bp.exists():
                bf[e["speaker"]] = bp.read_text(encoding="utf-8")
        _w(run, p.name, {"instructions": HEAD_RW, "briefs": bf, "entries": entries,
                         "output_template": {e["key"]: "new text" for e in b}})
        made += 1
    print(f"batch-rewrite: size {size}, {len(items)} flagged, {len(list(run.glob('rw[0-9]*.json')))} batches "
          f"({made} new) in {run}")


def apply(run, root):
    folded = {e["key"]: e for e in _r(run, "folded.json")}
    done = _r(run, "changed.json") if (run / "changed.json").exists() else []
    seen = {(c["id"], c["new"]) for c in done}
    refused, already, ok = [], 0, 0
    for p in sorted(run.glob("rw*.out.json")):
        for k, new in json.loads(p.read_text(encoding="utf-8")).items():
            u = norm_id(k)
            if u not in folded:
                refused.append((k, "unknown id"))
                continue
            new = " ".join(str(new).split())
            old = folded[u]["text"]
            for cid in folded[u]["copies"]:
                try:
                    cur = store.read_text(root, cid)
                    if cur is not None and cur.strip() == new and (cid, new) in seen:
                        already += 1
                        continue
                    tid = cid
                    if cur is None or cur.strip() != old:
                        tid = store.find_moved(root, cid, old)
                        if tid is None:
                            refused.append((cid, "moved or changed"))
                            continue
                    store.write_text(root, tid, new)
                    done.append({"id": tid, "old": old, "new": new})
                    seen.add((tid, new))
                    ok += 1
                except Exception as e:
                    refused.append((cid, str(e)[:60]))
    _w(run, "changed.json", done)
    _w(run, "refused.json", [{"id": i, "why": w} for i, w in refused])
    print(f"apply: applied {ok}, already {already}, refused {len(refused)} (-> {run/'refused.json'}), "
          f"changed total {len(done)} -> {run/'changed.json'}")


def lint(run, race="argonian"):
    done = _r(run, "changed.json")
    texts = [c["new"] for c in done]
    lf = run / "changed.lines.txt"
    lf.write_text("\n".join(texts) + "\n", encoding="utf-8")
    lint_py = store.TREE_DEFAULT / ".claude/skills/dialogue-write/lint.py"
    r = subprocess.run([sys.executable, str(lint_py), str(lf), "--race", race], capture_output=True, text=True)
    hits = [l for l in r.stdout.splitlines() if re.search(r"\bB\d+\b", l) and not l.lstrip().startswith("warn")
            and "regex hits" not in l]
    (run / "lint.out").write_text(r.stdout, encoding="utf-8")
    print(f"lint: {len(texts)} changed lines, {len(hits)} non-warn hits, exit {r.returncode} -> {run/'lint.out'}")


def reread(run, size=100):
    pairs = sorted({(c["old"], c["new"]) for c in _r(run, "changed.json")})
    made = 0
    for k, b in enumerate(_batches(pairs, size), 1):
        p = run / f"reread{k:02d}.txt"
        if p.exists():
            continue
        p.write_text("Read each NEW against the writing rules; report faults as: n | ban id | why.\n\n" + "\n".join(
            f"{i}\nOLD: {o}\nNEW: {n}\n" for i, (o, n) in enumerate(b, 1)), encoding="utf-8")
        made += 1
    print(f"reread: {len(pairs)} changed pairs, {len(list(run.glob('reread[0-9]*.txt')))} batches ({made} new) in {run}")


def status(run):
    def n(name):
        p = run / name
        if not p.exists():
            return "-"
        try:
            v = json.loads(p.read_text(encoding="utf-8"))
            return len(v)
        except ValueError:
            return "?"
    g = lambda pat: len(list(run.glob(pat)))
    print(f"run {run}: all {n('all.json')}, folded {n('folded.json')}, read batches {g('read[0-9]*.txt')} "
          f"(out {g('read*.out')}), flagged {n('flags.json')}, rw batches {g('rw[0-9]*.json')} "
          f"(out {g('rw*.out.json')}), changed {n('changed.json')}, refused {n('refused.json')}, "
          f"reread batches {g('reread[0-9]*.txt')}")
