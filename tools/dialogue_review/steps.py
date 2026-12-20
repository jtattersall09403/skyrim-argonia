"""The review's steps. Each reads and writes files of one run folder, skips work whose output exists, and prints
counts and paths only, never line text."""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

from tools.dialogue_review import store

TEMPLATE_READ = "uNNNN | rule id | why (one short phrase)"
STATE = Path.home() / ".argonia/state/talk-review"   # the durable home of every run: never scratch, never /tmp
BANS = store.TREE_DEFAULT / ".claude/skills/dialogue-write/bans.yaml"
HEAD_RW = ("Rewrite each entry whole so every flag is resolved together, keeping its facts. Return one JSON object "
           "{\"uNNNN\": \"new text\"}, one key per entry below.\n\n")
RULE_ID = re.compile(r"\b(B\d+)", re.I)


def run_dir(given: Path | None, label: str | None) -> Path:
    """The run's folder: STATE/<label>, or --run when given; a folder under a scratch folder is refused, since a
    run's flag files and changed-line maps are the record each later round and the lead read."""
    if given is None and not label:
        raise SystemExit("dialogue_review: give --label (the place or lane) or --run DIR")
    run = Path(given) if given is not None else STATE / str(label)
    r = str(run.resolve())
    if "/scratch" in r:
        raise SystemExit(f"dialogue_review: {run} is scratch; a run is kept, under {STATE} or the worktree's out/")
    return run


def rules() -> dict[str, str]:
    """{rule id: its rule text} of every ban of bans.yaml (B01 -> the rule)."""
    import yaml
    out = {}
    for b in yaml.safe_load(BANS.read_text(encoding="utf-8")) or []:
        m = RULE_ID.match(str(b.get("id", "")))
        if m:
            out[m.group(1).upper()] = " ".join(str(b.get("rule", "")).split())
    return out


def head_read(knows: str) -> str:
    rs = rules()
    return ("Read every entry below as an editor, by the rules listed here and only by them. Flag a fault only "
            "where you can say which rule it breaks; a row whose rule id is not one of these is dropped. Report every "
            "fault, no cap, one row each, copying this template exactly: " + TEMPLATE_READ + ". An entry with no "
            "fault gets no row.\n\nThe rules:\n" + "\n".join(f"- {k}: {v}" for k, v in sorted(rs.items()))
            + ("\n\nWhat a new player can be assumed to know here (a term outside this list, said with no gloss in "
               "the same line, is B04):\n" + knows.strip() if knows.strip() else "") + "\n\n")


def rdir(run: Path, n: int) -> Path:
    p = run / f"r{n}"
    p.mkdir(parents=True, exist_ok=True)
    return p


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


def entries(run: Path, n: int) -> list[dict]:
    """The entries round n reads: every folded entry in round 1; after it, only the entries round n-1 changed, as
    they now read (its changed-line map)."""
    if n == 1:
        return _r(run, "folded.json")
    m = run / f"r{n - 1}" / "changed_map.json"
    if not m.exists():
        raise SystemExit(f"round {n}: round {n - 1} has no changed_map.json (apply it first)")
    return [dict(v, key=k, text=v["new"]) for k, v in json.loads(m.read_text(encoding="utf-8")).items()]


def batch_read(run, size, n=1, knows: Path | None = None):
    """readKK.txt per batch; two independent readers read each, writing readKK.a.out and readKK.b.out."""
    rd, made = rdir(run, n), 0
    head = head_read(Path(knows).read_text(encoding="utf-8") if knows else "")
    for k, b in enumerate(_batches(entries(run, n), size), 1):
        p = rd / f"read{k:02d}.txt"
        if p.exists():
            continue
        p.write_text(head + "\n".join(f"{e['key']} | {e['speaker']} | {e['topic']} | {e['text']}" for e in b) + "\n",
                     encoding="utf-8")
        made += 1
    nb = len(list(rd.glob("read[0-9]*.txt")))
    print(f"batch-read: round {n}, size {size}, {nb} batches ({made} new) in {rd}; two readers each: "
          f"readKK.a.out and readKK.b.out")


ROW = re.compile(r"^\W*\[?\s*(u\s*\d+)\s*\]?\s*\|\s*([^|]*?)\s*\|\s*(.*?)\s*$", re.I)


def _rows(p: Path, known: set, ids: set) -> tuple[dict, int, list]:
    """{(key, rule id): why} of one reader's file; rows naming no known rule are counted as dropped."""
    out, dropped, unmatched = {}, 0, []
    for line in p.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line.strip())
        if not m:
            continue
        u, ban = norm_id(m.group(1)), m.group(2).strip()
        if ban.lower() in ("", "none", "ok"):
            continue
        if u not in known:
            unmatched.append(m.group(1))
            continue
        r = RULE_ID.search(ban)
        if not r or r.group(1).upper() not in ids:
            dropped += 1
            continue
        out.setdefault((u, r.group(1).upper()), m.group(3))
    return out, dropped, unmatched


def gather(run, n=1):
    """Agreement of the two readers: flags.json holds only the (entry, rule) pairs both readers flagged; single.json
    the pairs one reader alone flagged (kept for the lead, never rewritten)."""
    rd = rdir(run, n)
    known, ids = {e["key"] for e in entries(run, n)}, set(rules())
    agreed, single, dropped, unmatched, missing = {}, [], 0, [], []
    stems = {t.with_suffix("") for t in rd.glob("read[0-9]*.txt")}            # every batch, read or not
    stems |= {Path(str(f)[:-len(".a.out")]) for f in rd.glob("*.a.out")}       # and every other read (variety)
    stems |= {Path(str(f)[:-len(".b.out")]) for f in rd.glob("*.b.out")}
    for t in sorted(stems):
        fa, fb = Path(f"{t}.a.out"), Path(f"{t}.b.out")
        if not (fa.exists() and fb.exists()):
            missing.append(t.name)
            continue
        ra, da, ua = _rows(fa, known, ids)
        rb, db_, ub = _rows(fb, known, ids)
        dropped, unmatched = dropped + da + db_, unmatched + ua + ub
        for (u, rule) in ra.keys() & rb.keys():
            agreed.setdefault(u, []).append({"ban": rule, "why": ra[(u, rule)], "why_b": rb[(u, rule)]})
        for (u, rule) in ra.keys() ^ rb.keys():
            single.append({"key": u, "ban": rule, "why": (ra.get((u, rule)) or rb.get((u, rule)))})
    if missing:
        raise SystemExit(f"gather: round {n}: batches without both readers' files: {missing}")
    _w(rd, "flags.json", agreed)
    _w(rd, "single.json", single)
    print(f"gather: round {n}: {len(known)} entries read, {sum(map(len, agreed.values()))} agreed flags on "
          f"{len(agreed)} entries, {len(single)} one-reader flags, {dropped} rows with no listed rule dropped, "
          f"{len(unmatched)} unmatched ids -> {rd/'flags.json'}")


def batch_rewrite(run, size, n=1):
    rd = rdir(run, n)
    flags = _r(rd, "flags.json")
    items = [dict(e, flags=flags[e["key"]]) for e in entries(run, n) if e["key"] in flags]
    made = 0
    for k, b in enumerate(_batches(items, size), 1):
        p = rd / f"rw{k:02d}.json"
        if p.exists():
            continue
        _w(rd, p.name, {"instructions": HEAD_RW,
                        "entries": [{"id": e["key"], "text": e["text"], "speaker": e["speaker"], "topic": e["topic"],
                                     "flags": e["flags"]} for e in b],
                        "output_template": {e["key"]: "new text" for e in b}})
        made += 1
    print(f"batch-rewrite: round {n}, size {size}, {len(items)} flagged, {len(list(rd.glob('rw[0-9]*.json')))} "
          f"batches ({made} new) in {rd}")


def apply(run, root, n=1):
    """Every rewrite of round n onto every copy; changed.json (one row a copy) and changed_map.json (one row an
    entry: old, new, speaker, topic, copies), the next round's input."""
    rd = rdir(run, n)
    ents = {e["key"]: e for e in entries(run, n)}
    done = _r(rd, "changed.json") if (rd / "changed.json").exists() else []
    cmap = _r(rd, "changed_map.json") if (rd / "changed_map.json").exists() else {}
    seen = {(c["id"], c["new"]) for c in done}
    refused, already, ok = [], 0, 0
    for p in sorted(rd.glob("rw*.out.json")):
        for k, new in json.loads(p.read_text(encoding="utf-8")).items():
            u = norm_id(k)
            if u not in ents:
                refused.append((k, "unknown id"))
                continue
            new = " ".join(str(new).split())
            old = ents[u]["text"]
            if new == old:
                continue
            for cid in ents[u]["copies"]:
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
                    done.append({"key": u, "id": tid, "old": old, "new": new})
                    seen.add((tid, new))
                    e = cmap.setdefault(u, {"old": old, "new": new, "speaker": ents[u]["speaker"],
                                            "topic": ents[u]["topic"], "copies": []})
                    e["new"] = new
                    if tid not in e["copies"]:
                        e["copies"].append(tid)
                    ok += 1
                except Exception as ex:
                    refused.append((cid, str(ex)[:60]))
    _w(rd, "changed.json", done)
    _w(rd, "changed_map.json", cmap)
    _w(rd, "refused.json", [{"id": i, "why": w} for i, w in refused])
    print(f"apply: round {n}: applied {ok}, already {already}, refused {len(refused)} (-> {rd/'refused.json'}), "
          f"{len(cmap)} entries changed -> {rd/'changed_map.json'}")


def lint(run, race="argonian", n=1):
    rd = rdir(run, n)
    done = _r(rd, "changed.json")
    texts = [c["new"] for c in done]
    lf = rd / "changed.lines.txt"
    lf.write_text("\n".join(texts) + "\n", encoding="utf-8")
    lint_py = store.TREE_DEFAULT / ".claude/skills/dialogue-write/lint.py"
    r = subprocess.run([sys.executable, str(lint_py), str(lf), "--race", race], capture_output=True, text=True)
    hits = [l for l in r.stdout.splitlines() if re.search(r"\bB\d+\b", l) and not l.lstrip().startswith("warn")
            and "regex hits" not in l]
    (rd / "lint.out").write_text(r.stdout, encoding="utf-8")
    print(f"lint: round {n}: {len(texts)} changed lines, {len(hits)} non-warn hits, exit {r.returncode} -> {rd/'lint.out'}")
    q = questtext_hits(texts)
    (rd / "questtext.out").write_text("".join(h + "\n" for h in q), encoding="utf-8")
    print(f"lint: {len(q)} quest-text hits on changed lines (a question with no reply, a hand-over with no gives) "
          f"-> {rd/'questtext.out'}")


def questtext_hits(texts) -> list[str]:
    """The deploy check's quest-text hard hits (tools/argonia_world/quest_text_check.py) on the changed lines: a
    rewrite that opens with a question or "Tell me" and has no reply, or "Here is" and gives nothing, is caught here
    rather than at the deploy check."""
    from tools.argonia_world import quest_text_check as qt
    news = {" ".join(t.split()) for t in texts}
    hits = qt.run(qt.load(), qt.load_allow(qt.ALLOW), qt.people())
    return [h.line() for h in hits if not h.warn and " ".join(h.text.split()) in news]


def verdict(run) -> int:
    """Whether the loop goes on: each gathered round's entries read and agreed flags. It stops when the last round's
    agreed flags are none, or no fewer than the round before (reader noise, not faults, is then what is left); on a
    stop it writes left.json, every flag still standing with its rule (agreed and one-reader), for the lead.
    Exit 0 to stop, 3 to run another round."""
    rows = []
    n = 1
    while (run / f"r{n}" / "flags.json").exists():
        f = _r(run / f"r{n}", "flags.json")
        rows.append((n, len(entries(run, n)), sum(map(len, f.values())), len(_r(run / f"r{n}", "single.json"))))
        n += 1
    if not rows:
        raise SystemExit("verdict: no gathered round")
    for r in rows:
        print(f"round {r[0]}: {r[1]} entries read, {r[2]} agreed flags, {r[3]} one-reader flags")
    last = rows[-1]
    stop = last[2] == 0 or (len(rows) > 1 and last[2] >= rows[-2][2])
    if not stop:
        print(f"verdict: go on: rewrite round {last[0]}'s agreed flags, then read round {last[0] + 1}")
        return 3
    ln = last[0]
    ents = {e["key"]: e for e in entries(run, ln)}
    left = [{"key": k, "text": ents[k]["text"], "speaker": ents[k]["speaker"], "rule": fl["ban"], "why": fl["why"],
             "agreed": True} for k, fs in _r(run / f"r{ln}", "flags.json").items() for fl in fs]
    left += [{"key": s["key"], "text": ents[s["key"]]["text"], "speaker": ents[s["key"]]["speaker"], "rule": s["ban"],
              "why": s["why"], "agreed": False} for s in _r(run / f"r{ln}", "single.json")]
    _w(run, "left.json", left)
    print(f"verdict: stop ({'no agreed flags' if last[2] == 0 else 'agreed flags did not shrink'}); "
          f"{len(left)} flags left for the lead -> {run/'left.json'}")
    return 0


def status(run):
    def n(d, name):
        p = d / name
        if not p.exists():
            return "-"
        try:
            return len(json.loads(p.read_text(encoding="utf-8")))
        except ValueError:
            return "?"
    print(f"run {run}: all {n(run, 'all.json')}, folded {n(run, 'folded.json')}")
    for d in sorted(run.glob("r[0-9]*"), key=lambda d: int(d.name[1:])):
        g = lambda pat: len(list(d.glob(pat)))
        print(f"  {d.name}: read batches {g('read[0-9]*.txt')} (a {g('read*.a.out')}, b {g('read*.b.out')}), "
              f"agreed {n(d, 'flags.json')}, one-reader {n(d, 'single.json')}, rw batches {g('rw[0-9]*.json')} "
              f"(out {g('rw*.out.json')}), changed {n(d, 'changed_map.json')}, refused {n(d, 'refused.json')}")
