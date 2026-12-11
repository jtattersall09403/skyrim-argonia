"""Apply reviewed line rewrites to talk tsv, quest-line json, journal and scene yaml.

ALL=<all lines json [{id,text}]> python3 tools/dialogue_review/apply_rewrites.py REWRITES.json...
Ids: file:line (tsv), file#/json/path, file#yaml/path (scenes by id). A tsv line whose text no longer matches ALL is refused as moved."""

import json, re, sys, yaml, os

os.chdir(os.environ.get("TREE", "."))
L = {l["id"]: l for l in json.load(open(os.environ["ALL"]))}
upd = {}
for f in sys.argv[1:]:
    for k, v in json.load(open(f)).items():
        upd[(k[1:-1] if k.startswith("[") and k.endswith("]") else k)] = v


def mget(n, k):
    for a, b in n.value:
        if a.value == k:
            return b


def ynode(s, path):
    n = yaml.compose(s)
    for t in path.strip("/").split("/"):
        m = re.match(r"([^\[]*)((?:\[\d+\])*)$", t)
        key, idx = m.group(1), [int(x) for x in re.findall(r"\d+", m.group(2))]
        if key:
            if n.id == "mapping" and mget(n, key) is not None:
                n = mget(n, key)
            else:
                seq = mget(n, "scenes") if n.id == "mapping" else n
                if (
                    seq is not None
                    and seq.id == "sequence"
                    and any(
                        mget(x, "id") is not None and mget(x, "id").value == key
                        for x in seq.value
                    )
                ):
                    n = [
                        x
                        for x in seq.value
                        if mget(x, "id") is not None and mget(x, "id").value == key
                    ][0]
                elif mget(n, "outcome") is not None:
                    n = mget(mget(n, "outcome"), key)
                else:
                    raise KeyError(key)
        for i in idx:
            n = n.value[i]
    if n.id == "sequence":
        n = n.value[-1]
    return n


ok = 0
bad = []
for i, t in upd.items():
    if i not in L:
        bad.append((i, "unknown"))
        continue
    if "\t" in t or "\n" in t:
        t = " ".join(t.split())
    try:
        if "#" not in i:
            f, ln = i.rsplit(":", 1)
            ls = open(f).read().split("\n")
            c = ls[int(ln) - 1].split("\t")
            if c[1] != L[i]["text"]:
                bad.append((i, "moved"))
                continue
            c[1] = t
            ls[int(ln) - 1] = "\t".join(c)
            open(f, "w").write("\n".join(ls))
        elif i.split("#")[0].endswith(".json"):
            f, path = i.split("#")
            d = json.load(open(f))
            o = d
            keys = [
                a if a else int(b) for a, b in re.findall(r"/([^/\[]+)|\[(\d+)\]", path)
            ]
            for k in keys[:-1]:
                o = o[k]
            o[keys[-1]] = t
            open(f, "w").write(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
        else:
            f, path = i.split("#")
            s = open(f).read()
            n = ynode(s, path)
            a, b = n.start_mark.index, n.end_mark.index
            rep = json.dumps(t, ensure_ascii=False)
            s2 = (
                s[:a]
                + rep
                + ("\n" + s[b:].lstrip("\n") if n.style in (">", "|") else s[b:])
            )
            assert ynode(s2, path).value == t
            open(f, "w").write(s2)
        ok += 1
    except Exception as e:
        bad.append((i, str(e)[:60]))
print("applied", ok, "bad", len(bad), bad[:8])
