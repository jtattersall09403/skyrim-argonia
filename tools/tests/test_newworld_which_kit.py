"""tools/newworld/which_kit.py: a place's kits, whether each exists, and the kit's own branch believed over main."""
import json
import subprocess

from tools.newworld import which_kit as w

REED = {"id": "reed", "name": "Reed", "kind": "family", "state": "planned", "look": "reed houses", "places": ["a"]}
CAVE = {"id": "cave", "name": "Cave", "kind": "family", "state": "planned", "look": "caves", "places": ["a", "b"]}
REC = {"name": "Eel Town", "what": "skins in a lake", "made": {"method": "kit", "kits": [{"kit": "reed", "part": "the walks"}, {"kit": "cave"}],
                                                              "pieces": ["eel-skin house"]}}


def repo(tmp_path):
    """Main says both kits are planned; the reed kit's own branch has it in work, with its pages."""
    at = tmp_path / "up"
    at.mkdir()
    g = lambda *a: subprocess.run(["git", "-C", str(at), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
    put = lambda p, t: ((at / p).parent.mkdir(parents=True, exist_ok=True), (at / p).write_text(t))
    g("init", "-q", "-b", "main")
    put("kits/register.json", json.dumps({"kits": [REED, CAVE]}))
    g("add", "."), g("commit", "-qm", "1")
    g("checkout", "-qb", "kits/id-reed")
    put("kits/register.json", json.dumps({"kits": [REED | {"state": "in work", "branch": "kits/id-reed", "folders": ["kits/reed"]}, CAVE]}))
    put("kits/reed/USE.md", "# reed")
    put("docs/identities/reed/requirements.md", "| part | n | who |\n|---|---|---|\n| plank walk | 2 | we make it | a, b |\n| mast | 1 | we make it | a-b |\n")
    g("add", "."), g("commit", "-qm", "2")
    g("checkout", "-q", "main"), g("checkout", "-qb", "build/salt")
    put("kits/register.json", json.dumps({"kits": [REED, CAVE, {"id": "salt", "kind": "city", "state": "in work", "branch": "build/salt"}]}))
    g("commit", "-qam", "3"), g("checkout", "-q", "main")
    subprocess.run(["git", "clone", "-q", str(at), str(tmp_path / "kits")], check=True)
    return tmp_path / "kits"


def test_a_kit_half_made_on_its_branch_is_used_and_one_not_begun_is_made(tmp_path):
    r = repo(tmp_path)
    kits = w.live(r)
    assert kits["reed"]["state"] == "in work" and kits["cave"]["ref"] == "origin/main"
    assert w.live(r, [{"id": "reed", "state": "taken in"}])["reed"]["state"] == "taken in"      # never set back
    assert w.live(r, [{"id": "reed", "state": "planned"}])["reed"]["state"] == "in work"
    assert kits["salt"]["ref"] == "origin/build/salt"                        # a place's kit that main has no row of yet
    said = "\n".join(w.answer("a", REC, kits, r))
    assert "reed: USE IT" in said and "origin/kits/id-reed:kits/reed/USE.md" in said
    assert "plank walk [we make it]" in said and "mast" not in said          # a-b is another place
    assert "cave: NOT BEGUN" in said and "SO: make cave first" in said and "eel-skin house" in said


def test_a_city_kit_of_the_family_is_offered_and_a_place_without_kits_is_told_how():
    kits = {"reed": REED | {"state": "taken in", "folders": ["kits/reed"]},
            "town": {"id": "town", "name": "T", "kind": "city", "state": "taken in", "look": "x", "places": ["t"], "family": ["reed"], "lends": ["its quays"]}}
    said = "\n".join(w.answer("a", REC | {"made": {"method": "kit", "kits": [{"kit": "reed"}]}}, kits, None))
    assert "may also lend: town: its quays" in said and "SO: no new kit" in said
    assert "NO KIT IN ITS DESIGN" in w.answer("z", {"name": "Z"}, kits, None)[-1]


def test_a_place_is_found_by_its_name():
    assert w.find("eel town", {"a": REC}) == "a" and w.find("nowhere", {"a": REC}) is None


def test_a_kit_under_the_bar_is_brought_up_with_the_place(tmp_path):
    r = repo(tmp_path)
    kits = w.live(r)
    said = "\n".join(w.answer("a", REC, kits, r))
    assert "SCORE: NEVER SCORED" in said and "AND: bring reed to 95" in said and "cave" not in said.split("AND:")[1]
    kits["reed"]["score"] = {"is": 84.4, "passed": 1, "of": 3, "at": "2027-01-01", "short": {"Hall": 70, "Loft": 84}, "unread": ["Den"]}
    said = "\n".join(w.answer("a", REC, kits, r))
    assert "84.4 of 100, 1 of 3" in said and "UNDER 95" in said and "Hall 70, Loft 84; never read: Den" in said and "AND:" in said
    kits["reed"]["score"] = {"is": 95.4, "passed": 2, "of": 3, "at": "2027-01-01", "short": {"Hall": 91}, "unread": []}
    said = "\n".join(w.answer("a", REC, kits, r))
    assert "1 NOT PASSED YET" in said and "UNDER 95" not in said and "AND:" in said
    kits["reed"]["score"] = {"is": 96, "passed": 3, "of": 3, "at": "2027-01-01", "short": {}, "unread": []}
    said = "\n".join(w.answer("a", REC, kits, r))
    assert "at the bar" in said and "AND:" not in said
