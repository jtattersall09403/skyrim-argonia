/* What these people do that isn't in their rounds: how far they notice somebody (the plan's own distances, the same as prove.js), the lights they carry, the doors, the hammer, and everybody who answers something. Nothing is kept outside g.v. */
const DIRSOF = { E: 0, SE: Math.PI / 4, S: Math.PI / 2, W: Math.PI, N: -Math.PI / 2 };
const CARRY = { carrier: "lantern", jailer: "jaillantern", lamp: "torchlight", dice2: "candle" };
const DOORID = { "ground26,27": "kitchendoor", "first29,9": "odoorA", "first33,4": "odoorB", "first36,9": "odoorC", "third34,15": "countdoor", "third31,12": "northdoor", "third22,23": "messdoor" }, OFFICE = ["odoorA", "odoorB", "odoorC"];
function minds(g) {
  const foe = id => g.s.foes[id], alive = id => foe(id).life > 0 && !foe(id).gone, calm = id => alive(id) && ["patrol", "still", "asleep", "sent"].includes(foe(id).state);
  const at = (id, i) => { const f = foe(id); return f.life > 0 && f.state === "patrol" && f.w > 0 && f.i % ROUNDS[id].patrol.length === i; };
  const v = new Proxy({}, { get: (_, k) => g.v[k], set: (_, k, x) => { g.v[k] = x; return true; } });
  const outdoors = () => g.s.map === "field" || g.s.map === "third" && (g.s.y >= 24 || g.s.x >= 35);
  const still = () => { const a = g.s.act; return !a || a.type === "wait" || a.type === "do" || a.type === "shot"; }, pace = () => g.s.act && g.s.act.pace, fast = () => ["walk", "run", "sprint"].includes(pace());
  const carries = (id, m) => { const f = foe(id), r = ROUNDS[id]; return alive(id) && f.map === m && f.state !== "hunt" && (id === "dice2" ? m === "third" && 3 : r.torch || 0); };
  const lit = () => { const s = g.s; if (s.torch) return true; for (const [id, m, x, y, r] of LAMPS) if (m === s.map && Math.hypot(x + .5 - s.x, y + .5 - s.y) < r) return true; for (const id in CARRY) { const r = carries(id, s.map); if (r && Math.hypot(foe(id).x - s.x, foe(id).y - s.y) < r) return true; } return false; };
  /* how sure somebody becomes in a second: 0 is not at all */
  const seen = (f, sneak, o) => { const s = g.s, less = sneak <= 8 ? 1 : 0, q = still(), up = fast(), z = g.z(s.map, s.x, s.y) + s.up, dx = s.x - f.x, dy = s.y - f.y, r = Math.hypot(dx, dy, o.high || 0);
    const [far, near, wall] = o.out ? [40, 4.5, 3] : [(lit() ? q ? 16 : 17 : q ? 6 : 12) - less, 5 - less, 1.5 - less / 2]; const reach = far * (up ? 1.6 : 1); if (r > reach) return 0;
    const clear = o.line ? o.line() : g.line(s.map, [f.x, f.y, o.ez], [s.x, s.y, z + (up ? 1.5 : .9)]) === true, a = Math.abs(Paper.turnTo(Math.atan2(dy, dx) - f.face));
    if (clear && a <= 95 * Math.PI / 180) return .9 + 1.8 * (1 - r / reach); if (q || v.hammer && ["third", "top"].includes(s.map) || o.deaf) return 0; return r < (clear ? near : wall) * (up ? 2 : 1) ? 1.6 : 0; };
  g.on("alert", id => { const s = g.s, f = foe(id), r = ROUNDS[id]; if (f.state === "hid") return 0;
    if (id === "above") { const d = Math.hypot(s.x - f.x, s.y - f.y), iron = [-.3, -.15, 0, .15, .3].some(k => g.tile("gutter", s.x, s.y + k).c === "g"), q = still(); return s.x < 29 && (iron ? d < (q ? 4 : 5) : !q && d < 1.5 * (fast() ? 3 : 1)) ? 2.4 : 0; }   // from over the drain he sees and hears only through the iron
    if (!r || id === "face" || g.foeDef[id].friend) return 0;
    if (f.state === "asleep") { if (!still() && g.dist(f.x, f.y) < 1.5) g.suspect(id, [s.x, s.y]); return 0; }
    if (id === "stairman" && s.y > 15 && s.x < 34.6) return 0;
    if (s.map === "third" && !r.out && outdoors() && !["thief", "slops", "dice2"].includes(id)) return 0;
    if (id === "groom" && s.map === "first") { if (s.x > 13.9 || g.floor("first", s.x, s.y) < -1) return s.x > 13.9 ? 0 : 1; const z1 = g.floor("first", s.x, s.y) + .9; return seen(f, 8, { high: 6, line: () => { for (let k = .04; k < 1; k += .04) { const x = f.x + (s.x - f.x) * k, y = f.y + (s.y - f.y) * k, c = g.tile("first", x, y); if (c.wall || c.none || !"uSBR".includes(c.c) && c.h > -4.4 + (z1 + 4.4) * k) return false; } return true; } }); }
    return seen(f, r.sneak || 10, { out: outdoors() && r.out || s.map === "field", ez: g.z(f.map, f.x, f.y) + 1.6 }); });
  /* being noticed out of the big window */
  const far = (key, a, dt, then) => { v.farsus = v.farsus || {}; const n = Math.max(0, Math.min(1, (v.farsus[key] || 0) + (a ? a * dt : -.15 * dt))); if (n >= 1) { v.farsus[key] = 0; then(); } else v.farsus[key] = n; };
  g.on("tick", dt => {
    const s = g.s, J = foe("jailer"), L = foe("leader"), A = foe("above");
    if (J.life > 0 && J.y > 7 && J.y < 24.5 && J.x < 29) { if (A.state === "hid") A.state = "still"; if (A.state === "still") { A.x = J.x; A.y = J.y; A.face = J.face; } } else A.state = "hid";
    const face = v.facein > s.t || !(L.life > 0) || !at("leader", 2) ? 0 : 1, F = foe("face"); if (face && ["field", "third"].includes(s.map)) { if (F.state === "hid" || F.map !== s.map) { s.map === "field" ? g.place("face", "field", [43, 34], "S") : g.place("face", "third", [19, 25], "S"); F.state = "still"; F.vis = 0; } const ez = s.map === "field" ? 19.6 : 7.6; F.face = Math.PI / 2; far("face", outdoors() ? seen(F, 10, { out: 1, ez, high: ez - 1.6, deaf: 1 }) : 0, dt, () => { v.facein = s.t + 60; for (const id of s.map === "field" ? ["lookout", "spear"] : ["sentry1", "sentry2"]) if (alive(id)) g.wake(id); }); } else if (F.state !== "hid") { F.state = "hid"; F.vis = 0; }
    const n = Math.floor(s.t * 5); if (v._m === n) return; v._m = n;
    /* the hammer covers every noise on the two top floors */
    const hammer = at("leader", 4); v.hammer = hammer ? 1 : 0;
    for (const id in ROUNDS) if (g.foeDef[id]) { const r = ROUNDS[id]; g.foeDef[id].hear = hammer && (r.map === "third" || r.map === "top") && !r.out ? .02 : (r.out || r.map === "field" ? 1.6 : 1) * (foe(id).map === s.map && (g.dist(foe(id).x, foe(id).y) > 18 || g.line(s.map, [foe(id).x, foe(id).y, g.z(s.map, foe(id).x, foe(id).y) + 1.6], [s.x, s.y, g.z(s.map, s.x, s.y) + 1.5]) !== true) ? .3 : 1); }   // a wall takes off as much as it does in the plan: 5 metres to 1.5
    /* the lights they carry go where they go */
    if (n % 2 === 0) for (const id in CARRY) { const t = CARRY[id], r = carries(id, s.map), f = foe(id), o = g.get(t); if (r) { const p = [Math.round((f.x - .5) * 4) / 4, Math.round((f.y - .5) * 4) / 4]; if (o.hidden || o.map !== s.map || o.at[0] !== p[0] || o.at[1] !== p[1]) g.set(t, { hidden: false, map: s.map, at: p, up: 1 }); } else if (!o.hidden) g.set(t, { hidden: true }); }
    /* doors: somebody in the way opens one, and it shuts itself two seconds after, all but the ones in the offices that the player has opened */
    v.dt = v.dt || {}; v.marks = v.marks || {}; for (const [dm, x, y] of DOORS) { const id = DOORID[dm + x + "," + y]; if (!id || dm !== s.map) continue; const d = g.get(id), near = (a, b) => Math.hypot(a - x - .5, b - y - .5) < .95, me = near(s.x, s.y) && !!s.act && s.act.type === "go" && (Math.floor(s.x) === x && Math.floor(s.y) === y || Math.cos(Math.atan2(y + .5 - s.y, x + .5 - s.x) - s.face) > .3), man = Object.entries(s.foes).some(([, f]) => f.map === dm && f.life > 0 && !f.gone && f.state !== "hid" && near(f.x, f.y)), open = d.to === 1 || d.open > .5 && d.to === undefined;
      if (id === "kitchendoor") { const C = foe("cook"); if (Math.hypot(C.x - x - .5, C.y - y - .5) < 1.2 && C.life > 0 && C.map === dm) { if (!open) g.open(id, .4); v.dt[id] = s.t + 15; } else if (me && !open) { g.open(id, .4); v.dt[id] = s.t + 15; for (const w of ["porter", "mender", "cook"]) if (calm(w)) g.suspect(w, [26.5, 27.5]); } }
      else if (man || me) { if (!open) { g.open(id, .3); if (me && OFFICE.includes(id)) v.marks[id] = 1; } v.dt[id] = s.t + 2; }
      if (open && !man && !me && !(Math.floor(s.x) === x && Math.floor(s.y) === y) && s.t > (v.dt[id] || 0) && !v.marks[id]) g.shut(id, .5); }
    /* the man with the torch goes to see why a door's standing open */
    const B = foe("lamp"); if (s.map === "first" && B.life > 0 && B.state === "patrol" && !v.looks) for (const id of OFFICE) if (v.marks[id]) { const d = g.get(id); if (d.open < .5 || Math.hypot(d.x - B.x, d.y - B.y) > 7 || g.line("first", [B.x, B.y, 1.6], [d.x, d.y, 1.2]) !== true) continue; v.looks = id; g.send("lamp", id === "odoorA" ? [29, B.y > 9.5 ? 7 : 11] : id === "odoorB" ? [B.x > 33.5 ? 31 : 35, 4] : [36, B.y > 9.5 ? 7 : 11], "looked"); break; }
    /* the man by the slop hole can't stand the hammer, and gets behind the oven until it stops */
    const V = foe("slops"); if (V.life > 0) { if (hammer && !v.out && V.state === "still") { v.outt = v.outt || s.t + 1; if (s.t >= v.outt) { v.out = 1; v.outt = 0; g.foeDef.slops.pace = 2.28; g.send("slops", [29, 11]); } } else if (!hammer && v.out && ["still", "sent"].includes(V.state)) { v.out = 0; g.foeDef.slops.pace = 1.14; g.send("slops", [28, 5]); } if (V.state === "still") V.face = v.out ? Math.PI / 4 : Math.PI; else if (!["sent"].includes(V.state)) { v.out = 0; g.foeDef.slops.pace = 1.14; } }
    beer(L);
    /* one man, and one stable, on two floors */
    const R = foe("groom"); if (R.life > 0 && R.state === "patrol") { if (s.map === "first" && R.map === "ground") { R.map = "first"; R.path = null; } else if (s.map === "ground" && R.map === "first") { R.map = "ground"; R.path = null; } }
    for (const id of ["guard", "dice1", "stairman", "float", "sleep3"]) { const f = foe(id); if (f.life > 0 && f.state === "still" && !(id === "stairman" && f.y > 19)) f.face = DIRSOF[ROUNDS[id].face]; } for (const id of ["sleep1", "sleep2", "bracken"]) { const f = foe(id); if (f.life > 0 && f.state === "still") f.state = "asleep"; }
    /* the prisoner is over the side branch of the drain */
    const H = foe("captive"), m = s.map === "gutter" ? "gutter" : "cellar"; if (H.map !== m && !H.gone) g.place("captive", m, m === "gutter" ? [30, 14] : [31, 14], "W");
  });
  g.on("timer", "looked", () => { const id = v.looks; if (id) { g.shut(id, .5); v.marks[id] = 0; } foe("lamp").w = 0; g.after(4, "lookedback"); });
  g.on("timer", "lookedback", () => { v.looks = 0; const f = foe("lamp"); if (f.life > 0 && f.state === "still") { f.state = "patrol"; f.path = null; } });
  /* two men who meet in a doorway squeeze past each other */
  g.on("tick", () => { const s = g.s, on = Object.values(s.foes).filter(f => f.map === s.map && f.life > 0 && f.state === "patrol" && !(f.w > 0)); for (let i = 0; i < on.length; i++) for (let j = i + 1; j < on.length; j++) { const a = on[i], b = on[j], d = Math.hypot(a.x - b.x, a.y - b.y); if (d < 1.1 && Math.cos(a.face - b.face) < -.5 && Math.cos(Math.atan2(b.y - a.y, b.x - a.x) - a.face) > .5) { [a.x, a.y, b.x, b.y] = [b.x, b.y, a.x, a.y]; a.path = b.path = null; } }
    /* and somebody who comes up behind a man who's standing in the way steps round him */
    for (const f of Object.values(s.foes)) { if (!(f.life > 0) || !["patrol", "sent"].includes(f.state) || !f.path || !f.path.length || f.w > 0) { f.held = 0; continue; } const k = Math.round(f.x * 20) + "," + Math.round(f.y * 20); if (f.heldat !== k) { f.heldat = k; f.held = s.t; } else if (f.held && s.t - f.held > 1.2 && f.path.length > 1) { const p = f.path[0]; if (Object.values(s.foes).some(o => o !== f && o.map === f.map && o.life > 0 && !o.gone && o.state !== "hid" && Math.hypot(o.x - p[0], o.y - p[1]) < .8)) { f.path.shift(); f.x = f.path[0][0]; f.y = f.path[0][1]; f.held = 0; } } } });
  /* one of the dice players goes down for the beer as the leader leaves the window, and brings it round to the front of his chair when he has been sitting for about half a minute */
  const beer = L => { const s = g.s, D = foe("dice2"), off = L.life > 0 && L.state === "patrol" && L.i % 5 === 3; if (!(D.life > 0) || !["still", "sent"].includes(D.state)) return; const go = (n, p) => { v.em = n; g.send("dice2", p); }, there = () => D.state === "still";
    if (!v.em && off) { v.emt = s.t; go(1, [16, 22]); } else if (v.em === 1 && there() && s.t > v.emt + 17) { g.place("dice2", "third", [15, 13], "E"); go(2, [18, 13]); } else if (v.em === 2 && there()) { v.em = 3; v.emw = s.t + 25; } else if (v.em === 3) { D.face = -Math.PI / 2; if (s.t > v.emw) go(4, [15, 13]); } else if (v.em === 4 && there()) { v.em = 5; v.emw = s.t + 3; D.state = "hid"; }
    else if (v.em === 6 && there()) { v.em = 7; v.emw = s.t + 3; D.face = -3 * Math.PI / 4; } else if (v.em === 7 && s.t > v.emw) go(8, [28, 21]); else if (v.em === 8 && there()) v.em = 9; if (v.em === 9 || !v.em) { if (there()) D.face = -Math.PI / 2; if (v.em === 9 && !off) v.em = 0; } };
  g.on("tick", () => { const D = foe("dice2"); if (v.em === 5 && g.s.t > v.emw) { g.place("dice2", "top", [16, 22], "E"); v.em = 6; g.send("dice2", [20, 17]); } });
}
