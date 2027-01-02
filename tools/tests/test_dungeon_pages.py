"""A finished dungeon design opens from the Atlas: its page's files are there and can be read, and a change to any of them makes the Atlas owed."""
import json
import shutil
import subprocess

import pytest

from tools.newworld import map_page
from tools.newworld.design_pages import dungeon_pages as D

ALL = D.cards()
WITH = {i: c for i, c in ALL.items() if c.get("page")}
OPEN = """
const fs = require("fs"), vm = require("vm"), [to, id, ...rooms] = process.argv.slice(1), run = f => vm.runInThisContext(fs.readFileSync(`${to}/${f}`, "utf8"), f);
globalThis.window = globalThis; globalThis.module = undefined; run("bands.js"); run("core.js"); run(`${id}.js`); run(`${id}-page.js`);
window.PUZZLES3D = { all: {}, sets: [], scraper() { } }; rooms.forEach(run);
const d = DESIGNS[id], keys = PUZZLES3D.sets.flatMap(s => s[1]);
console.log(JSON.stringify({ map: !!Paper.dungeons[id], stops: d.stops.length, floors: d.floors.length, lost: d.stops.filter(s => s.try && !keys.includes(s.try)).map(s => s.try), sets: PUZZLES3D.sets.length }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node is not here")
@pytest.mark.parametrize("place", sorted(WITH))
def test_a_dungeons_page_opens_whole(place, tmp_path):
    card = WITH[place]
    D.put(tmp_path / "d", {place: card})
    e = D.entry(place, card)
    r = subprocess.run(["node", "-e", OPEN, str(tmp_path / "d"), e["id"], *e["rooms"]], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["map"] and got["stops"] and got["floors"] and got["lost"] == [] and bool(got["sets"]) == bool(e["rooms"])


def test_the_atlas_holds_the_passed_designs_and_no_others(tmp_path):
    D.atlas(tmp_path / "designs")
    there, passed = {f.name for f in (tmp_path / "designs").iterdir()}, D.passed(ALL)
    assert passed and {D.entry(i, c)["id"] + "-page.js" for i, c in passed.items()} == {f for f in there if f.endswith("-page.js")}
    said = (tmp_path / "designs/list.js").read_text()
    assert all((f'"place": "{i}"' in said) == (i in passed) for i in ALL)


def test_the_atlas_opens_a_design_from_its_place_and_from_the_list():
    page = map_page.TEMPLATE.read_text()
    assert page.index("designs/list.js") < page.index("/*__DATA__*/null")
    assert "${DD.at(p.id)}" in page and "${DD.chip}" in page and "DD.list(" in page and "DD.open(" in page


def test_a_passed_design_with_no_page_is_a_fault(tmp_path):
    assert D.faults("x", {"state": "designed"}) == []
    assert any("no page opens" in f for f in D.faults("x", {"state": "reviewed"}))
    assert any("no page opens" in f for f in D.faults("x", {"state": "built"}))
    assert any("no file at gone/x.js" in f for f in D.faults("x", {"state": "designed", "page": {"map": "gone/x.js", "words": "CLAUDE.md"}}))
    assert [f for i, c in ALL.items() for f in D.faults(i, c)] == []


@pytest.mark.skipif(not shutil.which("node"), reason="node is not here")
def test_a_page_tells_how_it_ends_what_you_get_and_every_stage_of_the_boss(tmp_path):
    (tmp_path / D.PLAY).mkdir(parents=True)
    (tmp_path / D.PLAY / "core.js").write_text("module.exports = {}")
    for d in ("map", "page"):
        (tmp_path / d).mkdir()
    (tmp_path / "map/a.js").write_text("")
    def said(parts, stop, kind="major"):
        (tmp_path / "page/a.js").write_text(f"globalThis.DESIGNS = {{ a: {{ parts: {json.dumps(parts)}, stops: [{json.dumps({'name': 'The yard', 'text': 'It runs.', **stop})}] }} }};")
        return D.faults("a", {"kind": kind, "state": "designed", "page": {"map": "map/a.js", "words": "page/a.js"}}, tmp_path)
    parts, stages = [["How it ends", "You leave."], ["What you win", "A sword."]], ["It runs", "Then it swims"]
    assert said(parts, {"then": "Then it swims.", "stages": stages}) == []
    assert said(parts, {}, "plain") == []
    assert "'How it ends'" in said(parts[1:], {}, "plain")[0] and "'What you get'" in said(parts[:1] + [["What you get", " "]], {}, "plain")[0]
    assert "has the boss's `stages`" in said(parts, {"then": "Then it swims."})[0]
    assert "doesn't tell its stage 'Then it swims'" in said(parts, {"stages": stages})[0]
    assert "out of order" in said(parts, {"then": "Then it swims.", "stages": stages[::-1]})[0]
    (tmp_path / "page/a.js").write_text(f"globalThis.DESIGNS = {{ a: {{ parts: {json.dumps(parts)}, stops: [{{ name: 'One', text: 'a', next: 'Walk on.' }}, {{ name: 'Two', text: 'b' }}, {{ name: 'Three', text: 'c' }}] }} }};")
    got = D.faults("a", {"kind": "plain", "state": "designed", "page": {"map": "map/a.js", "words": "page/a.js"}}, tmp_path)
    assert len(got) == 1 and "'Two' doesn't say how to get to the next number" in got[0]      # the last number has nowhere to go on to
    (tmp_path / "page/a.js").write_text("nonsense(")
    assert "can't be read" in D.faults("a", {"kind": "plain", "state": "designed", "page": {"map": "map/a.js", "words": "page/a.js"}}, tmp_path)[0]


@pytest.mark.skipif(not shutil.which("node"), reason="node is not here")
def test_the_viewer_hides_nothing_that_has_no_answer_to_wait_for():
    line = next(x for x in (D.ROOT / D.PLAY / "view.js").read_text().splitlines() if x.startswith("const atOnce"))
    r = subprocess.run(["node", "-e", line + "\nconsole.log(JSON.stringify([atOnce({ text: 'a', then: 'b' }), atOnce({ text: 'a', answer: 'c', then: 'b' }), atOnce({ text: 'a' })]))"], capture_output=True, text=True, timeout=60)
    assert json.loads(r.stdout) == [["a", "b"], ["a"], ["a"]], r.stderr


STATES = """
const [core, map, words, id] = process.argv.slice(1); globalThis.Paper = require(core); require(map); require(words); const d = DESIGNS[id], all = Object.keys(d.states), now = s => [].concat(s.him)[0], last = s => [].concat(s.him).pop();
const at = (f, s) => typeof f.h === "object" ? f.h[s] : f.h, maps = Object.keys(Paper.dungeons[id].maps);
console.log(JSON.stringify({ all, unknown: d.stops.filter(s => ![].concat(s.him).every(h => all.includes(h))).map(s => s.name), jumps: d.stops.filter((s, i) => i && now(s) !== last(d.stops[i - 1])).map(s => s.name),
  next: d.stops.slice(0, -1).filter(s => !s.next).map(s => s.name), flat: d.floors.filter(f => all.some(s => typeof at(f, s) !== "number")).map(f => f.code), drawn: ["kings", "high", "low"].flatMap(m => all.map(s => `${m}@${s}`)).filter(m => !maps.includes(m)), says: all.filter(s => !d.side.where[s] || !d.side.says[s] || !d.side.draw(s, "K")) }));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node is not here")
def test_xal_boks_serpent_is_somewhere_at_every_number_and_goes_nowhere_by_itself():
    p = ALL["outpost-9-m85"]["page"]
    r = subprocess.run(["node", "-e", STATES, *(str(D.ROOT / f) for f in (D.PLAY / "core.js", p["map"], p["words"])), "xalbok"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got.pop("all") == ["low", "high", "brim"]
    assert {k: v for k, v in got.items() if v} == {"jumps": ["The black bay"]}, got      # 29 tells them to pull the lever on the way, so 30 opens with him down again


def test_a_change_to_anything_a_passed_design_shows_makes_the_atlas_owed(tmp_path):
    from tools.newworld import atlas_state
    def write(rel, text):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text)
    card = {"kind": "plain", "state": "reviewed", "length": "9 rooms", "idea": "a", "page": {"map": "d/a.js", "words": "w/a.js", "rooms": ["d/puzzle-a.js"]}}
    other = {**card, "state": "designed", "page": {"map": "d/b.js", "words": "w/b.js"}}
    write(D.CARDS / "a.json", json.dumps(card))
    write(D.CARDS / "b.json", json.dumps(other))
    was = atlas_state.sources_hash(tmp_path)
    write("w/b.js", "1")                                                       # a design still in its reviews isn't shown
    write(D.CARDS / "a.json", json.dumps({**card, "idea": "b"}))               # nor is this line of a card
    assert atlas_state.sources_hash(tmp_path) == was
    for rel in ("d/a.js", "w/a.js", "d/puzzle-a.js", D.PLAY / "view.js", D.ATLAS):
        write(rel, "1")
        now = atlas_state.sources_hash(tmp_path)
        assert now != was, rel
        was = now
    write(D.CARDS / "b.json", json.dumps({**other, "state": "reviewed"}))
    assert atlas_state.sources_hash(tmp_path) != was
