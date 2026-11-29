"""Every dependency's AI clause, read from its live page, cached, and written onto its row.

A mod whose author forbids use with AI is never used: this project is written by AI agents and ships AI-made music.
Each row of mods/dependencies.json carries `ai_clause` (the finding) and `ai_clause_evidence` (when and how it was
read, and the author's exact words or "none found"). The check below is what the gate runs on the file.

    python tooling/ai_clause.py scan     # read every row's page (cached per page and day; resumable), print hits
    python tooling/ai_clause.py apply    # write each cached finding onto its row in mods/dependencies.json
    python tooling/ai_clause.py check    # fail if a row lacks dated evidence

A Nexus row is read through the Nexus API (v1 description, v2 summary): the mod page itself refuses automated
fetches (HTTP 403), so its permissions panel and sticky posts are read by hand where the description is silent and
the row's licence is unclear. A GitHub row is read from its README and LICENSE. Our own rows (built) need no read.
The API key is NEXUS_API_KEY in ~/.argonia/secrets.env.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEPS = REPO / "mods" / "dependencies.json"
CACHE = Path.home() / ".argonia" / "state" / "ai_clause"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
AI_RE = re.compile(r"(?<![A-Za-z])(A\.?I\.?)(?![A-Za-z])")
AI_WORDS = re.compile(r"artificial intelligence|machine.learning|chat ?gpt|midjourney|stable diffusion|"
                      r"generative|neural net|\bLLM", re.I)


def check_rows(rows: list[dict]) -> list[str]:
    """Faults: a row without dated evidence of its AI clause (a page read with quoted words or "none found")."""
    faults = []
    for r in rows:
        ev = r.get("ai_clause_evidence")
        rid = r.get("id", "?")
        if not r.get("ai_clause"):
            faults.append(f"{rid}: no ai_clause")
        if not isinstance(ev, dict):
            faults.append(f"{rid}: no ai_clause_evidence")
            continue
        if not DATE_RE.match(str(ev.get("read", ""))):
            faults.append(f"{rid}: ai_clause_evidence.read is not a date")
        if not ev.get("method"):
            faults.append(f"{rid}: ai_clause_evidence.method missing")
        q = ev.get("quote")
        if not (q == "none found" or (isinstance(q, list) and q and all(isinstance(x, str) and x for x in q))):
            faults.append(f"{rid}: ai_clause_evidence.quote must be \"none found\" or the author's words")
        elif q != "none found" and r.get("ai_clause", "").startswith("none"):
            faults.append(f"{rid}: words quoted but ai_clause says none")
        if r.get("ai_clause", "").startswith("forbids") and r.get("required", True) and not r.get("refused"):
            faults.append(f"{rid}: its author forbids AI use, so it may not be used")
    return faults


def _key() -> str:
    for line in (Path.home() / ".argonia/secrets.env").read_text().splitlines():
        if line.startswith("NEXUS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("no NEXUS_API_KEY")


def _get(url: str, body: dict | None = None):
    h = {"apikey": _key(), "User-Agent": "argonia-stack/0.2", "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=h)
    return json.load(urllib.request.urlopen(req, timeout=60))


def hits(text: str) -> list[str]:
    text = re.sub(r"<br\s*/?>|\[/?[a-z]+(=[^\]]*)?\]", " ", text or "")
    out = []
    for sent in re.split(r"(?<=[.!?\n])\s+", text):
        s = " ".join(sent.split())
        if s and (AI_RE.search(s) or AI_WORDS.search(s)) and s not in out:
            out.append(s[:400])
    return out


def read_row(r: dict) -> dict:
    s = r.get("source", {})
    today = dt.date.today().isoformat()
    if "nexus" in s:
        g, m = s["nexus"], s["mod"]
        d = _get(f"https://api.nexusmods.com/v1/games/{g}/mods/{m}.json")
        q = hits((d.get("summary") or "") + "\n" + (d.get("description") or ""))
        return {"read": today, "method": f"Nexus API v1 description and summary of {g}/{m}", "quote": q or "none found"}
    if "github" in s:
        text = ""
        for f in ("README.md", "LICENSE"):
            p = subprocess.run(["gh", "api", f"repos/{s['github']}/contents/{f}", "-H",
                                "Accept: application/vnd.github.raw"], capture_output=True, text=True)
            text += p.stdout if p.returncode == 0 else ""
        q = hits(text)
        return {"read": today, "method": f"GitHub {s['github']} README and LICENSE", "quote": q or "none found"}
    if "built" in s:
        return {"read": today, "method": "our own work", "quote": "none found"}
    return {"read": today, "method": "manual: no page to read automatically", "quote": None}


def scan() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    for r in json.loads(DEPS.read_text())["mods"]:
        c = CACHE / f"{r['id']}.json"
        if c.exists():
            f = json.loads(c.read_text())
        else:
            try:
                f = read_row(r)
            except Exception as e:  # one bad page never stops the scan; rerun picks it up
                print(f"{r['id']}: error {e}", file=sys.stderr)
                continue
            c.write_text(json.dumps(f, indent=1))
        if f["quote"] != "none found":
            print(f"{r['id']}: {f['quote']}")


def apply() -> None:
    d = json.loads(DEPS.read_text())
    for r in d["mods"]:
        c = CACHE / f"{r['id']}.json"
        if c.exists() and json.loads(c.read_text()).get("quote"):
            r["ai_clause_evidence"] = json.loads(c.read_text())
    DEPS.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "scan":
        scan()
    elif cmd == "apply":
        apply()
    faults = check_rows(json.loads(DEPS.read_text())["mods"])
    for f in faults:
        print(f)
    return 1 if (faults and cmd == "check") else 0


if __name__ == "__main__":
    sys.exit(main())
