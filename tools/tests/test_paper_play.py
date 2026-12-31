"""The dungeon designs on the review page: every numbered place, stair, guard and label stands on a floor that the page draws."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "newworld/proposals/issue-166"
CORE = ROOT / "tools/newworld/design_pages/play/core.js"
PAGES = sorted(p.stem for p in (HERE / "pages").glob("*.js"))
SCRIPT = """
const [core, squares, page, id] = process.argv.slice(1); globalThis.Paper = require(core); require(squares); require(page);
const P = Paper.dungeons[id], D = DESIGNS[id], G = {}, bad = [];
for (const [m, x] of Object.entries(P.maps)) G[m] = { rows: x.tiles.replace(/^\\n+|\\s+$/g, "").split("\\n"), L: { "#": { wall: 1 }, " ": { none: 1 }, ".": {}, ...x.legend } };
const drawn = (m, a, r) => { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const l = G[m] && G[m].L[(G[m].rows[a[1] + j | 0] || "")[a[0] + i | 0] || " "]; if (l && !l.wall && !l.none && D.floors.some(f => f.parts.some(p => p.map === m && !((l.h || 0) < p.lo && !(p.water && l.pool)) && !((l.h || 0) >= p.hi)))) return true; } return false; };
for (const s of D.stops) { if (!drawn(s.map, s.at, 3)) bad.push(s.name); for (const w of s.who || []) if (!P.foes.some(f => f.id === w)) bad.push(s.name + ": nobody called " + w); }
for (const [a, m, p, b, q, r] of D.links) { if (!D.floors.some(f => f.code === a) || !D.floors.some(f => f.code === b)) bad.push("a stair to no floor"); if (!drawn(m, p, 4) || !drawn(q, r, 4)) bad.push(`stair ${a} to ${b}`); }
for (const [m, a, t] of D.labels || []) if (!drawn(m, a, 2)) bad.push("label " + t);
console.log(JSON.stringify(bad));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node is not here")
@pytest.mark.parametrize("name", PAGES)
def test_everything_on_the_page_stands_on_a_floor_it_draws(name):
    r = subprocess.run(["node", "-e", SCRIPT, str(CORE), str(HERE / f"paper/{name}/{name}.js"), str(HERE / f"pages/{name}.js"), name], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == []
