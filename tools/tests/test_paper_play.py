"""The dungeon designs on the review page: every numbered place, stair, guard and label stands on a floor that the page draws, and the numbers run in the order they're walked."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CARDS = {Path(c["page"]["words"]).stem: c["page"] for c in (json.loads(f.read_text()) for f in sorted((ROOT / "newworld/sources/dungeons").glob("*.json"))) if c.get("page")}
CORE = ROOT / "tools/newworld/design_pages/play/core.js"
SCRIPT = """
const [core, squares, page, id] = process.argv.slice(1); globalThis.Paper = require(core); require(squares); require(page);
const P = Paper.dungeons[id], D = DESIGNS[id], G = {}, bad = [];
for (const [m, x] of Object.entries(P.maps)) G[m] = { rows: x.tiles.replace(/^\\n+|\\s+$/g, "").split("\\n"), L: { "#": { wall: 1 }, " ": { none: 1 }, ".": {}, ...x.legend } };
const drawn = (m, a, r) => { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const l = G[m] && G[m].L[(G[m].rows[a[1] + j | 0] || "")[a[0] + i | 0] || " "]; if (l && !l.wall && !l.none && D.floors.some(f => f.parts.some(p => p.map === m && !((l.h || 0) < p.lo && !(p.water && l.pool)) && !((l.h || 0) >= p.hi)))) return true; } return false; };
for (const s of D.stops) { if (!drawn(s.map, s.at, 3)) bad.push(s.name); for (const w of s.who || []) if (!P.foes.some(f => f.id === w)) bad.push(s.name + ": nobody called " + w); }
for (const [a, m, p, b, q, r] of D.links) { if (!D.floors.some(f => f.code === a) || !D.floors.some(f => f.code === b)) bad.push("a stair to no floor"); if (!drawn(m, p, 4) || !drawn(q, r, 4)) bad.push(`stair ${a} to ${b}`); }
for (const [m, a, t] of D.labels || []) if (!drawn(m, a, 2)) bad.push("label " + t);
// the order: each mark is on a floor, and a plain walk from one number to the next never goes by a later one
const sq = (m, x, y) => { const c = (G[m].rows[y] || "")[x], l = c === undefined ? null : G[m].L[c]; return !l || l.wall || l.none ? null : l; }, spot = s => s.at.map(Math.floor);
const walk = (m, a, b) => { const k = v => v.join(), q = [a], from = { [k(a)]: null }; for (let i = 0; i < q.length; i++) { const c = q[i]; if (k(c) === k(b)) { const o = []; for (let z = c; z; z = from[k(z)]) o.push(z); return o; } const h = sq(m, ...c).h || 0; for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = [c[0] + i, c[1] + j], l = sq(m, ...n); if (l && Math.abs((l.h || 0) - h) < 1.3 && !(k(n) in from)) { from[k(n)] = c; q.push(n); } } } return []; };
D.stops.forEach((s, i) => { if (!sq(s.map, ...spot(s))) return bad.push(`${i + 1} ${s.name}: its mark is in the rock`); const n = D.stops[i + 1]; if (!n || n.map !== s.map || !sq(n.map, ...spot(n))) return; const w = walk(s.map, spot(s), spot(n)); D.stops.forEach((o, j) => { if (j > i + 1 && o.map === s.map && w.some(c => Math.hypot(c[0] - spot(o)[0], c[1] - spot(o)[1]) < 1.6)) bad.push(`the walk from ${i + 1} to ${i + 2} goes by ${j + 1}`); }); });
console.log(JSON.stringify(bad));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node is not here")
@pytest.mark.parametrize("name", sorted(CARDS))
def test_everything_on_the_page_stands_on_a_floor_it_draws(name):
    r = subprocess.run(["node", "-e", SCRIPT, str(CORE), str(ROOT / CARDS[name]["map"]), str(ROOT / CARDS[name]["words"]), name], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == []
