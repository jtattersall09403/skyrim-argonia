"""Export the packets' new answers (sample5/<packet>/new.md) into the explorer's trial manifest.

    python3 -m tools.dialogue_review.export_trial <sample5 dir> [--source opus-sample] [--lead-sample FILE] [--manifest FILE]

One manifest row per numbered row of a new answer, in the loader's own fields (tools/newworld/dialogue_explorer.py):
{answer, row, status: trial, label, text, models, source, at}.  `answer` is the explorer's answer id (or scene:<id>),
found from the topic's store id; a topic with no id line takes it from the lead sample's `Source:` line for the same
packet and topic.  Rows of the same source are replaced; other sources stay.  Models are Morrowind ids only.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from tools.newworld import dialogue_explorer as de

LEAD = Path.home() / ".argonia" / "scratch" / "lead" / "dialogue-opus-sample.md"
SKIP = re.compile(r"^(lint|notes|fact requests)", re.I)
PACKET_WORD = {"dralin-uveran": "Dralin", "okeeh": "Okeeh", "hara-jeel": "Hara", "kassa-weel": "Kassa",
               "weighs-every-coin": "Weighs", "heem-jasa": "Heem", "river-bend-hearing": "river-bend",
               "helstrom-ruzeel-ai": "Ruzeel", "helstrom-vuh-jeedus": "Vuh", "helstrom-uxal-dee": "Uxal",
               "helstrom-oleeka-tsun": "Oleeka", "helstrom-chuxee": "Chuxee"}


def parse_new(text: str) -> list[dict]:
    """Topics of a new.md: key, id, prompt, rows (speaker tags kept), models."""
    out = []
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        key = head.strip()
        if SKIP.match(key):
            continue
        m = re.search(r"^- id: `([^`]*)`", body, re.M)
        rows = [r.strip() for r in re.findall(r"^\s+\d+\.\s+(.*\S)\s*$", body, re.M)]
        models = re.findall(r"\bmw\d+\b", (re.search(r"^- models[^\n]*", body, re.M) or [""])[0])
        if rows:
            out.append({"key": key, "id": m.group(1) if m else None, "rows": rows, "models": models})
    return out


def lead_ids(path: Path) -> dict[tuple[str, str], str]:
    """(packet heading, topic key) -> store id, from the lead sample's `Source:` lines."""
    out, packet, key = {}, "", ""
    if not path.exists():
        return out
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("# "):
            packet = ln[2:]
        elif ln.startswith("## "):
            key = ln[3:].strip()
        elif ln.startswith("Source: `"):
            out[(packet, key)] = ln[9:].rstrip("`")
    return out


def _find(sample_dir: Path, lead: Path, data: dict) -> tuple[list[dict], list[str]]:
    rid = {}
    for a in data["answers"].values():
        for r in a["rows"]:
            rid[r["id"]] = (a["id"], a)
    for s in data["scenes"].values():
        for r in s["rows"]:
            rid[r["id"]] = (f"scene:{s['id']}", s)
        for r in s.get("notes") or []:
            rid[r["id"]] = (f"scene:{s['id']}", {"rows": s["notes"]})
    by_topic = {}
    for a in data["answers"].values():
        by_topic.setdefault(a["topic"].split("@")[0], []).append(a)
    lids, rows, missed = lead_ids(lead), [], []
    for f in sorted(sample_dir.glob("*/new.md")):
        word = PACKET_WORD.get(f.parent.name, f.parent.name.split("-")[0])
        for t in parse_new(f.read_text(encoding="utf-8")):
            sid = t["id"] or next((v for (p, k), v in lids.items() if word.lower() in p.lower() and k == t["key"]), None)
            hit = rid.get(sid)
            if not hit:   # a topic of a quest line is one per person: `topic.x@npc.<quest>.<person>`
                cand = [a for a in by_topic.get(t["key"], []) if a["topic"].lower().endswith("." + f.parent.name)]
                hit = (cand[0]["id"], cand[0]) if len(cand) == 1 else None
            if not hit:
                missed.append(f"{f.parent.name}/{t['key']}")
                continue
            stand = [r["id"] for r in hit[1]["rows"]]
            for n, txt in enumerate(t["rows"]):
                rows.append({"answer": hit[0], "row": stand[min(n, len(stand) - 1)], "status": "trial",
                             "label": f"{t['key']}: Opus written from scratch, row {n + 1} of {len(t['rows'])}",
                             "text": txt, "models": t["models"]})
    return rows, missed


def export(sample_dir: Path, source: str = "opus-sample", lead: Path = LEAD, manifest: Path | None = None,
           data: dict | None = None) -> tuple[int, list[str]]:
    manifest = de.TRIAL if manifest is None else manifest
    data = data or de.build(trial_path=Path("/nonexistent"))
    new, missed = _find(sample_dir, lead, data)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    keep = [r for r in de._jl(manifest) if r.get("source") != source] if manifest.exists() else []
    keep += [{**r, "source": source, "at": now} for r in new]
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    return len(new), missed


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    opt = lambda k, d: Path(argv[argv.index(k) + 1]) if k in argv else d  # noqa: E731
    src = argv[argv.index("--source") + 1] if "--source" in argv else "opus-sample"
    n, missed = export(Path(argv[0]), src, opt("--lead-sample", LEAD), opt("--manifest", None))
    print(f"{n} rows exported" + (f"; no standing row found for {', '.join(missed)}" if missed else ""))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
