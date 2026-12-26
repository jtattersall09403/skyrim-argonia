"""The tracked ledgers merge by their rows' keys in every rebase, pull or cherry-pick (tooling/git_merge_setup.sh
registers the drivers .gitattributes names): two sides' rows are all kept, a row both sides wrote stands once."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}


def g(cwd, *a, check=True):
    return subprocess.run(["git", "-C", str(cwd), *a], check=check, capture_output=True, text=True, env=ENV)


def repo(tmp_path):
    g(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "tooling").mkdir()
    for f in ("ledgers.py", "jsonl_id_merge.py", "git_merge_setup.sh", "atlas_merge.py"):
        shutil.copy(REPO / "tooling" / f, tmp_path / "tooling" / f)
    shutil.copy(REPO / ".gitattributes", tmp_path / ".gitattributes")
    subprocess.run(["bash", "tooling/git_merge_setup.sh"], cwd=tmp_path, check=True, env=ENV)
    return tmp_path


def rows(*rs):
    return "".join(json.dumps(r) + "\n" for r in rs)


def put(root, path, text, msg):
    f = root / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)
    g(root, "add", "-A")
    g(root, "commit", "-qm", msg)


LEDGERS = {
    "docs/red-lessons.jsonl": lambda i, s: {"id": f"red-{i}", "key": f"k{i}", "state": s},
    "docs/rulings-index.jsonl": lambda i, s: {"id": f"r{i}", "rule": s},
    "docs/owner-items.jsonl": lambda i, s: {"kind": "item", "issue": 9, "k": i, "state": s},
    "docs/asks.jsonl": lambda i, s: {"slug": f"a{i}", "title": s},
    "docs/work-status.jsonl": lambda i, s: {"item": f"x{i}", "state": s, "at": f"t{i}"},
    "newworld/places/p1/timelog.jsonl": lambda i, s: {"at": f"t{i}", "what": s},
    "newworld/places/p1/footing_owed.jsonl": lambda i, s: {"id": f"p1.R{i}", "fault": "door sunk", "by": s},
    "newworld/places/p1/walk-faults.jsonl": lambda i, s: {"id": f"F{i}", "state": s},
}
EVENTS = ("work-status.jsonl", "timelog.jsonl")   # each line its own row


@pytest.mark.parametrize("ledger", LEDGERS)
def test_a_lanes_rebase_keeps_both_sides_rows_and_never_doubles_one(tmp_path, ledger):
    r = repo(tmp_path)
    row = LEDGERS[ledger]
    base = rows(row(1, "open"))
    put(r, ledger, base, "base")
    g(r, "checkout", "-qb", "lane")
    put(r, ledger, base + rows(row(3, "lane")), "lane: a row added")
    g(r, "checkout", "-q", "main")
    main = rows(row(2, "main")) if ledger.endswith(EVENTS) else rows(row(1, "closed"), row(2, "main"))
    put(r, ledger, base + main if ledger.endswith(EVENTS) else main, "main: row 1 moved on, a row added")
    g(r, "checkout", "-q", "lane")
    g(r, "rebase", "-q", "main")
    got = (r / ledger).read_text().splitlines()
    want = set((base + main if ledger.endswith(EVENTS) else main).splitlines()) | {json.dumps(row(3, "lane"))}
    assert set(got) == want and len(got) == len(set(got))
    assert subprocess.run(["python3", "tooling/ledgers.py", "check", ledger], cwd=r).returncode == 0


def test_the_owners_rulings_page_still_merges_by_lines(tmp_path):
    r = repo(tmp_path)
    put(r, "docs/owner-rulings.md", "row 1\n", "base")
    g(r, "checkout", "-qb", "lane")
    put(r, "docs/owner-rulings.md", "row 1\nlane row\n", "lane")
    g(r, "checkout", "-q", "main")
    put(r, "docs/owner-rulings.md", "row 1\nmain row\n", "main")
    g(r, "cherry-pick", "lane")
    assert set((r / "docs/owner-rulings.md").read_text().splitlines()) == {"row 1", "main row", "lane row"}


def test_form_ids_merge_by_key_and_one_key_given_two_ids_is_a_conflict(tmp_path):
    r = repo(tmp_path)
    f = "newworld/places/p1/formids.json"
    put(r, f, json.dumps({"ref:a": 1}, sort_keys=True) + "\n", "base")
    g(r, "checkout", "-qb", "lane")
    put(r, f, json.dumps({"ref:a": 1, "ref:c": 3}, sort_keys=True) + "\n", "lane")
    g(r, "checkout", "-q", "main")
    put(r, f, json.dumps({"ref:a": 1, "ref:b": 2}, sort_keys=True) + "\n", "main")
    g(r, "checkout", "-q", "lane")
    g(r, "rebase", "-q", "main")
    assert json.loads((r / f).read_text()) == {"ref:a": 1, "ref:b": 2, "ref:c": 3}
    g(r, "checkout", "-qb", "lane2", "main")
    put(r, f, json.dumps({"ref:a": 1, "ref:b": 7}, sort_keys=True) + "\n", "lane2 gives b another id")
    assert g(r, "rebase", "-q", "lane", check=False).returncode != 0


def test_two_agents_figures_for_one_place_merge_item_by_item(tmp_path):
    r = repo(tmp_path)
    f = "docs/place-progress/p1.json"

    def doc(at, **items):
        return json.dumps({"place": "p1", "at": at, "by": at, "items": {k: {"pct": v, "why": "w", "at": t} for k, (v, t) in items.items()}}, indent=1) + "\n"
    put(r, f, doc("1", talk=(10, "1"), law=(10, "1")), "base")
    g(r, "checkout", "-qb", "lane")
    put(r, f, doc("3", talk=(90, "3"), law=(10, "1")), "lane")
    g(r, "checkout", "-q", "main")
    put(r, f, doc("2", talk=(10, "1"), law=(80, "2"), doors=(100, "2")), "main")
    g(r, "checkout", "-q", "lane")
    g(r, "rebase", "-q", "main")
    got = json.loads((r / f).read_text())
    assert got["at"] == "3" and {k: v["pct"] for k, v in got["items"].items()} == {"talk": 90, "law": 80, "doors": 100}


def test_the_drivers_are_registered_by_the_landing_and_the_lane_check():
    assert '"$here/git_merge_setup.sh"' in (REPO / "tooling/land.sh").read_text()
    gate = (REPO / "tooling/land_gate.py").read_text()
    assert "git_merge_setup.sh" in gate and '"ledgers one row a key"' in gate
    attrs = (REPO / ".gitattributes").read_text().splitlines()
    unions = [ln.split()[0] for ln in attrs if ln.endswith("merge=union") and "newworld/built/" not in ln]   # a place's edits: one row an edit
    assert unions == ["docs/owner-rulings.md", "docs/design/process-history.md"]   # two pages of prose; every JSON ledger merges by its rows' keys, never by lines
