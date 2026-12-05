#!/usr/bin/env python3
"""Git merge driver for a JSONL ledger whose rows carry an "id" (walk-faults.jsonl): rows joined by id, never a conflict.

    merge.jsonl-id.driver = python3 tooling/jsonl_id_merge.py %O %A %B      (.gitattributes: merge=jsonl-id)

A row one side changed from the base wins (both changed it: ours, the side being landed); a row only one side has
is kept; a row one side deleted and the other left as it was goes. Main's order, then our new rows.
"""
import json
import sys


def rows(path):
    out = {}
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        return out
    for i, ln in enumerate(text.splitlines()):
        if ln.strip():
            r = json.loads(ln)
            out[r.get("id", f"~{i}:{ln}")] = ln
    return out


def merge(o, a, b):
    ids = list(b) + [k for k in a if k not in b]
    res = []
    for k in ids:
        ok, ak, bk = o.get(k), a.get(k), b.get(k)
        if ak is not None and ak != ok:
            res.append(ak)
        elif bk is not None and bk != ok:
            res.append(bk)
        elif ak is not None and bk is not None:
            res.append(ak)
    return res


if __name__ == "__main__":
    O, A, B = (rows(p) for p in sys.argv[1:4])
    out = merge(O, A, B)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write("".join(ln + "\n" for ln in out))
