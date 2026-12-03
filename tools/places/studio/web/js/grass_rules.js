// The game's grass record rules, pure so node can test them (grass.js draws with them).
const DEG = Math.PI / 180;
// The engine lays grass points on a grid MIN_GRASS_SIZE units apart (Skyrim.ini [Grass] iMinGrassSize; our stack sets
// none, so the game's default, 20) and grows each grass of a texture's list at a point with chance density / 100,
// each grass on its own. So one STEP-unit cell holds (STEP / 20)^2 * density / 100 blades of a grass, times `scale`
// (the browser's lighter density). A whole number plus a hashed chance of one more.
export const MIN_GRASS_SIZE = 20, STEP = 150;
export function spotsFor(density, u, scale = 1) {
  const n = (STEP / MIN_GRASS_SIZE) ** 2 * (Math.max(0, density ?? 40) / 100) * scale;
  return Math.floor(n) + (u < n - Math.floor(n) ? 1 : 0);
}
// A record's slope limits (degrees) against the ground's slope (radians); rows without them allow up to 46 degrees.
export function slopeOk(g, slope) { const d = slope / DEG; return d >= (g.min_slope ?? 0) && d <= (g.max_slope ?? 46); }
// The record's water rule: d is how far the ground stands above the water (negative: below). The type is the
// game's, by name as the bundle writes it or by number. Rows without the fields keep clear of the water's edge.
const WATER_TYPE = { aboveatleast: 0, aboveatmost: 1, belowatleast: 2, belowatmost: 3, eitheratleast: 4, eitheratmost: 5,
  eitheratmostabove: 6, eitheratmostbelow: 7 };
export function waterOk(g, d) {
  const u = g.units_from_water, raw = g.units_from_water_type ?? 0;
  if (u == null) return d >= 8;
  const type = typeof raw === 'string' ? WATER_TYPE[raw.toLowerCase()] : Number(raw);
  switch (type) {
    case 0: return d >= u; case 1: return d <= u && d >= 0; case 2: return -d >= u; case 3: return -d <= u && d <= 0;
    case 4: return Math.abs(d) >= u; case 5: return Math.abs(d) <= u;
    case 6: return d >= 0 && d <= u; case 7: return d <= 0 && -d <= u;
    default: return d >= 8;
  }
}
// A blade's size: the record's height range is how far it varies either side of full size (0.35: 65% to 135%);
// a pair is taken as [least, most].
export function heightScale(g, u) {
  const r = g.height_range;
  if (Array.isArray(r)) return r[0] + (r[1] - r[0]) * u;
  const v = Math.max(0, Math.min(0.9, Number(r ?? 0.25) || 0));
  return 1 - v + 2 * v * u;
}
// How grass thins with distance from the eye (game units): every spot is grown out to GRASS_NEAR; beyond, a spot is
// kept with chance p = (GRASS_NEAR / d)^2 (the ground a pixel covers grows with the square of the distance, so the
// blades per pixel stay about level) and its blades are drawn 1/sqrt(p) larger, up to twice, so the ground keeps
// its cover. No grass is grown once the view stands back further than GRASS_FAR (a blade is under a pixel there).
export const GRASS_NEAR = 4500, GRASS_FAR = 30000;
export function grassKeep(d) {
  if (d <= GRASS_NEAR) return { p: 1, scale: 1 };
  const p = (GRASS_NEAR / d) ** 2;
  return { p, scale: Math.min(2, 1 / Math.sqrt(p)) };
}
// The ring grown round where the view looks: 50 m close up, out to the view's distance (the town one is looking at),
// at most 230 m.
export function ringRadius(dist) { return Math.max(3600, Math.min(16000, dist * 1.2)); }

// Where the grass ring grows: round the studio view's target, or round a pinned point (an agent's shot standing in
// the ground cover, game coordinates: the eye's ground ahead of it) so a still far from the view still has its grass.
export function growCentre(rig, origin, pin) {
  if (pin) return { cx: pin.x, cy: pin.y, d: pin.d };
  return { cx: rig.target.x + origin[0], cy: rig.target.y + origin[1], d: rig.dist };
}
// A shot's pin: the point PIN_AHEAD on from the eye toward what it looks at, viewed from PIN_DIST, so the ring
// (ringRadius(PIN_DIST)) covers the ground from under the eye to beyond the subject at full density.
export const PIN_AHEAD = 2000, PIN_DIST = 1500;
export function shotPin(pos, target) {
  const dx = target[0] - pos[0], dy = target[1] - pos[1], L = Math.hypot(dx, dy) || 1, a = Math.min(PIN_AHEAD, L);
  return { x: pos[0] + (dx / L) * a, y: pos[1] + (dy / L) * a, d: PIN_DIST };
}

// Which land textures grow their grass at a vertex of a quadrant, as the engine does (seen in game on our ground,
// Helstrom's south road, December 2026): the quadrant's base grows its grass over the whole quadrant, whatever is
// painted over it, and an alpha layer grows its grass where it is the heaviest texture at the vertex. Grass comes from
// the textures alone: a road is bare only where neither its quadrant's base nor its leading layer grows any.
export function growingTextures(q, row, col) {
  if (!q) return [];
  let best = q.base, sum = 0, top = 0;
  for (const l of q.layers || []) { const a = l.alpha ? l.alpha[row * 17 + col] : 0; sum += a; if (a > top) { top = a; best = l.tex; } }
  const lead = top > 1 - sum ? best : q.base;
  return lead === q.base ? [q.base] : [q.base, lead];
}
