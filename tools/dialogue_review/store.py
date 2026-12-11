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


def _talk_files(root):
    return sorted((root / "newworld/story/talk").glob("*/*.tsv"))


def _line_files(root):
    return [root / "story/data/quest_lines" / f"{c}.json" for c in quest_line_codes(root)]


def _file_lines(root: Path, p: Path) -> list[dict]:
    """Every reviewable line of one store file."""
    out = []
    rel = p.relative_to(root).as_posix()

    def add(id_, store, speaker, topic, text):
        if isinstance(text, str) and text.strip():
            out.append({"id": id_, "store": store, "speaker": speaker, "topic": topic, "text": text})

    if p.suffix == ".tsv":
        for n, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            c = line.split("\t")
            if len(c) >= 2:
                add(f"{rel}:{n}", "talk", p.stem, c[0], c[1])
    elif p.suffix == ".json":
        for topic, body in json.loads(p.read_text(encoding="utf-8")).items():
            if topic.startswith("_") or not isinstance(body, dict):
                continue
            for i, info in enumerate(body.get("infos", [])):
                add(f"{rel}#/{topic}/infos[{i}]/prompt", "quest_lines", body.get("speaker"), topic, info.get("prompt"))
                for j, t in enumerate(info.get("lines", [])):
                    add(f"{rel}#/{topic}/infos[{i}]/lines[{j}]", "quest_lines", body.get("speaker"), topic, t)
    elif "/quests/" in rel:
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        for i, st in enumerate(d.get("stages") or []):
            add(f"{rel}#stages[{i}]/journalText", "quest", d.get("code"), f"stage {st.get('id')}", st.get("journalText"))
            for j, ob in enumerate(st.get("objectives") or []):
                add(f"{rel}#stages[{i}]/objectives[{j}]/objectiveText", "quest", d.get("code"),
                    f"stage {st.get('id')} objective", ob.get("objectiveText"))
    else:
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        for sc in d.get("scenes") or []:
            for i, pair in enumerate(sc.get("lines") or []):
                add(f"{rel}#{sc['id']}/lines[{i}][1]", "scene", pair[0], sc["id"], pair[1])
            for f in SCENE_FIELDS:
                add(f"{rel}#{sc['id']}/{f}", "scene", None, sc["id"], sc.get(f))
                add(f"{rel}#{sc['id']}/outcome/{f}", "scene", None, sc["id"], (sc.get("outcome") or {}).get(f))
    return out


def collect(root: Path) -> list[dict]:
    out = []
    for p in _talk_files(root) + [q for q in _line_files(root) if q.exists()]:
        out += _file_lines(root, p)
    for p in sorted((root / "newworld/story/quests").glob("*/*.yaml")) + sorted((root / "newworld/story/scenes").glob("*.yaml")):
        out += _file_lines(root, p)
    return out


def collect_file(root: Path, rel: str) -> list[dict]:
    return _file_lines(root, root / rel)


# -- answers: the unit of review ----------------------------------------------------------------------------------

def topic_prompts(root: Path) -> dict:
    p = root / "newworld/story/talk/topics.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _file_of(id_: str) -> str:
    if "#" in id_:
        return id_.partition("#")[0]
    return id_.rsplit(":", 1)[0] if ":" in id_ else id_


def answers(lines: list[dict], prompts: dict | None = None) -> list[dict]:
    """Group rows into answers, in store order. An answer is what a person says to one prompt, its rows played in
    order: the rows of one quest_lines info, the lines of one scene, the rows of one talk topic in one file. Each
    greeting row is its own answer (greetings are alternatives). Anything else is a one-row answer.
    {"id": first row id, "store", "speaker", "topic", "prompt", "rows": [{"id", "text"}], "text": rows joined}."""
    prompts = prompts or {}
    prompt_of = {}
    for l in lines:
        if l["id"].endswith("/prompt"):
            prompt_of[l["id"][:-len("/prompt")]] = l["text"]
    groups: dict = {}
    order = []
    for l in lines:
        i = l["id"]
        m = re.match(r"(.*/infos\[\d+\])/lines\[\d+\]$", i)
        sc = re.match(r"(.*#[^/]+)/lines\[\d+\]\[1\]$", i)
        if m:
            key = ("q", m.group(1))
        elif sc:
            key = ("s", sc.group(1))
        elif l["store"] == "talk" and "greet" not in l["topic"]:
            key = ("t", _file_of(i), l["topic"])
        else:
            key = ("1", i)
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(l)
    out = []
    for key in order:
        ls = groups[key]
        f = ls[0]
        prompt = prompt_of.get(key[1]) if key[0] == "q" else None
        if f["store"] == "talk":
            prompt = prompts.get(f["topic"]) if prompts.get(f["topic"]) not in (None, "(greeting)") else None
            if prompt is None and f["topic"].startswith("talk.name:"):
                prompt = "(the person's name)"
        out.append({"id": f["id"], "store": f["store"], "speaker": f["speaker"], "topic": f["topic"], "prompt": prompt,
                    "rows": [{"id": x["id"], "text": x["text"]} for x in ls],
                    "text": " ".join(x["text"].strip() for x in ls)})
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


def write_answer(root: Path, row_ids: list[str], new_rows: list[str]) -> None:
    """Replace an answer's rows by new_rows. The count may change in a talk tsv (rows added after or dropped from the
    end) and in a quest_lines json (the info's lines); a scene or a one-row text keeps its count."""
    first = row_ids[0]
    f, _, path = first.partition("#")
    if not path and len(new_rows) != len(row_ids):
        p = root / first.rsplit(":", 1)[0]
        ls = p.read_text(encoding="utf-8").split("\n")
        nums = [int(i.rsplit(":", 1)[1]) for i in row_ids]
        cols = [ls[n - 1].split("\t") for n in nums]
        out = []
        for k, t in enumerate(new_rows):
            c = list(cols[min(k, len(cols) - 1)])
            c[1] = t
            out.append("\t".join(c))
        ls = _splice(ls, nums, out)
        p.write_text("\n".join(ls), encoding="utf-8")
        return
    if path and f.endswith(".json") and len(new_rows) != len(row_ids):
        p = root / f
        d = json.loads(p.read_text(encoding="utf-8"))
        keys = _jpath(path)[:-2]
        o = d
        for k in keys:
            o = o[k]
        o["lines"] = list(new_rows)
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        return
    if len(new_rows) != len(row_ids):
        raise ValueError("row count changed in a store that keeps its rows")
    for i, t in zip(row_ids, new_rows):
        write_text(root, i, t)


def _splice(ls, nums, out):
    """The lines with the answer's rows (line numbers nums) replaced by out, the rest in place; returns all lines."""
    keep = [x for n, x in enumerate(ls, 1) if n not in nums]
    at = sum(1 for n in range(1, nums[0]) if n not in nums)
    return keep[:at] + out + keep[at:]
