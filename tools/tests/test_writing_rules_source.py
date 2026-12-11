"""The owner's writing rules reach dialogue from one source: owner-bar's bullets are tagged with ban ids, and the readers read the review bans whole."""
import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
BANS = yaml.safe_load((ROOT / ".claude/skills/dialogue-write/bans.yaml").read_text())
IDS = {b["id"].split("-")[0] for b in BANS}


def bullets():
    text = (ROOT / "story/design/owner-bar.md").read_text()
    sec = text.split("## People and talk", 1)[1].split("\n## ", 1)[0]
    out, cur = [], None
    for line in sec.split("\n"):
        if line.startswith("- "):
            cur = [line]
            out.append(cur)
        elif line.strip() and cur is not None:
            cur.append(line)
        else:
            cur = None
    return [" ".join(x).strip() for x in out]


def test_every_people_and_talk_bullet_is_tagged_with_known_ids():
    assert len(bullets()) > 30
    for b in bullets():
        m = re.search(r"\[([^\]]+)\]$", b)
        assert m, f"untagged bullet: {b[:80]}"
        if m.group(1) == "not a line rule":
            continue
        ids = [i.strip() for i in m.group(1).split(",")]
        assert all(re.fullmatch(r"B\d\d", i) for i in ids), b[:80]
        assert set(ids) <= IDS, f"{set(ids) - IDS} not in bans.yaml: {b[:80]}"


def test_readers_read_the_review_bans_whole_by_reference():
    step = (ROOT / ".claude/skills/text-review/SKILL.md").read_text()
    step = step.split("1. **The rules.**", 1)[1].split("2. **The slices.**", 1)[0]
    assert "People and talk" in step and "bans.yaml" in step and "`review`" in step
    for b in BANS:
        if b["detect"] == "review":
            assert b.get("rule") and b.get("bad") and b.get("good"), b["id"]
