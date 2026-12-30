/* What the program itself doesn't know about these men: the hammer that covers every noise, the kitchen door, the man at the hole, the stable that's on two floors, and the three who don't notice people the ordinary way: the man at the mirror, the man with the lamp, and the man under the beams. */
function minds(g) {
  const at = (id, i) => { const f = g.s.foes[id]; return f.life > 0 && f.state === "patrol" && f.w > 0 && f.i % ROUNDS[id].patrol.length === i; };
  g.on("tick", () => {
    const s = g.s, v = g.v, hammer = at("leader", 4), c = s.foes.cook, sl = s.foes.slops, gr = s.foes.groom;
    for (const id in ROUNDS) { const r = ROUNDS[id]; g.foeDef[id].hear = r.hear * (hammer && (r.map === "third" || r.map === "top") ? .02 : 1); }
    /* the kitchen door opens for the cook and swings to by its weight, slowly */
    if (c.life > 0 && c.map === "ground" && c.state === "patrol" && c.i % 6 === 2 && Math.hypot(c.x - 27.5, c.y - 27.5) < 1.2 || c.life > 0 && c.state === "patrol" && c.i % 6 === 4 && Math.hypot(c.x - 25.5, c.y - 27.5) < 1.2) { if (g.get("kitchendoor").open < .1) g.open("kitchendoor", .5); v.doort = s.t + 15; }
    if (v.doort && s.t > v.doort && Math.hypot(s.x - 26.5, s.y - 27.5) > .9) { v.doort = 0; g.shut("kitchendoor", 1); }
    /* the man at the hole can't stand the hammer in there, and goes out until it stops */
    if (sl.life > 0) { if (hammer && !v.out && sl.state === "still") { v.out = 1; g.send("slops", [37, 4]); } else if (!hammer && v.out && (sl.state === "still" || sl.state === "sent")) { v.out = 0; v.back = 1; g.send("slops", [29, 5]); } if (sl.state === "still") { if (v.out) sl.face = 0; else sl.face = Math.PI; } }
    /* one man, and one stable, on two floors */
    if (gr.life > 0 && s.map === "first" && gr.map === "ground" && gr.state === "patrol") { gr.map = "first"; gr.path = null; } else if (s.map === "ground" && gr.map === "first" && gr.state === "patrol") { gr.map = "ground"; gr.path = null; }
  });
  /* he sees whatever his lamp lights, eight metres round it, and not much beyond */
  g.on("alert", "lamp", () => { const s = g.s, f = s.foes.lamp; if (s.map !== "first" || f.state !== "patrol") return undefined; const r = g.dist(f.x, f.y), a = Math.abs(Paper.turnTo(Math.atan2(s.y - f.y, s.x - f.x) - f.face)); if (r < 8 && a < 1.35 && g.line("first", [f.x, f.y, 1.6], [s.x, s.y, g.z("first", s.x, s.y) + (s.low ? .9 : 1.5)]) === true) return 1.6; return undefined; });
  /* the beams are over him and hide nobody from below: he sees whoever is on them in front of him, but for the stub of chimney */
  g.on("alert", "groom", () => { const s = g.s, f = s.foes.groom; if (s.map !== "first" || s.x > 13 || g.floor("first", s.x, s.y) < -1 || f.state !== "patrol") return undefined; if (s.y >= 22) return 0; const r = g.dist(f.x, f.y), a = Math.abs(Paper.turnTo(Math.atan2(s.y - f.y, s.x - f.x) - f.face)); if (r > 9 || a > 1.4) return 0; for (let k = .1; k < 1; k += .05) { const x = f.x + (s.x - f.x) * k, y = f.y + (s.y - f.y) * k; if (g.tile("first", x, y).wall) return 0; } return .4 + 1.2 * (1 - r / 9); });
}
