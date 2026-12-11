"""The reviewable stores: read every line a build step reads, and read or write one line by its id.

Ids: `path:lineno` (talk tsv, text column 2), `path#/topic/infos[0]/lines[1]` (quest_lines json),
`path#stages[0]/journalText` (quest yaml), `path#scene-id/lines[2][1]` or `path#scene-id/outcome/decided` (scene yaml).
Paths are relative to the tree root."""
import json
import re
from pathlib import Path

import yaml

TREE_DEFAULT = Path(__file__).resolve().parents[2]
SCENE_FIELDS = ("decided", "told", "own")


def quest_line_codes(root: Path) -> list[str]:
    """The quest_lines files the quest compiler reads: one per quest that has a new-world record (a YAML view)."""
    codes = []
    for p in sorted((root / "newworld/story/quests").glob("*/*.yaml")):
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if d.get("code"):
            codes.append(str(d["code"]).lower())
    return codes


def collect(root: Path) -> list[dict]:
    out = []

    def add(id_, store, speaker, topic, text):
        if isinstance(text, str) and text.strip():
            out.append({"id": id_, "store": store, "speaker": speaker, "topic": topic, "text": text})

    for p in sorted((root / "newworld/story/talk").glob("*/*.tsv")):
        rel = p.relative_to(root).as_posix()
        for n, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            c = line.split("\t")
            if len(c) >= 2:
                add(f"{rel}:{n}", "talk", p.stem, c[0], c[1])
    for code in quest_line_codes(root):
        p = root / "story/data/quest_lines" / f"{code}.json"
        if not p.exists():
            continue
        rel = p.relative_to(root).as_posix()
        for topic, body in json.loads(p.read_text(encoding="utf-8")).items():
            if topic.startswith("_") or not isinstance(body, dict):
                continue
            for i, info in enumerate(body.get("infos", [])):
                add(f"{rel}#/{topic}/infos[{i}]/prompt", "quest_lines", body.get("speaker"), topic, info.get("prompt"))
                for j, t in enumerate(info.get("lines", [])):
                    add(f"{rel}#/{topic}/infos[{i}]/lines[{j}]", "quest_lines", body.get("speaker"), topic, t)
    for p in sorted((root / "newworld/story/quests").glob("*/*.yaml")):
        rel = p.relative_to(root).as_posix()
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        for i, st in enumerate(d.get("stages") or []):
            add(f"{rel}#stages[{i}]/journalText", "quest", d.get("code"), f"stage {st.get('id')}", st.get("journalText"))
            for j, ob in enumerate(st.get("objectives") or []):
                add(f"{rel}#stages[{i}]/objectives[{j}]/objectiveText", "quest", d.get("code"),
                    f"stage {st.get('id')} objective", ob.get("objectiveText"))
    for p in sorted((root / "newworld/story/scenes").glob("*.yaml")):
        rel = p.relative_to(root).as_posix()
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        for sc in d.get("scenes") or []:
            for i, pair in enumerate(sc.get("lines") or []):
                add(f"{rel}#{sc['id']}/lines[{i}][1]", "scene", pair[0], sc["id"], pair[1])
            for f in SCENE_FIELDS:
                add(f"{rel}#{sc['id']}/{f}", "scene", None, sc["id"], sc.get(f))
                add(f"{rel}#{sc['id']}/outcome/{f}", "scene", None, sc["id"], (sc.get("outcome") or {}).get(f))
    return out


# -- reading and writing one line -------------------------------------------------------------------------------

def _mget(n, k):
    for a, b in n.value:
        if a.value == k:
            return b


def ynode(s: str, path: str):
    n = yaml.compose(s)
    for t in path.strip("/").split("/"):
        m = re.match(r"([^\[]*)((?:\[\d+\])*)$", t)
        key, idx = m.group(1), [int(x) for x in re.findall(r"\d+", m.group(2))]
        if key:
            if n.id == "mapping" and _mget(n, key) is not None:
                n = _mget(n, key)
            else:
                seq = _mget(n, "scenes")
                hit = [x for x in seq.value if _mget(x, "id") is not None and _mget(x, "id").value == key] if seq else []
                if not hit:
                    raise KeyError(key)
                n = hit[0]
        for i in idx:
            n = n.value[i]
    return n


def _jpath(path: str):
    return [a if a else int(b) for a, b in re.findall(r"/([^/\[]+)|\[(\d+)\]", path)]


def read_text(root: Path, id_: str) -> str | None:
    f, _, path = id_.partition("#")
    if not path:
        f, ln = id_.rsplit(":", 1)
        ls = (root / f).read_text(encoding="utf-8").split("\n")
        c = ls[int(ln) - 1].split("\t") if int(ln) <= len(ls) else []
        return c[1] if len(c) > 1 else None
    if f.endswith(".json"):
        o = json.loads((root / f).read_text(encoding="utf-8"))
        for k in _jpath(path):
            o = o[k]
        return o
    return ynode((root / f).read_text(encoding="utf-8"), path).value


def write_text(root: Path, id_: str, text: str) -> None:
    f, _, path = id_.partition("#")
    p = root / (f if path else id_.rsplit(":", 1)[0])
    if not path:
        ln = int(id_.rsplit(":", 1)[1])
        ls = p.read_text(encoding="utf-8").split("\n")
        c = ls[ln - 1].split("\t")
        c[1] = text
        ls[ln - 1] = "\t".join(c)
        p.write_text("\n".join(ls), encoding="utf-8")
    elif f.endswith(".json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        o = d
        keys = _jpath(path)
        for k in keys[:-1]:
            o = o[k]
        o[keys[-1]] = text
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        s = p.read_text(encoding="utf-8")
        n = ynode(s, path)
        a, b = n.start_mark.index, n.end_mark.index
        s2 = s[:a] + json.dumps(text, ensure_ascii=False) + (
            "\n" + s[b:].lstrip("\n") if n.style in (">", "|") else s[b:])
        assert ynode(s2, path).value == text
        p.write_text(s2, encoding="utf-8")


def find_moved(root: Path, id_: str, old: str) -> str | None:
    """A talk line whose row shifted: the id of the nearest row of the same file holding the old text."""
    if "#" in id_:
        return None
    f, ln = id_.rsplit(":", 1)
    rows = [n for n, line in enumerate((root / f).read_text(encoding="utf-8").split("\n"), 1)
            if len(line.split("\t")) > 1 and line.split("\t")[1] == old]
    return f"{f}:{min(rows, key=lambda n: abs(n - int(ln)))}" if rows else None
