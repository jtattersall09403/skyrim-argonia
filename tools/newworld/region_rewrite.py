"""One region's minor places written again in a folder of its own, and brought into the shared files by one command.

A session writes newworld/rewrite/<region>/ and nothing else (docs/briefs/minor-places-rewrite.md):
  records.json  {"records": [whole records, the one form of newworld/sources/research/FORMAT.md]}
  ties.json     {"rows": [whole tie rows, new or written again], "drop": [tie ids]}
  words.json    [{"file", "old", "new", "why"}]: a passage elsewhere that the new record makes untrue; `old` stands once in `file`

    python3 -m tools.newworld.region_rewrite check REGION   only its own places, whole ids, every passage found, no kept place touched
    python3 -m tools.newworld.region_rewrite apply REGION   put them into the shared files (to run the checks; the session then restores those files)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = "newworld/sources/research/places"
TIES = "newworld/sources/ties/ties.jsonl"
PAGES = "docs/research/minor-places-review"
FOLDER = "newworld/rewrite"


def _read(p: Path, empty):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else empty


def region(root: Path, name: str) -> dict:
    d = root / FOLDER / name
    return {"records": _read(d / "records.json", {"records": []})["records"], "ties": _read(d / "ties.json", {}), "words": _read(d / "words.json", [])}


def own(root: Path, name: str) -> set[str]:
    """The ids that the region's page gives to its session."""
    return set(re.findall(r"^### .*? \(`([^`]+)`\)", (root / PAGES / f"{name}.md").read_text(encoding="utf-8"), re.M))


def kept(root: Path) -> set[str]:
    rows = [json.loads(x) for x in (root / "newworld/places/rulings.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return {i for r in rows if (r.get("rule") or {}).get("reauthor") == "no" for i in r["rule"]["kept"]}


def faults(root: Path, name: str) -> list[str]:
    r, mine, stand, out = region(root, name), own(root, name), kept(root), []
    ids = [x["id"] for x in r["records"]]
    out += [f"{i}: written twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    out += [f"{i}: not one of this region's places" for i in ids if i not in mine]
    out += [f"{i}: signed off by the owner, not to be written again" for i in ids if i in stand]
    out += [f"{i}: not written yet" for i in sorted(mine - set(ids))]
    for n, w in enumerate(r["words"]):
        p = root / w["file"]
        c = p.read_text(encoding="utf-8").count(w["old"]) if p.exists() else -1
        if c != 1:
            out.append(f"words {n} ({w['file']}): " + ("no such file" if c < 0 else f"its old passage stands {c} times, want once"))
        if w["file"].startswith((PLACES, TIES, "newworld/story/data/db/", "story/lore/")):
            out.append(f"words {n}: {w['file']} is not changed by a passage")
    have = {json.loads(x)["id"] for x in (root / TIES).read_text(encoding="utf-8").splitlines() if x.strip()}
    out += [f"tie {i}: dropped, and there is none" for i in r["ties"].get("drop", []) if i not in have]
    out += [f"tie {t['id']}: neither end is a place of this region" for t in r["ties"].get("rows", []) if not {t["home"], t["other"]} & mine]
    return out


def apply(root: Path, name: str) -> int:
    r = region(root, name)
    new = {x["id"]: x for x in r["records"]}
    for p in sorted((root / PLACES).glob("*.json")):
        raw = p.read_text(encoding="utf-8")
        d = json.loads(raw)
        if not new.keys() & {x["id"] for x in d["records"]}:
            continue
        end = "\n" if raw.endswith("\n") else ""
        ind = next((i for i in (0, 1, 2, None) if json.dumps(d, ensure_ascii=False, indent=i) + end == raw), 1)
        d["records"] = [new.get(x["id"], x) for x in d["records"]]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=ind) + end, encoding="utf-8")
    rows = [json.loads(x) for x in (root / TIES).read_text(encoding="utf-8").splitlines() if x.strip()]
    again, drop = {t["id"]: t for t in r["ties"].get("rows", [])}, set(r["ties"].get("drop", []))
    rows = [again.pop(t["id"], t) for t in rows if t["id"] not in drop] + list(again.values())
    (root / TIES).write_text("".join(json.dumps(t, ensure_ascii=False) + "\n" for t in rows), encoding="utf-8")
    for w in r["words"]:
        p = root / w["file"]
        p.write_text(p.read_text(encoding="utf-8").replace(w["old"], w["new"]), encoding="utf-8")
    return len(new)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("act", choices=("check", "apply"))
    ap.add_argument("region")
    a = ap.parse_args(argv)
    bad = faults(ROOT, a.region)
    if a.act == "check":
        print("\n".join(bad))
        print(f"{a.region}: {len(region(ROOT, a.region)['records'])} of {len(own(ROOT, a.region))} written, {len(bad)} fault(s)")
        return 1 if bad else 0
    stop = [b for b in bad if not b.endswith("not written yet")]
    if stop:
        print("\n".join(stop))
        return 1
    print(f"{a.region}: {apply(ROOT, a.region)} record(s) put into {PLACES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
