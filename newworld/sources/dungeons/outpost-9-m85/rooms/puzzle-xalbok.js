/* Four of Xal-Bok's puzzles in plain shapes: the hall of logs, and the god in his well three times over. Heights in the well are the building's own, in metres from the lake. */
(() => {
"use strict";
const ease = (a, b, d) => a + Math.sign(b - a) * Math.min(Math.abs(b - a), d);
/* Walking and swimming through a set of boxes. A box is { x, z, f, c, climb }: two numbers each way, its floor (a height, or a height for each z), its roof, and where somebody in the water can climb out onto it.
   boxes() and level() are asked afresh each time, because floors move and so does the water. */
const swim = ({ boxes, level, air, say }) => {
  const fl = (b, x, z) => typeof b.f === "function" ? b.f(z, x) : b.f, surf = () => level() - 1.3;
  const find = (x, z, y) => { let best = null, top = -1e9; for (const b of boxes()) if (x >= b.x[0] && x <= b.x[1] && z >= b.z[0] && z <= b.z[1]) { const f = fl(b, x, z); if (f <= y + .7 && y <= b.c - 1.6 && (f > top || f === top && b.c > best.c)) { best = b; top = f; } } return best && [top, best.c]; };
  const out = (x, z, y) => { const s = surf(); if (y < s - .35 || y > s + 1.6) return null; for (const b of boxes()) if (x >= b.x[0] && x <= b.x[1] && z >= b.z[0] && z <= b.z[1]) { const f = fl(b, x, z); if (f > y && f <= level() + 1.2 && y < b.c - 1.6 && b.climb !== 0 && (!b.climb || b.climb(x, z))) return Math.min(f, y + .6); } return null; };
  let breath = 0, was = null, from = null;
  return {
    ground(x, z, y) { const up = out(x, z, y); if (up !== null) return up; const q = find(x, z, y); if (!q) return null; const s = surf(); return q[0] >= s ? q[0] : Math.max(q[0], Math.min(s, q[1] - 1.75, y)); },
    reset() { breath = 0; was = null; from = null; },
    tick(dt, me, cm, still) {
      const s = surf(), q = find(me.x, me.z, me.y), eye = me.y + 1.65; air(eye < level());
      if (still) { was = s; return null; }
      if (me.fall) { if (from === null) from = me.y; } else if (from !== null) { const d = from - me.y; from = null; if (d > 12 && me.y > s + .1) { was = s; return "It was too far to fall."; } }
      if (q && q[0] < s && !me.fall) { const top = Math.min(s, q[1] - 1.75); if (was !== null && s > was && me.y >= was - .15 && me.y < top) me.y = Math.min(top, Math.max(me.y, s)); if (me.y <= s + .1) me.y = Math.max(q[0], Math.min(top, me.y + (me.push || 0) * Math.sin(me.pitch) * 3.4 * dt)); }
      was = s;
      if (eye < level() - .05) { breath += dt; if (breath > 10 && breath - dt <= 10) say("You're out of breath."); if (breath > 16) { breath = 0; return "You drowned."; } } else breath = 0;
      return null;
    },
    get breath() { return breath; }
  };
};
const kit = ({ T, sc, mat, put }) => {
  const B = { stone: mat("#8a8a7c"), dark: mat("#5b6058"), floor: mat("#8f8b76"), wood: mat("#4d3a2a"), pale: mat("#a58a64"), log: [mat("#7a5a3a"), mat("#6c4f33"), mat("#866544")], tooth: mat("#cdbb92"), bronze: mat("#b9852f"), line: mat("#cfd2be"), clay: mat("#a4492f"), door: mat("#4a8f4e"), black: new T.MeshBasicMaterial({ color: "#06090a" }), water: new T.MeshPhongMaterial({ color: "#2c6f74", specular: "#d6f0f5", shininess: 110, transparent: true, opacity: .55, side: T.DoubleSide, depthWrite: false }) };
  const box = (m, x0, x1, y0, y1, z0, z1, to) => { const q = put(m, x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); if (to) to.add(q); return q; };
  const wheel = (x, y, z, turn) => { const g = new T.Group(), r = new T.Mesh(new T.TorusGeometry(.55, .08, 8, 20), B.bronze); g.add(r); for (const a of [0, 1.05, 2.1]) { const q = new T.Mesh(new T.BoxGeometry(.07, 1.1, .07), B.bronze); q.rotation.z = a; g.add(q); } g.position.set(x, y, z); g.rotation.order = "YXZ"; g.rotation.y = turn || 0; sc.add(g); return g; };
  const light = (c, p, x, y, z, far) => { const l = new T.PointLight(c, p, far || 30, .9); l.position.set(x, y, z); sc.add(l); return l; };
  const sheet = (x0, x1, z0, z1) => { const q = new T.Mesh(new T.PlaneGeometry(x1 - x0, z1 - z0), B.water); q.rotation.x = -Math.PI / 2; q.position.set((x0 + x1) / 2, 0, (z0 + z1) / 2); sc.add(q); return q; };
  const air = (dry, far) => under => { const k = under ? "#12444a" : dry; sc.background.set(k); sc.fog.color.set(k); sc.fog.far = under ? 16 : far; sc.fog.near = under ? 1 : far / 4; };
  return { B, box, wheel, light, sheet, air };
};
const SWIM = `<p>To swim down, look down and go forwards. Look up and go forwards to come up. You have breath for about ten seconds.</p>`;
const idea = (see, wrong, eye) => `<p><b>What the player has to realise:</b> ${see}</p><p><b>The wrong idea it invites:</b> ${wrong}</p><p><b>What draws the eye:</b> ${eye}</p>`;

/* ---- The hall of logs. The passage's floor is 0, the logs lie at 0 and float at 8.5, and the water stands at 8 when it's high. ---- */
function logs({ T, sc, mat, put, lamp, say }) {
  const K = kit({ T, sc, mat, put }), B = K.B, HIGH = 8, DRY = -1.5, UP = 8.5, HOLE = [7.2, 9.2, 5.6, 7.6], TOP = 12, rise = z => Math.max(0, Math.min(9, (z - 17) * 9 / 13));
  const nearHole = (x, z) => x > HOLE[0] - .9 && x < HOLE[1] + .9 && z > HOLE[2] - .9 && z < HOLE[3] + .9, inHole = (x, z) => x > HOLE[0] && x < HOLE[1] && z > HOLE[2] && z < HOLE[3];
  let w = DRY, to = DRY, bolt = 0, hint = 0; const L = () => Math.max(0, w + .5), high = () => L() > 3;
  const top = { x: [0, 14], z: [0, 13], c: TOP, climb: (x, z) => bolt && nearHole(x, z) && !inHole(x, z), f: (z, x) => bolt && high() && inHole(x, z) ? 1e6 : L() }, under = { x: [0, 14], z: [0, 13.1], f: -.5, c: 0 }, shaft = { x: HOLE.slice(0, 2), z: HOLE.slice(2), f: -.5, c: 99 };
  const fixed = [{ x: [11, 13], z: [12.9, 17], f: 0, c: TOP }, { x: [11, 13], z: [17, 30], f: rise, c: TOP + 1 }, { x: [10, 14], z: [30, 36], f: 9, c: 13 }, { x: [-3, .1], z: [6, 8], f: UP, c: 11.3, climb: 0 }];
  const boxes = () => { const out = [...fixed, top]; if (high()) { under.c = L() - 1; out.push(under); if (bolt) out.push(shaft); } return out; };
  const S = swim({ boxes, level: () => w, air: K.air("#15191a", 50), say });
  /* the hall */
  K.box(B.dark, 0, 14, -.8, -.5, 0, 13); K.box(B.stone, 0, 14, -.5, TOP, -.3, 0); K.box(B.stone, 14, 14.3, -.5, TOP, 0, 13); K.box(B.stone, -.3, 0, -.5, TOP, 0, 6); K.box(B.stone, -.3, 0, -.5, TOP, 8, 13); K.box(B.stone, -.3, 0, -.5, UP, 6, 8); K.box(B.stone, -.3, 0, 11.3, TOP, 6, 8); K.box(B.stone, 0, 11, -.5, TOP, 13, 13.3); K.box(B.stone, 13, 14, -.5, TOP, 13, 13.3); K.box(B.stone, 11, 13, HIGH, TOP, 13, 13.3); K.box(B.dark, 0, 14, TOP, TOP + .3, 0, 13);
  for (const [a, b, c, d] of [[0, 14, 0, .04], [13.96, 14, 0, 13], [0, .04, 0, 6], [0, .04, 8, 13], [0, 11, 12.96, 13], [13, 14, 12.96, 13]]) K.box(B.line, a, b, UP - .05, UP + .05, c, d);
  /* the high doorway */ K.box(B.floor, -3, 0, UP - .3, UP, 6, 8); K.box(B.stone, -3, -.3, UP, 11.3, 5.7, 6); K.box(B.stone, -3, -.3, UP, 11.3, 8, 8.3); K.box(B.dark, -3, -.3, 11.3, 11.6, 6, 8); K.box(B.door, -3.1, -3, UP, 11.3, 6, 8); K.light("#ffb066", 9, -1.5, UP + 2, 7, 12);
  /* the passage, the stair and the landing */
  K.box(B.floor, 11, 13, -.3, 0, 13, 17); for (let z = 17; z < 30; z += .5) K.box(B.floor, 11, 13, -.3, rise(z + .25), z, z + .5); K.box(B.floor, 10, 14, 8.7, 9, 30, 36); K.box(B.stone, 10.7, 11, -.3, 13, 13.3, 30); K.box(B.stone, 13, 13.3, -.3, 13, 13.3, 30); K.box(B.stone, 9.7, 10, 8, 13, 30, 36); K.box(B.stone, 14, 14.3, 8, 13, 30, 36); K.box(B.stone, 10, 14, 8, 13, 36, 36.3); K.box(B.dark, 10, 14, 13, 13.3, 13.3, 36); K.box(B.stone, 10, 11, 9, 13, 29.7, 30); K.box(B.stone, 13, 14, 9, 13, 29.7, 30);
  /* the floor of logs, with its trapdoor */
  const raft = new T.Group(); sc.add(raft); const log = (x0, x1, z, i) => { const q = new T.Mesh(new T.CylinderGeometry(.33, .33, x1 - x0, 12), B.log[i % 3]); q.rotation.z = Math.PI / 2; q.position.set((x0 + x1) / 2, -.33, z); raft.add(q); };
  for (let i = 0; i < 19; i++) { const z = .5 + i * .667; if (z > HOLE[2] - .2 && z < HOLE[3] + .2) { log(.12, HOLE[0], z, i); log(HOLE[1], 13.88, z, i); } else log(.12, 13.88, z, i); } for (const x of [2, 12]) K.box(B.wood, x - .2, x + .2, -1, -.6, .2, 12.8, raft);
  const lid = K.box(B.pale, HOLE[0] + .05, HOLE[1] - .05, -.15, .04, HOLE[2] + .05, HOLE[3] - .05, raft), bar = K.box(B.wood, 7.9, 9.7, .04, .18, 6.5, 6.7, raft);
  const water = K.sheet(0, 14, 0, 13), water2 = K.sheet(11, 13, 13, 30), wh = K.wheel(12, 10.2, 35.8); lamp(1, 10.8, 1, 8); lamp(13, 10.8, 1, 8); lamp(13, 10.8, 12, 8); lamp(12, 12, 32, 8); lamp(12, 10, 20, 7);
  const uses = [{ x: 12, y: 9, z: 35.6, near: 2.2, name: "Turn the wheel", does: () => { to = to === DRY ? HIGH : DRY; say(to === HIGH ? "The lake comes in. Something big creaks at the bottom of the stair." : "The water roars away down the drain."); } },
    { x: 8.8, y: 0, z: 6.6, near: 2.3, get name() { return bolt ? "Push the bolt back" : "Draw the wooden bolt"; }, does: () => { bolt = bolt ? 0 : 1; say(bolt ? "You lift the trapdoor and look. There's only bare rock under it. You leave the bolt drawn." : "The trapdoor is bolted again."); } }];
  return { name: "The hall of logs", done: "You reached the high doorway", drops: 1, deadly: 1, start: { x: 12, z: 32.6, y: 9, yaw: 0, pitch: -.35 },
    told: `<p>Get to the green door. It's in the hall at the bottom of the stair, and it's high up in the wall.</p><p>The wheel behind you lets the lake in, and lets it out again. In the house itself those are two wheels on two floors. The walls are wet and polished too smooth to climb.</p>${SWIM}`,
    answer: `<p>The whole floor of the hall is a raft. Go down while it's dry and draw the bolt on the trapdoor. Go back up and let the lake in. The logs float up to the pale line on the wall, level with the green door. Then swim down the stair, in under the logs and up through the trapdoor.</p>`,
    idea: idea("the floor will float, and the trapdoor is there to come up through.", "they draw the bolt, find bare rock under it and decide that the trapdoor is no use.", "a pale line runs round the whole room at the height of the doorway. There's a gap all round the logs, and a trapdoor in them that leads nowhere."),
    uses, ground: S.ground, reset() { w = to = DRY; bolt = 0; hint = 0; S.reset(); }, out: me => me.x < -1.7 && me.y > 8, mood: me => me.y + 1.65 < w ? .8 : 1.1,
    tick(dt, me, cm, still) { if (!still) { const a = w; w = ease(w, to, dt * 1.7); if (a !== w) wh.rotation.z += dt * 2; hint = Math.max(0, hint - dt); if (!bolt && high() && nearHole(me.x, me.z) && me.y > L() - 3.4 && me.y < L() - 1 && !hint) { hint = 6; say("There's a trapdoor over your head. It's bolted on the other side."); } }
      raft.position.y = L(); uses[1].y = L() < .2 ? 0 : 99; bar.visible = !bolt; lid.visible = !(bolt && high()); water.position.y = water2.position.y = w; water.visible = water2.visible = w > 0; return S.tick(dt, me, cm, still); },
    state: () => ({ w, bolt, L: L() }) };
}

/* ---- The god in the well. x 15 to 31 and z 15 to 31, the player's side at z 31 and the far doors at z 15. ---- */
const LOW = -18, MID = -9, BRIM = 0, EMPTY = -30;
function well({ T, sc, mat, put, lamp, say }, how) {
  const K = kit({ T, sc, mat, put }), B = K.B; let w = MID, to = MID, arms = 0, slid = 0, got = 0, clay = 1, me0 = null;
  const G = () => Math.max(arms ? MID : LOW, w), throat = z => 1 + (31 - z) * 3 / 16;
  /* down the stair: the landing where the arms' wheel is, then the lower gallery, then the foot of the well */
  const s1 = z => Math.max(-12.5, Math.min(-8, -12.5 + (z - 23) * 4.5 / 8)), s2 = z => Math.max(-17, Math.min(-12.5, -12.5 - (z - 23) * 4.5 / 8)), s3 = z => Math.max(-30, Math.min(-17, -30 + (z - 16) * 13 / 15));
  const UPPER = { x: [15, 31.1], z: [30.9, 34], f: -8, c: -4 }, LEDGE = { x: [15, 31], z: [30.9, 34], f: 7, c: 13, climb: 0 }, strips = [[15, 17], [29, 31]].map(x => ({ x, z: [15, 31.1], f: -19, c: 99 })), FOOT = { x: [17, 29], z: [15, 31], f: -30, c: -19.2 };
  const SET = { tongue: [UPPER, { x: [22, 24], z: [11, 15.1], f: -5, c: -2.3, climb: 0 }], brim: [LEDGE, UPPER, { x: [21, 25], z: [9, 15.1], f: 7, c: 11, climb: 0, shut: 1 }],
    stopper: [UPPER, { x: [31, 34], z: [31, 34], f: -8, c: -4 }, { x: [32, 34], z: [19, 31.1], f: s1, c: -4.5 }, { x: [33.9, 37], z: [19, 23], f: -12.5, c: -4.5 }, { x: [35, 37], z: [22.9, 31.1], f: s2, c: -8.8 }, { x: [15, 37], z: [30.9, 34], f: -17, c: -13 }, { x: [12, 15.1], z: [31, 34], f: -17, c: -13 }, { x: [12, 14], z: [13, 31.1], f: s3, c: -13.2 }, { x: [12, 17.1], z: [13, 16.5], f: -30, c: -26 }, { x: [22, 24], z: [12.5, 15.1], f: -30, c: -27 }] }[how];
  const boxes = () => { const g = G(); return [...SET.filter(b => !(b.shut && clay)), ...strips, ...(how === "stopper" && w < -19 ? [FOOT] : []), { x: [20, 26], z: [14.9, 31.1], f: z => g + throat(z), c: g + 6.4, climb: 0 }, { x: [17, 29], z: [14.9, 31], f: g + 7, c: 99, climb: 0 }, { x: [21, 26.1], z: [23, 28], f: g - 9, c: g + 1.7, climb: 0 }, { x: [26, 29.1], z: [24, 26.5], f: g - 4.8, c: g - 1.9, climb: 0 }]; };
  const S = swim({ boxes, level: () => w, air: K.air("#1b2324", 62), say });
  /* the well's walls. The far one has its three doorways, one over the other */
  for (const [a, b] of [[-31, -14], [-11.5, -5], [-2.5, 7], [11, 14]]) K.box(B.stone, 15, 31, a, b, 14.7, 15); for (const [a, b, c, d] of [[-14, -11.5, 22, 24], [-5, -2.5, 22, 24], [7, 11, 21, 25]]) { K.box(B.stone, 15, c, a, b, 14.7, 15); K.box(B.stone, d, 31, a, b, 14.7, 15); }
  K.box(B.stone, 14.7, 15, -19, 14, 15, 31); K.box(B.stone, 31, 31.3, -19, 14, 15, 31); for (const [a, b] of [[-31, -17], [-13, -8], [-4, 7]]) K.box(B.stone, 15, 31, a, b, 31, 31.25); for (let y = -16; y < 13; y += 3) { K.box(B.dark, 15, 15.12, y, y + .12, 15, 31); K.box(B.dark, 30.88, 31, y, y + .12, 15, 31); K.box(B.dark, 15, 31, y, y + .12, 15, 15.1); }
  /* the collar. The way in from the foot stair is cut through its west side */ K.box(B.dark, 14.7, 17, -31, -19, 16.5, 31); K.box(B.dark, 14.7, 17, -26, -19, 15, 16.5); K.box(B.dark, 29, 31.3, -31, -19, 15, 31); K.box(B.dark, 17, 29, -30.3, -30, 15, 31); { const q = new T.Mesh(new T.CylinderGeometry(1.5, 1.5, .1, 24), B.bronze); q.position.set(23, -29.95, 23); sc.add(q); }
  /* the three floors on this side */
  const shelf = (y, top) => { K.box(B.floor, 15, 31, y - .4, y, 31, 34); K.box(B.stone, 15, 31, y, top, 34, 34.3); K.box(B.dark, 15, 31, top, top + .2, 31.25, 34.3); if (how !== "stopper" || y > 0) { K.box(B.stone, 14.7, 15, y, top, 31, 34.3); K.box(B.stone, 31, 31.3, y, top, 31, 34.3); } }; shelf(-17, -13); shelf(-8, -4); shelf(7, 13);
  for (let x = 15.5; x < 31; x += 2.1) { const q = new T.Mesh(new T.CylinderGeometry(.12, .12, 16, 8), B.bronze); q.rotation.x = Math.PI / 2; q.position.set(x, 13.3, 23); sc.add(q); } K.light("#dfeee6", 60, 23, 11.5, 23, 44); K.light("#a8c4bc", 26, 23, -3, 30.5, 26);
  /* the doorways */ for (const [y, x0, x1, h] of [[-14, 22, 24, 2.5], [-5, 22, 24, 2.5]]) { K.box(B.floor, x0, x1, y - .2, y, 11, 15); K.box(B.stone, x0 - .2, x0, y, y + h, 11, 14.7); K.box(B.stone, x1, x1 + .2, y, y + h, 11, 14.7); K.box(B.dark, x0, x1, y + h, y + h + .2, 11, 14.7); K.box(B.black, x0, x1, y, y + h, 10.9, 11); } K.box(B.floor, 21, 25, 6.8, 7, 9, 15); K.box(B.stone, 20.8, 21, 7, 11, 9, 14.7); K.box(B.stone, 25, 25.2, 7, 11, 9, 14.7); K.box(B.dark, 21, 25, 11, 11.2, 9, 14.7); K.box(B.door, 21, 25, 7, 11, 8.9, 9);
  const great = [K.box(B.dark, 21.25, 22.95, 7.05, 10.8, 14.5, 14.8), K.box(B.dark, 23.05, 24.75, 7.05, 10.8, 14.5, 14.8), K.box(B.clay, 21, 25, 7, 11, 14.55, 14.72), K.box(B.clay, 22.9, 23.1, 7, 11, 14.6, 14.9)];
  /* the god. Everything in him is measured from the water that he floats in */
  const god = new T.Group(); sc.add(god); const P = (m, ...a) => K.box(m, ...a, god);
  for (let z = 15; z < 31; z += .5) { const y = throat(z + .25); if (z >= 25.5 && z < 27.5) { P(B.pale, 20, 22.2, y - .25, y, z, z + .5); P(B.pale, 24.8, 26, y - .25, y, z, z + .5); } else P(z % 1 ? B.pale : B.log[1], 20, 26, y - .25, y, z, z + .5); }
  for (let i = 0; i < 6; i++) { const q = new T.Mesh(new T.CylinderGeometry(.05, .05, 2, 6), B.bronze); q.rotation.x = Math.PI / 2; q.position.set(22.4 + i * .45, throat(26.5) - .1, 26.5); god.add(q); }
  P(B.wood, 17, 20, 0, 6.6, 15, 31); P(B.wood, 26, 29, 0, 6.6, 15, 31); P(B.wood, 17, 29, 6.4, 7, 15, 31); P(B.pale, 22, 24, 7, 7.02, 15, 31); P(B.wood, 20, 26, 4.7, 6.4, 29, 31); P(B.wood, 20, 26, -2, .8, 30, 31);
  for (let i = 0; i < 6; i++) for (const up of [1, 0]) { if (!up && i > 0 && i < 5) continue; const q = new T.Mesh(new T.ConeGeometry(.3, 1.3, 8), B.tooth); q.position.set(20.5 + i, up ? 4.1 : 1.5, 30.6); q.rotation.x = up ? Math.PI : 0; god.add(q); } for (const x of [19, 27]) { const q = new T.Mesh(new T.SphereGeometry(.6, 14, 10), B.bronze); q.position.set(x, 5.2, 30.9); god.add(q); }
  /* his coils, hollow in the middle, with the one gap on the east side */
  P(B.wood, 17, 21, -10, 0, 15, 31); P(B.wood, 21, 29, -10, 0, 15, 23); P(B.wood, 21, 29, -10, 0, 28, 31); P(B.wood, 26, 29, -10, 0, 26.5, 28); P(B.wood, 26, 29, -10, 0, 23, 24); P(B.wood, 26, 29, -10, -4.8, 24, 26.5); P(B.wood, 26, 29, -1.9, 0, 24, 26.5); P(B.wood, 21, 26, -10, -9, 23, 28);
  const coil = (len, x, y, z) => { const q = new T.Mesh(new T.CylinderGeometry(1.1, 1.1, len, 14), B.log[Math.abs(Math.round(y)) % 3]); q.rotation.x = Math.PI / 2; q.position.set(x, y, z); god.add(q); }; for (const y of [-1, -3.4, -5.9, -8.6]) { coil(16, 17.6, y, 23); if (y === -3.4) { coil(8.6, 28.4, y, 19.4); coil(4.2, 28.4, y, 28.9); } else coil(16, 28.4, y, 23); }
  P(B.pale, 22.4, 24.8, .1, .3, 27.3, 28); const handle = P(B.bronze, 22.9, 24.2, .3, .42, 27.5, 27.62); const glow = new T.PointLight("#7ff0c0", 14, 9, .8); glow.position.set(25, -2.4, 25.3); god.add(glow);
  /* the four arms, each in its wall until the wheel sends it out */
  const arm = [[15, 19, 1], [15, 27, 1], [31, 19, -1], [31, 27, -1]].map(([x, z, k]) => ({ q: K.box(B.line, -2.5, 2.5, -19.9, -19.1, z - .6, z + .6), x: x - k * 2.4, k }));
  const wheels = []; lamp(16, 10, 33.5, 7); lamp(30, 10, 33.5, 7); lamp(16, -5, 33.5, 8); lamp(30, -5, 33.5, 8); lamp(16, -14, 33.5, 8); lamp(30, -14, 33.5, 8);
  const go = (n, t) => { to = n; say(t); }, uses = [], sheets = [[15, 31, 15, 31], [15, 31, 31, 34]];
  if (how === "tongue") uses.push({ x: 23.5, z: 26.5, near: 2, get y() { return G() + 1.9; }, name: "Reach through the bars", does: () => say("It's an arm's length too far down. The bars don't move.") }, { x: 23.5, z: 27.7, near: 3.4, get y() { return G() - 1.3; }, name: "Take the handle", does: () => { got = 1; handle.visible = false; } });
  if (how === "brim") { wheels.push(K.wheel(16, 8.2, 33.85)); uses.push({ x: 16, y: 7, z: 33.7, near: 2.2, name: "Turn the wheel", does: () => to === BRIM ? go(MID, "The water goes down again.") : go(BRIM, "The lake comes in, and it keeps coming.") }, { x: 23, y: 7, z: 14.8, get near() { return clay ? 2.6 : 0; }, name: "Hit the clay with the maul", does: () => { clay = 0; great.forEach(q => q.visible = false); say("The clay breaks, and the great door swings in."); } }, { x: 16, z: 33.7, near: 2.6, y: -8, name: "Take the stair up to the ledge", does: () => { me0.x = 17; me0.z = 32.6; me0.y = 7; say("You climb the stair back to the ledge."); } }); }
  if (how === "stopper") {
    wheels.push(K.wheel(21, -6.8, 33.85), K.wheel(21, -15.8, 33.85), K.wheel(36.85, -11.3, 21, Math.PI / 2)); sheets.push([32, 37, 19, 31], [31, 37, 31, 34], [12, 15, 13, 34]);
    uses.push({ x: 21, y: -8, z: 33.7, near: 2.2, name: "Turn the wheel that lets the water out", does: () => { if (w < MID - 1) return say("It turns, and nothing more happens."); go(arms ? EMPTY : LOW, "The drain opens with a roar."); } }, { x: 21, y: -17, z: 33.7, near: 2.2, name: "Turn the wheel that lets the lake in", does: () => go(MID, "The lake comes in, and it's rising. The stair's the quickest way out of it.") },
      { x: 36.7, y: -12.5, z: 21, near: 2.6, name: "Turn the wheel", does: () => { if (arms && w < MID - .5) return say("It won't move. He's resting on the arms."); if (Math.abs(w - MID) > .4) { slid = .3; return say("Stone slides on stone. Something knocks on wood, twice, and slides back."); } arms = arms ? 0 : 1; say(arms ? "Stone slides on stone for a long time. Nothing knocks." : "The arms slide back into the walls."); } });
    for (let z = 19; z < 31; z += .5) { K.box(B.floor, 32, 34, -18.5, s1(z + .25), z, z + .5); if (z >= 23) K.box(B.floor, 35, 37, -18.5, s2(z + .25), z, z + .5); } K.box(B.floor, 34, 37, -18.5, -12.5, 19, 23); K.box(B.stone, 34, 35, -17, -4.5, 23, 31); K.box(B.stone, 31.3, 32, -17, -4.5, 19, 31); K.box(B.stone, 37, 37.3, -17.5, -4, 18.7, 34.3); K.box(B.stone, 31.3, 37.3, -17.5, -4, 18.7, 19); K.box(B.stone, 31, 37.3, -17.5, -4, 34, 34.3); K.box(B.dark, 31.3, 37.3, -4.5, -4.2, 18.7, 34.3); K.box(B.floor, 31, 34, -8.3, -8, 31, 34); K.box(B.floor, 31, 37, -17.4, -17, 31, 34); K.box(B.stone, 34, 37, -13, -4.5, 31, 31.2); K.box(B.stone, 31.3, 34, -17, -8.3, 31, 31.2); K.box(B.stone, 34, 34.3, -8.3, -4, 31, 34); K.box(B.stone, 14.7, 15, -8.4, -3.8, 31, 34.3);
    for (let z = 16; z < 31; z += .5) K.box(B.floor, 12, 14, -31, s3(z + .25), z, z + .5); K.box(B.floor, 12, 17, -30.3, -30, 13, 16.5); K.box(B.floor, 12, 15, -17.4, -17, 31, 34); K.box(B.stone, 11.7, 12, -31, -13, 13, 34.3); K.box(B.stone, 12, 15, -17.4, -13, 34, 34.3); K.box(B.stone, 12, 17, -31, -13, 12.7, 13); K.box(B.stone, 14, 14.7, -31, -13, 16.5, 31); K.box(B.stone, 14, 14.7, -26, -13, 13, 16.5); K.box(B.dark, 12, 15, -13.2, -13, 13, 34.3); lamp(13, -26.7, 14, 8); lamp(36.5, -6, 22, 8); lamp(36, -14.5, 33.5, 8); K.light("#8fd0c0", 16, 23, -21.5, 23, 18); K.box(B.door, 22, 24, -30, -27, 15, 15.06);
  }
  const pools = sheets.map(a => K.sheet(...a));
  const TELL = {
    tongue: { name: "The handle under his tongue", done: "You have the handle", start: { x: 23, z: 32.9, y: -8, yaw: 0, pitch: -.05 }, told: `<p>Get the bronze handle that's under the god's tongue.</p><p>He's a wooden god, and he floats. The water's high at the moment, so his mouth is open in front of you. Walk in and look down through the bars in the floor. The bars don't break.</p>${SWIM}`,
      answer: `<p>The water under the bars is the same water that he's floating in. Go back out, get into the water on the right of him and dive. There's a gap between his coils, 3 metres down. Swim in through it and come up under his tongue.</p>`,
      idea: idea("the water down there is the water that he's floating in.", "they try to break the bars, or look for a hatch somewhere in his throat.", "there's green daylight in the water under the bars, and it comes in from one side.") },
    brim: { name: "Full to the brim", done: "You walked over his head", start: { x: 21, z: 32.8, y: 7, yaw: 0, pitch: -.3 }, told: `<p>Get through the great door on the other side of the well. It's stopped up with red clay, and you have a maul that breaks clay.</p><p>You've put the handle on the wheel at the left-hand end of the ledge. The walls lean out over the water, so there's no way of climbing round.</p>${SWIM}`,
      answer: `<p>Fill the well to the brim. His mouth stops in front of a blank wall, and that looks like a mistake. But the top of his head is level with the ledge now, and it reaches all the way to the great door. Walk across and break the clay.</p>`,
      idea: idea("the top of his head is a floor as well.", "they think that the brim is no use, because his mouth opens on bare stone.", "the top of his head is flat, and a pale strip is worn across it from this side to the other. They've seen it from the first minute.") },
    stopper: { name: "The stopper", done: "You got to the foot of the well", start: { x: 23, z: 32.9, y: -8, yaw: 0, pitch: -.35 }, told: `<p>Get to the green door at the very bottom of the well.</p><p>The wheel on this gallery lets the water out. On the gallery below there's one that lets the lake in. On the landing between them is a third, and you've turned it before. Four stone arms came a hand's breadth out of the walls under the god, knocked on wood and went back in.</p><p>The stair is at the right-hand end of this gallery.</p>${SWIM}`,
      answer: `<p>When the god comes down he sits on the drain, and the water that's left can't get out. So do it while the water's high and he's floating clear. Dive down the stair to the wheel on the landing and turn it. The arms slide out under him. Then let the water out. He hangs on the arms and the whole well empties.</p>`,
      idea: idea("he's what's stopping the drain.", "they turn the drain wheel again, or look for another drain. They've also tried the wheel on the landing, and it seemed to be broken.", "the roar stops at the very moment that he touches the bottom.") }
  }[how];
  return { ...TELL, drops: 1, deadly: 1, uses, ground: S.ground, holds: () => how === "brim" ? "the maul" : "",
    reset() { w = to = MID; arms = slid = got = 0; clay = 1; handle.visible = how === "tongue"; great.forEach(q => q.visible = true); S.reset(); },
    out: me => how === "tongue" ? got : how === "brim" ? me.z < 12.5 && me.y > 6 : me.y < -29 && me.z < 17 && me.x > 20.5 && me.x < 25.5, mood: me => me.y + 1.65 < w ? .9 : 1.15,
    tick(dt, me, cm, still) { me0 = me;
      if (!still) { const a = w; w = ease(w, to, dt * (to === EMPTY ? 4 : to === MID && w < MID && how === "stopper" ? .8 : 2.2)); if (a !== w) { wheels.forEach(q => q.rotation.z += dt * 1.5); if (w === LOW && to === LOW) say("The god comes to rest on the bottom, and in the same moment the roar stops. The rest of the water stays where it is.", 7000); if (w === EMPTY) say("The last of the water goes down the drain. The god hangs over it on four stone arms.", 6000); if (w === BRIM && how === "brim") say("The water stops at the brim. The god's mouth is open in front of a blank stone wall.", 7000); } slid = arms ? Math.min(3, slid + dt * 1.5) : Math.max(0, slid - dt * 1.5); }
      god.position.y = G(); glow.intensity = G() > LOW + 1 ? 14 : 0; for (const q of arm) q.q.position.x = q.x + q.k * slid; pools.forEach((q, i) => { q.position.y = w; q.visible = i !== 1 ? w > EMPTY + .1 : w > -17 && w < -13 || w > -8 && w < -4; }); return S.tick(dt, me, cm, still); },
    state: () => ({ w, G: G(), arms, got, clay, breath: S.breath }) };
}
const mine = { xblogs: logs, xbtongue: e => well(e, "tongue"), xbbrim: e => well(e, "brim"), xbstopper: e => well(e, "stopper") }, TITLES = { xblogs: "The hall of logs", xbtongue: "The handle under his tongue", xbbrim: "Full to the brim", xbstopper: "The stopper" };
for (const k in mine) mine[k].title = TITLES[k];
Object.assign(window.PUZZLES3D.all, mine); window.PUZZLES3D.sets.push(["Xal-Bok", ["xblogs", "xbtongue", "xbbrim", "xbstopper"]]);
})();
