#!/usr/bin/env python3
"""Git merge driver for the tracked ledgers: rows joined by their key, never a conflict, never a doubled row.

    merge.jsonl-id.driver  = python3 tooling/jsonl_id_merge.py %O %A %B %P    (.gitattributes: merge=jsonl-id)
    merge.json-keys.driver = python3 tooling/jsonl_id_merge.py %O %A %B %P    (a place's form ids, formids*.json, and a
                             place's stated progress, docs/place-progress/<place>.json)

Registered for every worktree by tooling/git_merge_setup.sh. A row's key is its ledger's (tooling/ledgers.py). Each
side is first read one row a key (its settled copy). Then a row one side changed from the base wins (both changed it:
the settled of the two, %A's on a tie); a row only one side has is kept; a row one side deleted and the other left as
it was goes. %B's order, then %A's new rows. A form id file merges key by key the same way, written as the form id tool
writes it; one key given two different form ids by the two sides is the one true conflict (exit 1).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgers  # noqa: E402

GONE = object()


def rows(path, name):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return {}
    kf = ledgers.key_of(name) or ledgers._line
    return {kf(json.loads(ln), ln): ln for ln in ledgers.single(name, text.splitlines())}


def merge(o, a, b, name=""):
    ids = list(b) + [k for k in a if k not in b]
    res = []
    for k in ids:
        ok, ak, bk = o.get(k), a.get(k), b.get(k)
        a_moved, b_moved = ak is not None and ak != ok, bk is not None and bk != ok
        if a_moved and b_moved and ak != bk:
            ra, rb = json.loads(ak), json.loads(bk)
            res.append(bk if ledgers.settle(name, ra, rb) is rb and ledgers._rank(rb) != ledgers._rank(ra) else ak)
        elif a_moved:
            res.append(ak)
        elif b_moved:
            res.append(bk)
        elif ak is not None and bk is not None:
            res.append(ak)
    return res


def merge_object(o, a, b):
    out, clash = {}, []
    for k in list(b) + [k for k in a if k not in b]:
        ov, av, bv = o.get(k, GONE), a.get(k, GONE), b.get(k, GONE)
        a_moved, b_moved = av is not GONE and av != ov, bv is not GONE and bv != ov
        if a_moved and b_moved and av != bv:
            clash.append(k)
            out[k] = av
        elif a_moved:
            out[k] = av
        elif b_moved:
            out[k] = bv
        elif av is not GONE and bv is not GONE:
            out[k] = av
    return out, clash


def _obj(p):
    t = Path(p).read_text(encoding="utf-8") if Path(p).exists() else ""
    return json.loads(t) if t.strip() else {}


def main(argv):
    O, A, B = argv[:3]
    name = argv[3] if len(argv) > 3 else A
    if "docs/place-progress/" in name:      # a place's stated items: each the one stated later, a side that said nothing new giving way (ledgers.join_items)
        Path(A).write_text(json.dumps(ledgers.join_items(_obj(A), _obj(B), _obj(O)), indent=1) + "\n", encoding="utf-8")
        return 0
    if "newworld/built/models/" in name or "newworld/built/exports/" in name:      # the built kit models and the last exports taken: a thing each, as
        # tools/places/built.py and kit_last.py write them; main's where both moved one
        top = "models" if "/models/" in name else "last"
        got, _ = merge_object(*(_obj(p).get(top) or {} for p in (O, A, B)))
        Path(A).write_text(f'{{"{top}": {{\n' + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(got.items())) + "\n}}\n", encoding="utf-8")
        return 0
    if name.endswith(".json"):
        out, clash = merge_object(_obj(O), _obj(A), _obj(B))
        Path(A).write_text(json.dumps(out, sort_keys=True) + "\n", encoding="utf-8")
        for k in clash:
            print(f"{name}: {k!r} given two form ids by the two sides", file=sys.stderr)
        return 1 if clash else 0
    out = merge(rows(O, name), rows(A, name), rows(B, name), name)
    Path(A).write_text("".join(ln + "\n" for ln in out), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
