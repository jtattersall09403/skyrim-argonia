"""tooling/place_progress.py: each place's two figures from what was stated, nothing guessed, and the tick's reading."""
import json
import subprocess
import time
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import place_progress as P  # noqa: E402

NOW = 1798150000.0


def _row(k, place="a", **items):
    return {"at": P.iso(NOW + k * 1200), "place": place, "items": {**dict.fromkeys(P.GROUP), **items}}


def test_the_built_place_is_buildings_furnishing_and_dressing_alone_and_everything_else_is_the_rest():
    assert [k for k, g in P.GROUP.items() if g == "built"] == ["outside", "rooms", "furnishing", "dressing"]
    assert {k: b for k, (_, b) in P.GROUPS.items()} == {"built": 90, "rest": 100}
    its = {**dict.fromkeys(P.GROUP, 100), "outside": 90, "rooms": 90, "furnishing": 60, "dressing": 80}
    assert P.figures(its) == {"built": 80, "rest": 100}                        # people and quests never lift a building
    assert P.figures({**its, "furnishing": 100, "dressing": 86})["built"] == 89    # each of the four reaches 90 by itself
    unsaid = {**its, "furnishing": 90, "dressing": None}
    assert P.figures(unsaid)["built"] == 89 and P.under(unsaid, "built")[1] == ["Dressing of streets and open spaces"]
    assert P.figures({**unsaid, "dressing": "none"})["built"] == 90            # a cave has no streets


def test_an_old_rows_street_figure_is_read_as_dressing_and_its_buildings_get_their_own_back():
    was = {"place": "gideon", "items": {"outside": 48, "rooms": 98, "furnishing": 63}}
    assert P.row_items(was) == {"outside": 90, "rooms": 98, "furnishing": 63, "dressing": 48}
    assert P.row_items({**was, "place": "a"})["outside"] == 48
    assert P.row_items({**was, "items": {**was["items"], "dressing": 50}})["outside"] == 48


def test_a_place_the_owner_leaves_as_it_is_owes_nothing_and_holds_no_update_up():
    p = {"id": "a", "name": "Aa", "owner": ["x"], "as_is": "leave it"}
    assert P.flat([_row(k, furnishing=10) for k in range(4)], [p], now=NOW) == []
    r = {"id": "a", "name": "Aa", "as_is": True, "built": 10, "rest": 10, "items": {k: {"pct": 10} for k in P.GROUP}, "main_items": {}}
    assert P.first_update([r], {"c"}, ["c"]).startswith("first update: GO")
    b = P.board([r], [], NOW)["places"][0]
    assert b["as_is"] and not b["quiet"] and b["built"] == 10                  # its line stays in the charts


def test_an_unknown_item_adds_nothing_and_none_is_left_out():
    full = dict.fromkeys(P.GROUP, 100)
    assert P.figures({**full, "talk": "none"})["rest"] == 100
    assert P.figures({**full, "talk": None})["rest"] == round(1400 / 15, 1)
    assert P.figures({**full, "rooms": None})["built"] == 75
    assert P.figures(dict.fromkeys(P.GROUP)) == {"built": None, "rest": None}


def test_an_old_rows_two_figures_come_from_the_items_it_holds_and_nothing_is_invented():
    old = {"at": P.iso(NOW), "place": "a", "pct": 92.7, "items": {
        "outside": 88, "rooms": 98, "furnishing": 90, "people": 95, "talk": 100, "stock": 95, "quests": 100, "ground": 90,
        "build": 90, "records": 98, "game": 67, "law": "none"}}
    its = P.row_items(old)
    assert "game" not in its and (its["main"], its["machine"]) == (100, 50) and "routines" not in its
    assert P.figures(its) == {"built": 89, "rest": round((95 + 100 + 95 + 100 + 90 + 90 + 98 + 100 + 50) / 9, 1)}
    r = {"id": "a", "name": "A", "built": 92, "rest": 50, "items": {k: {"pct": 50, "why": "w"} for k in P.GROUP}}
    b = P.board([r], [old, {"at": P.iso(NOW - 60), "place": "a", "pct": 95, "stated": "a note"}], NOW + 60)
    first, last = b["places"][0]["points"]                                     # the noted figure has no items: not drawn
    keys = [i["key"] for i in b["items"]]
    assert first["built"] == 89 and first["items"][keys.index("routines")] == "-" and last["items"][keys.index("routines")] == 50


def test_a_work_log_gives_only_the_numbers_under_its_per_cent_column():
    log = ("| Item | Per cent | Missing |\n|---|---:|---|\n| 1. The mine | 80 | 12 |\n| 2. The pans | 90 | |\n| 3. Hall | | 5 |\n"
           "\n| Room | Before | After |\n|---|---|---|\n| Home | 15 % | 22 % |\n\n| Kind | Item | % |\n|-|-|-|\n| space | yard | 70 |\n"
           "| room | den | not marked |\n")
    assert P.log_per_cents(log) == [80, 90, 70]
    assert P.log_per_cents(log, rows="mine") == [80] and P.log_per_cents(log, but="mine|yard") == [90]


def test_a_built_place_at_its_bar_is_left_alone_and_one_under_it_is_owed_once_it_stops_moving():
    known = [{"id": "a", "name": "Aa", "owner": ["agent x"]}, {"id": "b", "name": "Bb", "owner": ["y"]},
             {"id": "c", "name": "Cc", "owner": ["z"]}]
    done = {k: 100 for k, g in P.GROUP.items() if g == "rest"}
    at90 = dict(outside=90, rooms=90, furnishing=90, dressing=90)
    rows = [_row(k, **{**at90, "furnishing": 60 + k, **done}) for k in range(3)]
    assert P.flat(rows, known, now=NOW) == []                                  # moving
    rows += [_row(k, **{**at90, "furnishing": 62, **done}) for k in (3, 4)]
    rows += [_row(k, "b", **at90, **done) for k in range(4)] + [_row(k, "c", **{**at90, "outside": 80}, **done) for k in range(4)]
    line, under = P.flat(rows, known, now=NOW)
    assert under.startswith("place Cc, the built place: 87.5 of 90")            # no place is finished under its bar
    assert not any("built_done" in p for p in P.places())
    assert line.startswith("place Aa, the built place: 83.0 of 90, flat for 3 rows") and "Furnishing and dressing of the rooms 62" in line
    assert "owner agent x" in line and "Buildings outside" not in line


def test_everything_else_under_a_hundred_is_owed_at_every_reading_with_its_short_items_by_name():
    known = [{"id": "a", "name": "Aa", "owner": ["x"]}]
    full = dict.fromkeys(P.GROUP, 100)
    line, = P.flat([_row(0, **{**full, "routines": 33, "talk": None, "law": "none"})], known, now=NOW)
    assert line.startswith("place Aa, everything else: ") and "flat" not in line
    assert "items under 100: Routines and beds 33; not known: Dialogue;" in line and "Law" not in line
    assert P.flat([_row(0, **full)], known, now=NOW) == []
    line, = P.flat([_row(k, **{**full, "people": 95}) for k in range(3)], known, now=NOW)
    assert "flat for 3 rows" in line and "People 95" in line


def test_rows_are_only_added_and_two_readings_close_together_are_one(tmp_path, monkeypatch):
    f = tmp_path / "h.jsonl"
    f.write_text(json.dumps({"at": P.iso(NOW - 60), "place": "a", "pct": 95, "stated": "a note"}) + "\n")
    monkeypatch.setattr(P, "read_all", lambda: [{"id": "a", "items": {"outside": {"pct": 50}, "talk": {"none": True}}}])
    before = f.read_text()
    assert P.collect(NOW, f, fetch=False)[1] == 1 and P.collect(NOW + 60, f, fetch=False)[1] == 0
    assert P.collect(NOW + 1200, f, fetch=False)[1] == 1
    assert f.read_text().startswith(before) and P.load(f)[-1]["items"] == {"outside": 50, "talk": "none"}
    assert P.load(f)[-1]["built"] == 50 and P.load(f)[-1]["rest"] is None


def test_set_keeps_the_other_items_and_refuses_an_item_without_a_reason(tmp_path):
    d = tmp_path / "docs" / "place-progress"
    d.mkdir(parents=True)
    (d / "places.json").write_text('[{"id": "a"}]')
    P.set_items("a", ["outside=80", "roofs left"], "me", "", NOW, tmp_path)
    got = P.set_items("a", ["talk=none", "nobody there"], "me", "x.md:3", NOW + 5, tmp_path)
    assert got["items"]["outside"]["pct"] == 80 and got["items"]["talk"]["none"] and got["at"] == P.iso(NOW + 5)
    assert P.stated("a", [tmp_path])["by"] == "me"
    got = P.set_items("a", ["rooms=done", "all in", "people=done", "all there"], "me", "", NOW + 6, tmp_path)["items"]
    assert (got["rooms"]["pct"], got["people"]["pct"]) == (90, 100)            # done with no number is its own bar
    for bad in (["outside=80"], ["outside=101", "x"], ["roof=5", "x"], ["machine=100", "x"], ["outside=92", "rooms=95", "why"]):
        with pytest.raises(SystemExit):
            P.set_items("a", bad, "me", "", NOW, tmp_path)


def test_two_agents_stating_one_place_in_two_worktrees_both_stand(tmp_path):
    for r, at, items in (("x", 5, {"talk": (50, 1), "law": (90, 5)}), ("y", 3, {"talk": (80, 3), "law": (10, 0)})):
        d = tmp_path / r / "docs" / "place-progress"
        d.mkdir(parents=True)
        (d / "a.json").write_text(json.dumps({"place": "a", "at": P.iso(NOW + at), "by": r, "items": {
            k: {"pct": v, "why": "w", "at": P.iso(NOW + t)} for k, (v, t) in items.items()}}))
    got = P.stated("a", [tmp_path / "x", tmp_path / "y"])
    assert (got["by"], got["items"]["talk"]["pct"], got["items"]["law"]["pct"]) == ("x", 80, 90)


def test_the_page_shows_a_chart_a_figure_and_needs_no_hover():
    page = (Path(P.__file__).parent / "projection_page.html").read_text()
    code = page[page.index("// each place's two figures"):page.index("async function livePlaces")]
    assert 'id="pl-built"' in page and 'id="pl-rest"' in page and "s.onclick" in code
    assert not any(w in code for w in ("pointermove", "pointerover", "mouse", 'title="'))


def test_every_place_file_names_a_known_place_and_gives_each_item_its_reason():
    root = Path(P.__file__).resolve().parents[1]
    ids = [p["id"] for p in P.places(root)]
    assert len(ids) == len(set(ids))
    for f in (root / "docs" / "place-progress").glob("*.json"):
        d = json.loads(f.read_text())
        if f.name == "places.json":
            continue
        assert f.stem == d["place"] in ids
        for k, v in d["items"].items():
            assert k in P.GROUP and k not in P.MEASURED and v["why"].strip() and (v.get("none") or 0 <= v["pct"] <= 100), (f.name, k)


def test_a_run_of_one_reading_is_drawn_from_its_ends():
    pts = [{"t": i, "pct": p} for i, p in enumerate([1, 1, 1, 2, 2])]
    assert [q["t"] for q in P.thin(pts)] == [0, 2, 3, 4]


def test_an_owner_is_a_role_and_the_lead_s_one_file_says_who_holds_it(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "ROLES", tmp_path / "roles.json")
    monkeypatch.setattr(P, "TRANSCRIPTS", tmp_path)
    assert "nobody" in P.owner_words(["people"])
    a = "a0123456789abcdef"
    P.ROLES.write_text(f'{{"people": "deliver {a}", "lead": "lead"}}')
    assert P.owner_words(["people", "lead"]) == f"people (deliver {a}), lead"
    d = tmp_path / "p" / "s" / "subagents"
    d.mkdir(parents=True)
    (d / f"agent-{a}.jsonl").write_text("{}")
    at = (d / f"agent-{a}.jsonl").stat().st_mtime
    assert "quiet" not in P.owner_words(["people"], at + 60)
    assert "quiet 2.0 h" in P.owner_words(["people"], at + 7200)


def test_a_figure_stated_on_a_branch_stands_beside_main_s(tmp_path, monkeypatch):
    def git(*a):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)

    def state(pct, at):
        f = tmp_path / "docs" / "place-progress" / "a.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"place": "a", "at": P.iso(at), "by": "x", "items": {
            k: {"pct": pct, "why": "w", "at": P.iso(at)} for k in ("outside", "rooms", "furnishing", "dressing")}}))
        git("add", "-A")
        git("commit", "-qm", "s")
    git("init", "-q", "-b", "main")
    state(70, NOW - 7200)
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("checkout", "-qb", "fort-next")
    state(80, NOW - 3600)
    on = P.branch_copies(["a", "b"], tmp_path)["a"]
    monkeypatch.setattr(P, "game", lambda p: {k: {"pct": 0, "why": ""} for k in P.MEASURED})
    p = {"id": "a", "name": "Aa", "owner": ["lead"]}
    r = P.reading(p, [], on)
    assert (r["built"], r["on_main"]["built"], r["ahead"]["built"]) == (80, 70, ["fort-next"])
    row = P.row_of(r, P.iso(NOW))
    assert P.board([r], [], NOW)["places"][0]["points"][-1]["m"] == row["on_main"]
    line = P.flat([row] * 3, [p], {"a": r}, NOW)[0]
    assert "main's own copy says 70.0, the newer is on fort-next" in line

def test_a_branch_that_changed_a_place_in_the_hour_and_stated_nothing_is_said_with_whose_it_is(tmp_path):
    """The owner, 2026-12-25: "Progress lines look flat everywhere. Aren't lanes/sessions/agents updating them"."""
    def git(*a, at=0.0):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True,
                       env={"PATH": "/usr/bin:/bin", "GIT_COMMITTER_DATE": f"@{int(at)} +0000", "GIT_AUTHOR_DATE": f"@{int(at)} +0000"})

    def change(place, at):
        f = tmp_path / "newworld" / "places" / place / "place.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(str(at))
        git("add", "-A")
        git("commit", "-qm", "c", at=at)
    now = time.time()
    git("init", "-q", "-b", "main")
    change("a", now - 9000)
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("checkout", "-qb", "thorn-next")
    change("a", now - 600)
    change("b", now - 300)
    got = P.moving(now, tmp_path)
    assert list(got) == ["thorn-next"] and sorted(got["thorn-next"][1]) == ["a", "b"]
    known = [{"id": i, "name": i.upper(), "owner": ["lead"]} for i in "ab"]
    said = [{"id": "a", "name": "A", "stated_at": P.iso(now - 7200)}, {"id": "b", "name": "B", "stated_at": P.iso(now - 60)}]
    line, = P.unstated(said, got, known, now)
    assert line.startswith("unstated: thorn-next: it changed A in the last hour") and "tell lead" in line
    assert "tell a221071a02f735011" in P.unstated(said, got, known, now, {"thorn-next": "a221071a02f735011"})[0]
    said[0]["stated_at"] = P.iso(now - 60)
    assert P.unstated(said, got, known, now) == []


def test_what_the_files_count_stands_under_each_figure_with_what_it_was(tmp_path):
    (tmp_path / "furnish-density-a.json").write_text(json.dumps({"One": {"under": []}, "Two": {"under": ["floor"]}, "Three": {"under": []}}))
    d = tmp_path / "newworld" / "places" / "a"
    d.mkdir(parents=True)
    (d / "walk-faults.jsonl").write_text('{"state": "open"}\n{"state": "cured"}\n')
    n = P.counts("a", tmp_path, tmp_path, ["a: 4 finding(s) of main's, owed by", "ab: 9 finding(s)", "a: 1 finding(s) of main's"])
    assert n["rooms"][:2] == [2, 3] and (n["main"], n["walk"]) == (5, 1)
    got = P.live_words(n, {"at": "2026-12-25T09:10:00Z", "n": {"rooms": [1, 3, "x"], "main": 7, "walk": 1}})
    assert got["built"][0].startswith("2 of 3 rooms as full as Skyrim's of their kind") and got["built"][0].endswith("(1 of 3 at 09:10)")
    assert got["rest"] == ["5 faults the checks find on the main branch (7 at 09:10)", "1 fault from the walk still open"]
    assert P.counts("b", tmp_path, tmp_path) == {}


def test_a_place_with_a_room_at_fault_is_not_at_90_whatever_its_average_says(tmp_path):
    """The owner, 2026-12-25: "really what you've found is that those places *aren't* at 90 because those 9 rooms fault"."""
    (tmp_path / "furnish-density-p.json").write_text(json.dumps({"Ring": {"under": ["floor", "walls"]}, "Home1": {"under": []}, "Cellar": {"empty": True}}))
    d = tmp_path / "newworld/places/p"
    d.mkdir(parents=True)
    rows = [{"id": "F1", "state": "open", "spot": {"cell": "ANP_Hall 1D05815A"}}, {"id": "F2", "state": "cured", "spot": {"cell": "ANP_Shop 1D05815B"}},
            {"id": "F3", "state": "open", "spot": {"cell": "Wilderness 0A109380", "worldspace": "W"}}]
    (d / "walk-faults.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    faults = P.rooms_at_fault("p", tmp_path, tmp_path)
    assert faults == {"Ring": "floor, walls", "Cellar": "empty", "Hall": "walk fault F1"}
    own = {"items": {k: {"pct": 100, "why": "w"} for k in ("outside", "rooms", "furnishing", "dressing")}}
    held = {k: {"pct": 100, "why": ""} for k in P.MEASURED}
    its = P.items_of(own, {}, held, False, faults)
    assert its["furnishing"]["pct"] == P.HELD < 90 and "Ring (floor, walls)" in its["furnishing"]["why"]
    assert P.figures(P.plain(its))["built"] == P.HELD
    assert P.figures(P.plain(P.items_of(own, {}, held, False, {})))["built"] == 100


def test_a_running_agent_silent_for_thirty_minutes_is_said_and_its_place_marked(tmp_path, monkeypatch):
    """The owner, 2026-12-25: "Lanes should be producing scores regularly, like every 30 minutes, on their work in progress"."""
    now, aid = time.time(), "a" + "1" * 16
    monkeypatch.setattr(P, "roles", lambda: {"thorn": f"place-drafter {aid}"})
    monkeypatch.setattr(P, "last_wrote", lambda a: now - 60 if a == aid else None)
    known = [{"id": "a", "name": "A", "owner": ["thorn", "furnishing"]}]
    items = {k: {"pct": P.BAR[k]} for k in P.GROUP} | {"talk": {"pct": 40}}
    r = {"id": "a", "name": "A", "items": items, "stated_at": P.iso(now - 2400), **P.figures(P.plain(items))}
    monkeypatch.setattr(P, "TRANSCRIPTS", tmp_path)
    monkeypatch.setattr(P, "moved_since", lambda *a: pytest.fail("only the way given is asked"))
    yes = lambda place, at: True      # noqa: E731
    line, = P.silent([r], known, now, yes)
    assert P.silent([r], known, now, lambda place, at: False) == []            # nothing moved since: its figures stand, nobody is woken
    monkeypatch.setattr(P, "roles", lambda: {"thorn": f"returned 26 Dec (was place-drafter {aid})"})
    assert P.silent([r], known, now, yes) == [] and "the lead's" in P.owner_words(["thorn"])
    monkeypatch.setattr(P, "roles", lambda: {"thorn": f"place-drafter {aid}"})
    assert line.startswith(f"unstated: place-drafter {aid} is at work and stated no figure of A in 30 minutes")
    assert P.silent([{**r, "stated_at": P.iso(now - 600)}], known, now, yes) == []
    assert P.silent([{**r, "items": items | {"talk": {"pct": 100}, "machine": {"pct": 0}}}], known, now, yes) == []   # at its bars: nothing to state
    monkeypatch.setattr(P, "last_wrote", lambda a: now - 4000)
    assert P.silent([r], known, now, yes) == []                                                                  # not at work
    rows = [P.row_of({**r, "stated_at": P.iso(now - t)}, P.iso(now - t + 60)) for t in (6000, 4200, 2400)]
    got = P.board([r], rows, now)["places"][0]
    assert got["quiet"] and got["said"] == r["stated_at"] and [q.get("s") for q in got["points"]] == [None, 1, 1, None]


def test_the_first_update_goes_once_everything_else_is_at_100_on_main_whatever_the_buildings_read():
    its = {k: P.BAR[k] for k in P.GROUP} | {"outside": 70, "machine": 0, "law": "none"}
    ok = {"name": "A", "main_items": its}
    assert P.first_update([ok], {"x"}, ["x"]).startswith("first update: GO")
    line = P.first_update([ok, {"name": "B", "main_items": its | {"talk": 40, "life": None}}], {"x"}, ["x", "y"])
    assert "not yet: 1 of 2 places short on main (B: talk 40, life not known)" in line and "not green on main now: y" in line


def _file(root, place="a", **items):
    """A place's file in a tree: {item: (per cent, its reason, seconds after NOW)}."""
    f = root / "docs" / "place-progress" / f"{place}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"place": place, "at": P.iso(NOW + max(t for _, _, t in items.values())), "by": "x", "items": {
        k: {"pct": v, "why": w, "at": P.iso(NOW + t)} for k, (v, w, t) in items.items()}}))
    return json.loads(f.read_text())


def test_an_old_statement_said_again_never_outdoes_one_made_since(tmp_path):
    """Hist-Deek Fen's streets, 2026-12-26: 100 landed at 01:46, and an agent that restated its whole file at 02:00 put another's old 0 back."""
    old = _file(tmp_path / "old", dressing=(0, "0 of 5", 0), talk=(50, "half", 0))
    new = _file(tmp_path / "new", dressing=(100, "6 of 6", 60), talk=(50, "half", 0))
    again = _file(tmp_path / "again", dressing=(0, "0 of 5", 90), talk=(70, "more", 90))
    for order in ([old, new, again], [again, new, old]):
        its = P.stated("a", [], order)["items"]
        assert (its["dressing"]["pct"], its["talk"]["pct"]) == (100, 70)
    assert P.stated("a", [], [old, new, {**again, "items": {"dressing": {**again["items"]["dressing"], "since": P.iso(NOW + 90)}}}])["items"]["dressing"]["pct"] == 0
    # the merge of two copies: the side that says only what their common start said gives way, whatever its hour
    for a, b in ((new, again), (again, new)):
        its = P.ledgers.join_items(a, b, old)["items"]
        assert (its["dressing"]["pct"], its["talk"]["pct"]) == (100, 70)


def test_a_file_restated_whole_states_only_what_is_new_and_a_measured_figure_always_counts(tmp_path, monkeypatch, capsys):
    (tmp_path / "docs/place-progress").mkdir(parents=True)
    (tmp_path / "docs/place-progress/places.json").write_text('[{"id": "a"}]')
    old, new = {"items": {"dressing": {"pct": 0, "why": "0 of 5", "at": P.iso(NOW)}}}, _file(tmp_path, dressing=(100, "6 of 6", 60))
    monkeypatch.setattr(P, "copies", lambda place, roots: [old, new])
    got = P.set_items("a", ["dressing=0", "0 of 5", "talk=70", "7 of 10"], "people", "", NOW + 90, tmp_path)["items"]
    assert (got["dressing"]["pct"], got["talk"]["pct"]) == (100, 70) and "left at 100" in capsys.readouterr().out
    assert P.set_items("a", ["dressing=100", "6 of 6"], "me", "", NOW + 95, tmp_path)["items"]["dressing"] == {
        "pct": 100, "why": "6 of 6", "at": P.iso(NOW + 95), "since": P.iso(NOW + 60)}
    assert P.set_items("a", ["dressing=0", "0 of 5"], "me", "", NOW + 99, tmp_path, measured=True)["items"]["dressing"]["pct"] == 0


def test_the_lane_check_says_which_figure_a_landing_would_put_back(tmp_path):
    def git(*a):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    _file(tmp_path, dressing=(100, "6 of 6", 60), talk=(50, "half", 0))
    git("add", "-A")
    git("commit", "-qm", "s")
    f = "docs/place-progress/a.json"
    _file(tmp_path, dressing=(0, "0 of 5", 90), talk=(70, "more", 90))
    said = P.put_back([f, "docs/place-progress/places.json", "x.py"], "HEAD", tmp_path)
    assert len(said) == 1 and "dressing would go from 100 to 0" in said[0] and "settle a" in said[0]


def test_a_reading_of_the_rooms_older_than_the_figure_holds_nothing_down_and_a_newer_count_is_the_figure(tmp_path):
    """Tsonac read 89 for eight hours by a reading made before its last room was furnished; Coldbrine 50 by a count made half way through its run."""
    import os
    f = tmp_path / "furnish-density-p.json"
    f.write_text(json.dumps({"Hall": {"under": ["floor"]}}))
    os.utime(f, (NOW, NOW))
    assert P.rooms_at_fault("p", tmp_path, tmp_path, since=P.iso(NOW + 60)) == {}
    assert P.rooms_at_fault("p", tmp_path, tmp_path, since=P.iso(NOW - 60)) == {"Hall": "floor"}
    f.write_text(json.dumps({r: {"under": []} for r in "abcd"}))
    os.utime(f, (NOW, NOW))
    own = {"items": {"furnishing": {"pct": 50, "why": "2 of 4 rooms at Skyrim's figure for their kind", "at": P.iso(NOW - 60)}}}
    got = P.last_count(own, "p", tmp_path)["items"]["furnishing"]
    assert (got["pct"], got["why"], got["at"]) == (100, "4 of 4 rooms at Skyrim's figure for their kind", P.iso(NOW))
    assert P.last_count({"items": {"furnishing": {**own["items"]["furnishing"], "at": P.iso(NOW + 60)}}}, "p", tmp_path)["items"]["furnishing"]["pct"] == 50


def test_a_place_moved_when_a_commit_or_a_loose_file_is_newer_than_its_statement(tmp_path):
    def git(*a, **env):
        import os
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, env={**os.environ, **env})
    f = tmp_path / "newworld/places/a/spaces/x/refs.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text("{}")
    git("init", "-q", "-b", "main")
    git("add", "-A")
    git("commit", "-qm", "s", GIT_COMMITTER_DATE=f"{int(NOW)} +0000")
    ask = lambda t, p="a": P.moved_since(p, P.iso(NOW + t), [tmp_path], tmp_path)      # noqa: E731
    assert ask(-60) and not ask(60) and not ask(-60, "b")
    f.write_text("{} ")                                                        # placed now, not committed: it moved
    assert ask(60) and not P.moved_since("a", P.iso(time.time() + 60), [tmp_path], tmp_path)
