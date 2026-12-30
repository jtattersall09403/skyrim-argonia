"""The paper game: every dungeon in it reads clean, can be finished by its own script, and survives random play."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from tools.newworld import bands

ROOT = Path(__file__).resolve().parents[2]
PLAY = ROOT / "tools/newworld/design_pages/play"
PAPER = ROOT / "newworld/proposals/issue-166/paper"
READY = sorted(p.parent for p in PAPER.glob("*/ready"))
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node is not here")


def cli(*a):
    return subprocess.run(["node", str(PLAY / "cli.js"), *map(str, a)], capture_output=True, text=True, timeout=110)


def test_the_yard_reads_clean_and_does_not_crash():
    assert cli("check", PLAY / "demo.js").returncode == 0
    r = cli("monkey", PLAY / "demo.js", 4)
    assert r.returncode == 0, r.stdout


def test_a_step_the_referee_orders_is_carried_out_and_a_bad_one_is_a_fault(tmp_path):
    s = tmp_path / "s.txt"
    s.write_text("\n".join("do " + json.dumps(x) for x in [
        {"do": "foe", "id": "man", "act": "kill"}, {"do": "gain", "item": "bean", "name": "A black bean"}, {"do": "nonsense"}, {"do": "win", "text": "Done."}]))
    r = cli("run", PLAY / "demo.js", s)
    assert r.returncode == 0 and "FAULT" in r.stdout and "no step 'nonsense'" in r.stdout


def test_somebody_sent_to_look_nowhere_does_not_lock_the_game():
    js = f"""const fs = require("fs"), P = globalThis.Paper = require({json.dumps(str(PLAY / 'core.js'))}), {{Table}} = require({json.dumps(str(PLAY / 'dm.js'))});
      require({json.dumps(str(PLAY / 'demo.js'))}); const B = {json.dumps(bands.play())}, g = new P.Game(Object.values(P.dungeons)[0], "health-first", B), t = new Table(g, null);
      const F = t.carryOut([{{do: "foe", id: "man", act: "know"}}, {{do: "wait", sec: 3}}]); if (F.length) throw Error(F.join());
      const s = JSON.parse(g.snapshot()); s.foes.man.state = "look"; delete s.foes.man.goal; g.load(JSON.stringify(s)); g.run(3);
      if (g.faults) throw Error(g.faults.join());"""
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-600:]


def test_what_a_blow_or_a_fight_cuts_short_is_said():
    js = f"""const P = globalThis.Paper = require({json.dumps(str(PLAY / 'core.js'))}), {{Table}} = require({json.dumps(str(PLAY / 'dm.js'))});
      require({json.dumps(str(PLAY / 'demo.js'))}); const B = {json.dumps(bands.play())}, D = Object.values(P.dungeons)[0];
      const fight = () => {{ const g = new P.Game(D, "health-first", B), t = new Table(g, null); g.place("man", "a", [3, 11]); g.wake("man"); g.out = []; return [g, t]; }};
      const said = g => g.out.some(o => o.how === "stopped");
      let [g, t] = fight(); t.carryOut([{{do: "use", id: "lev"}}]); if (!g.s.fight) throw Error("no fight"); if (!said(g)) throw Error("the lever was dropped without a word");
      for (let n = 0; n < 40 && !g.s.fight.now; n++) g.run(.4); if (!g.s.fight.now) throw Error("no blow"); g.out = [];
      t.carryOut([{{do: "exchange", result: "hit"}}, {{do: "use", id: "lev"}}]); if (!said(g)) throw Error("the blow dropped the lever without a word");
      D.now = () => "The yard is on fire."; if (!t.refereeSees("x").includes("The yard is on fire.")) throw Error("the referee isn't told");"""
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-600:]


@pytest.mark.parametrize("d", READY, ids=lambda p: p.name)
def test_a_ready_dungeon_can_be_finished(d):
    f = d / f"{d.name}.js"
    r = cli("check", f)
    assert r.returncode == 0, r.stdout
    r = cli("run", f, d / f"{d.name}.play.txt", "-q")
    assert r.returncode == 0, r.stdout[-800:]
