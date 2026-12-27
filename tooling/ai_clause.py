"""Every dependency's AI clause, read from its live page, cached, and written onto its row.

A mod whose author forbids use with AI is never used: this project is written by AI agents and ships AI-made music.
Each row of mods/dependencies.json carries `ai_clause` (the finding) and `ai_clause_evidence` (when and how it was
read, and the author's exact words or "none found"). The check below is what the gate runs on the file.

    python tooling/ai_clause.py scan     # read every row's page (cached per page and day; resumable), print hits
    python tooling/ai_clause.py apply    # write each cached finding onto its row in mods/dependencies.json
    python tooling/ai_clause.py check    # fail if a row lacks dated evidence

A Nexus row is read through the Nexus API (v1 description and summary): its AI words and, as `permissions_evidence`,
every description line about permissions (upload, modify, convert, assets, use in other mods or as a dependency,
credits, donation points, licence). The permissions panel and pinned posts cannot be read by a tool: the site answers
HTTP 403 to fetches and a Cloudflare challenge to a real browser, and the API (v1 and v2 GraphQL) has no
permissions field and no pinned-post lookup by mod. So each row's `panel` says it is the owner's to read, from
docs/research/licences-reading-list.md, until he quotes it; his quoted words replace that text. A GitHub row is read
from its README and LICENSE. Our own rows (built) need no read. The API key is NEXUS_API_KEY in ~/.argonia/secrets.env.

A permission attributed to the owner or to an author must cite where it is recorded: every date the permission
fields tie to the owner must be a date docs/owner-rulings.md records, and an author's grant must cite an owner
ruling or an issue (#n). An invented basis fails the check.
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
RULINGS = REPO / "docs" / "owner-rulings.md"
REGISTER = REPO / "mods" / "sourcing-register.json"
PANEL_UNREAD = ("owner to read: the page refuses automated reading (HTTP 403; a Cloudflare challenge to a browser) "
                "and the API has no permissions field; listed in docs/research/licences-reading-list.md")
PERM_RE = re.compile(r"permission|permitted|allowed|upload|redistribut|re-?releas|free to use|feel free to (use|include)|"
                     r"(use|include)[^.]{0,40}\b(in|for|with) (your|other|their) (own )?(mod|project|file)|"
                     r"credit (me|is|the|must|would)|give (me )?credit|ask (me|first|for)|contact me (before|for|if)|"
                     r"licen[cs]e|donation|modders?.? ?resource|\bAI\b", re.I)
OWNER_DATE = re.compile(r"owner\W{0,3}s?[^.;]{0,80}?(\d{4}-\d\d-\d\d)|(\d{4}-\d\d-\d\d)[^.;]{0,40}?owner", re.I)
AUTHOR_GRANT = re.compile(r"author'?s? (written )?(grant|permission) (is )?(held|given|obtained)|"
                          r"permission (held|given|obtained) from (its|the) author|permission from its author", re.I)
PERM_FIELDS = ("permission_summary", "permission_evidence", "ai_clause", "licence", "permission",
               "permission_condition", "notes")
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


def basis_faults(items: list[dict], rulings: str) -> list[str]:
    """Faults: a permission tied to the owner on a date no ruling records, or an author's grant with no citation."""
    faults = []
    for e in items:
        rid = e.get("id") or e.get("name", "?")
        for k in PERM_FIELDS:
            t = str(e.get(k) or "")
            for m in OWNER_DATE.finditer(t):
                d = m.group(1) or m.group(2)
                if d not in rulings:
                    faults.append(f"{rid}: {k} ties a permission to the owner on {d}, which docs/owner-rulings.md does not record")
            if AUTHOR_GRANT.search(t) and not re.search(r"#\d+|owner-rulings|ruling", t):
                faults.append(f"{rid}: {k} claims an author's permission without citing where it is recorded")
    return faults


def perm_faults(rows: list[dict]) -> list[str]:
    """Faults: a Nexus or GitHub row without dated permissions evidence (description lines and the panel's status)."""
    faults = []
    for r in rows:
        if "built" in r.get("source", {}):
            continue
        ev = r.get("permissions_evidence")
        if not isinstance(ev, dict) or not DATE_RE.match(str(ev.get("read", ""))):
            faults.append(f"{r.get('id', '?')}: no dated permissions_evidence")
            continue
        d, p = ev.get("description_lines"), ev.get("panel")
        if not (d == "none found" or (isinstance(d, list) and all(isinstance(x, str) and x for x in d))):
            faults.append(f"{r['id']}: permissions_evidence.description_lines must be \"none found\" or quoted lines")
        if not (str(p).startswith("owner to read") or p == "none (not a Nexus page)" or (isinstance(p, list) and p)):
            faults.append(f"{r['id']}: permissions_evidence.panel must be quoted or marked for the owner to read")
    return faults


def perm_lines(text: str) -> list[str]:
    text = re.sub(r"<br\s*/?>|\[/?[a-z]+(=[^\]]*)?\]|<[^>]+>", "\n", text or "")
    out = []
    for line in text.splitlines():
        s = " ".join(line.split())
        if s and PERM_RE.search(s) and s[:400] not in out:
            out.append(s[:400])
    return out[:12]


def _key() -> str:
    for line in (Path.home() / ".argonia/secrets.env").read_text().splitlines():
        if line.startswith("NEXUS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("no NEXUS_API_KEY")


def _get(url: str, body: dict | None = None):
    h = {"apikey": _key(), "User-Agent": "mod-list-reader/1.0", "Content-Type": "application/json"}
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
        body = (d.get("summary") or "") + "\n" + (d.get("description") or "")
        q = hits(body)
        return {"read": today, "method": f"Nexus API v1 description and summary of {g}/{m}", "quote": q or "none found",
                "permissions": {"read": today, "method": f"Nexus API v1 description of {g}/{m}",
                                "description_lines": perm_lines(body) or "none found", "panel": PANEL_UNREAD}}
    if "github" in s:
        text = ""
        for f in ("README.md", "LICENSE"):
            p = subprocess.run(["gh", "api", f"repos/{s['github']}/contents/{f}", "-H",
                                "Accept: application/vnd.github.raw"], capture_output=True, text=True)
            text += p.stdout if p.returncode == 0 else ""
        q = hits(text)
        return {"read": today, "method": f"GitHub {s['github']} README and LICENSE", "quote": q or "none found",
                "permissions": {"read": today, "method": f"GitHub {s['github']} README and LICENSE",
                                "description_lines": perm_lines(text) or "none found",
                                "panel": "none (not a Nexus page)"}}
    if "built" in s:
        return {"read": today, "method": "our own work", "quote": "none found"}
    return {"read": today, "method": "manual: no page to read automatically", "quote": None}


def scan() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    for r in json.loads(DEPS.read_text())["mods"]:
        c = CACHE / f"{r['id']}.json"
        f = json.loads(c.read_text()) if c.exists() else None
        if f is None or ("permissions" not in f and "built" not in r.get("source", {})
                         and ("nexus" in r.get("source", {}) or "github" in r.get("source", {}))):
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
            f = json.loads(c.read_text())
            perm = f.pop("permissions", None)
            if not isinstance(r.get("ai_clause_evidence"), dict):  # a judged row keeps its judged reading
                r["ai_clause_evidence"] = f
            if perm and not isinstance((r.get("permissions_evidence") or {}).get("panel"), list):
                r["permissions_evidence"] = perm  # never overwrite the owner's quoted panel
    DEPS.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


LIST = REPO / "docs" / "research" / "licences-reading-list.md"
# The mods we lean on most, in order: the place sources and asset packs the new world is built from.
FIRST = ["king-of-the-murkmire", "bmv", "tropical-skyrim-sse", "gkb-green-trees", "journey-to-baan-malur",
         "xanmeer-tileset", "nyhus", "wyrmstooth", "morrowind-hlaalu-architecture", "ayleid-ruins-building-kit",
         "htbm", "ships-and-boats-of-tamriel", "incaendo-banner-resource", "harvestables", "tropical-lands-assets"]
CANDIDATE_DOCS = ["docs/research/magic/PROPOSAL.md", "docs/design/appearances.md", "docs/research/new-art/PROPOSAL.md",
                  "docs/research/new-art/need/nexus-test-b.md"]
# The candidates the proposals would adopt ({"game/id": name}), read now; the rest when a candidate is chosen.
ADOPT_FILE = REPO / "docs" / "research" / "licences-adopt.json"
LOOK = {"king-of-the-murkmire": "the panel's 'Asset use' and 'Use in other mods' lines, and any pinned post on AI "
                                "or addons",
        "bmv": "any terms at all on the ModDB page or in its readme (none could be read)"}
LOOK_DEFAULT = "the panel's 'Asset use' and 'Use in other mods / as a dependency' lines; any pinned post on AI"


def _url(r: dict) -> str:
    s = r.get("source", {})
    if "nexus" in s:
        return f"https://www.nexusmods.com/{s['nexus']}/mods/{s['mod']}?tab=description"
    if "github" in s:
        return f"https://github.com/{s['github']}"
    return s.get("origin", "")


def _held(r: dict) -> str:
    d = (r.get("permissions_evidence") or {}).get("description_lines")
    if not isinstance(d, list):
        return "nothing: the description states no terms"
    return " / ".join(x.replace("|", "/") for x in d[:2])[:160]


def reading_list() -> None:
    """Write the owner's reading list: the pages whose permissions panel only a person can read."""
    rows = [r for r in json.loads(DEPS.read_text())["mods"] if "built" not in r.get("source", {})]
    by = {r["id"]: r for r in rows}
    weight = {}
    for r in rows:
        p = subprocess.run(["git", "-C", str(REPO), "grep", "-c", "-w", "-F", r["id"], "--", "newworld", "plugin",
                            "infra"], capture_output=True, text=True).stdout
        weight[r["id"]] = sum(int(x.rsplit(":", 1)[1]) for x in p.splitlines() if ":" in x)
    held = {(r["source"].get("nexus"), r["source"].get("mod")) for r in rows if "nexus" in r["source"]}
    cands = []
    for doc in CANDIDATE_DOCS:
        t = (REPO / doc).read_text() if (REPO / doc).exists() else ""
        for g, m in re.findall(r"nexusmods\.com/(skyrimspecialedition|skyrim)/mods/(\d+)", t):
            if (g, int(m)) not in held and (g, m, doc) not in cands:
                cands.append((g, m, doc))
    adopt = json.loads(ADOPT_FILE.read_text()) if ADOPT_FILE.exists() else {}
    where = {f"{g}/{m}": d for g, m, d in cands}
    now = [(*k.split("/"), where.get(k, "docs/design/appearances.md")) for k in adopt]
    later = [c for c in cands if f"{c[0]}/{c[1]}" not in adopt]
    L = ["# Mod permissions to glance at (the owner's reading list)", "",
         "**First, a correction.** Our records said we used King of the Murkmire on a permission you held from its "
         "author since 24 September, and you were told so in #93 and #94; no such permission is recorded anywhere. "
         "What is true is your ruling of 24 November (#94): use it as planned in this private, unpublished project, "
         "and ask its author before publishing, since the author writes \"if you want to make an addon, please don't "
         "make use of AI in it at all\". Nothing in the work changes, and the records now say this.", "",
         "**What to do.** Open each page below and read its Permissions and credits panel (and any pinned post). "
         "Reply on the issue with one line per mod: \"fine\", \"not fine: <the words>\" or \"unclear: <the "
         "words>\". A tool cannot read these panels: the sites refuse automated reading, and the Nexus API gives "
         "only the description, which we have read.", "",
         "## The mods the new world is built from", "",
         "| # | Mod | Look for | We already hold |", "|---|---|---|---|"]
    for i, k in enumerate([k for k in FIRST if k in by], 1):
        r = by[k]
        L.append(f"| {i} | [{r.get('name') or k}]({_url(r)}) | {LOOK.get(k, LOOK_DEFAULT)} | {_held(r)} |")
    L += ["", "## The candidates the proposals would adopt", "",
          "| Mod | Named in | Look for |", "|---|---|---|"]
    L += [f"| [{adopt[f'{g}/{m}']}](https://www.nexusmods.com/{g}/mods/{m}?tab=description) | {d} | {LOOK_DEFAULT} |"
          for g, m, d in now]
    L += ["", "---", "", "Below this line nothing needs reading now.", "",
          "## Other candidates (read only if one is chosen)", "", "| Page | Named in |", "|---|---|"]
    L += [f"| https://www.nexusmods.com/{g}/mods/{m}?tab=description | {d} |" for g, m, d in later]
    L += ["", "## The rest of our dependencies, most used first", "", "| Mod | Page | We already hold |",
          "|---|---|---|"]
    for r in sorted((r for r in rows if r["id"] not in FIRST), key=lambda r: -weight[r["id"]]):
        L.append(f"| {r.get('name') or r['id']} | {_url(r)} | {_held(r)} |")
    L += ["", f"Written by `python tooling/ai_clause.py reading-list` on {dt.date.today().isoformat()}; the adopted "
          "candidates come from docs/research/licences-adopt.json."]
    LIST.write_text("\n".join(L) + "\n")


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "scan":
        scan()
    elif cmd == "apply":
        apply()
    elif cmd == "reading-list":
        reading_list()
    rows = json.loads(DEPS.read_text())["mods"]
    faults = check_rows(rows) + perm_faults(rows) + basis_faults(
        rows + json.loads(REGISTER.read_text()), RULINGS.read_text())
    for f in faults:
        print(f)
    return 1 if (faults and cmd == "check") else 0


if __name__ == "__main__":
    sys.exit(main())
