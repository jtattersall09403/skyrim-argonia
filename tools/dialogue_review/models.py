"""A line's Morrowind model, kept as a reference beside the line, never as text.

A sidecar `<store file stem>.models.jsonl` sits beside the file holding the line (talk tsv, quest_lines json, quest or
scene yaml); the builders read only their own extensions and never see it. A row is
`{"line": id, "sha": sha1 of the line's text when saved, "corpus": group file, "model": corpus line id}`: the corpus
file and line id only. The model's text is looked up from $ARGONIA_PRIVATE at batch time and written only into the run
folder."""
import hashlib
import json
import os
from pathlib import Path

PRIVATE_DEFAULT = Path("/home/ubuntu/argonia-private")


def private() -> Path:
    return Path(os.environ.get("ARGONIA_PRIVATE", PRIVATE_DEFAULT))


def sha(text: str) -> str:
    return hashlib.sha1(" ".join(text.split()).encode("utf-8")).hexdigest()[:12]


def sidecar(root: Path, line_id: str) -> Path:
    f = line_id.partition("#")[0] if "#" in line_id else line_id.rsplit(":", 1)[0]
    return (root / f).with_suffix(".models.jsonl")


def rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def find(root: Path, line_id: str, text: str) -> dict | None:
    """The saved reference for a line: by its id, else by the hash of its text (a row moved or a copy elsewhere)."""
    rs = rows(sidecar(root, line_id))
    for r in rs:
        if r["line"] == line_id:
            return r
    h = sha(text)
    return next((r for r in rs if r["sha"] == h), None)


def save(root: Path, line_id: str, text: str, corpus: str, model: str) -> None:
    p = sidecar(root, line_id)
    kept = [r for r in rows(p) if r["line"] != line_id]
    kept.append({"line": line_id, "sha": sha(text), "corpus": corpus, "model": model})
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8")


def corpus_text(ref: dict, priv: Path | None = None) -> str | None:
    """The model's text from the private group file: the last of the row's eight `|` columns."""
    priv = priv or private()
    f = priv / "dialogue/morrowind/groups" / ref["corpus"]
    if not f.exists():
        return None
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith(ref["model"] + " |"):
            return line.split(" | ", 7)[-1]
    return None
