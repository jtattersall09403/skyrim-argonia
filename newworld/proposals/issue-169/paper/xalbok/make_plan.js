/* Writes plan.json (what the plan checker reads) and section.svg (a cut through the building with its real heights).
     node newworld/proposals/issue-169/paper/xalbok/make_plan.js
   Metres. Heights are from the face of the lake, which is 0. x runs east and y runs south, so the front is at the big end of y. The design's tables take their figures from here. */
const fs = require("fs"), path = require("path");
const WATER = { low: -18, high: -9, brim: 0 };
const GOD = { crown: 7, mouth: 1, eyes: 5.5, gap: [-4, -2], under: -10 };   // from the water, whatever height it's at
/* level, x, y, width, depth, floor, top of the ceiling */
const R = {
  "front passage": ["front", 6, 54, 4, 10, 1, 4.5], "outer washing room": ["front", 2, 42, 12, 12, -3.5, 5], "way under the water": ["front", 6, 36, 4, 6, -3.5, -1.2], "inner washing room": ["front", 4, 30, 8, 6, -3.5, 5],
  "first stair": ["front", 6, 22, 4, 8, 0.5, 11], ledge: ["front", 2, 16.8, 12, 5.2, 7, 12], "ledge watching room": ["front", 14, 17.5, 5, 4.5, 7, 10.5],
  well: ["well", 0, 0, 16, 16.8, -20, 13], collar: ["well", 2, 0.4, 12, 16, -28, -20], "foot of the well": ["bottom", 2, 2, 12, 12, -33, -28],
  "near stair": ["well", -6, 17.3, 5.4, 9, -20, 11], "stair's lowest arch": ["low", -3, 14, 3, 3.3, -20, -17],
  "upper gallery": ["high", 1, 16.8, 14, 6.2, -8, -1], "upper watching room": ["high", 15, 17.5, 5.5, 5.5, -8, -4.5], "lower gallery": ["low", 1, 16.8, 14, 6.2, -17, -11],
  "raft hall": ["high", -13.5, 17.3, 7.5, 9, -11.2, -4], "behind the figure": ["high", -16.5, 20, 3, 2.6, -8.8, -6.2], "dry store": ["high", -25, 17, 8.5, 8, -8.8, -5],
  "lower doorway": ["low", 6, -3, 4, 3, -17, -13.5], "hall of the bowl": ["low", 1, -15, 14, 12, -17, -12], "bowl gate": ["low", 6, -17, 4, 2, -17, -13.5], "hatching hall": ["low", -6, -35, 28, 18, -17, -8.6],
  "nurses' way": ["low", -10, -32, 19.5, 2, -17, -14.9], "nurses' way, west end": ["low", -13, -32, 3, 13, -17, -14.6], "low clayed door": ["low", -7, -18.8, 1, 1.6, -17, -14.5], "hall of trees": ["low", -22, -19, 15, 13, -17, -10.5], "drying loft": ["low", -32, -17, 9.4, 9, -17, -4],
  "upper doorway": ["high", 6, -3, 4, 3, -8, -4.5], "upper hall": ["high", 1, -17, 14, 14, -8, -2.5], "burning place": ["high", 15, -15, 7, 7, -8, -2.5], "way of the blades": ["high", 6, -22, 4, 5, -8, -4.5], "hall of roots": ["high", -4, -40, 24, 18, -8, -0.6], "slime room": ["high", -18, -38, 13.4, 13, -8, -2.5], "clayed way": ["high", -12, -25, 3, 16, -8, -5], "clayed way, east end": ["high", -9, -12, 10, 3, -8, -5],
  "great doorway": ["brim", 6, -3, 4, 3, 7, 11], "robing room": ["brim", 1, -15, 14, 12, 7, 12], "offering room": ["brim", 15.5, -17, 13, 13, 7, 13], "offering hole": ["brim", 18, -12, 1.5, 1.5, -2.5, 7], "woodcarver's doorway": ["brim", 16, 6, 1.6, 2, 7, 10], "woodcarver's room": ["brim", 17.6, 3, 8, 9, 7, 11],
  "keepers' stair": ["bottom", 14, 5, 10, 4, -42, -29.5], "quiet room": ["bottom", 24, 3, 8, 8, -42.5, -38.5], "the yard": ["bottom", 32, -9, 44, 32, -43.5, -33.5], "the beast's hole": ["bottom", 76, 3, 18, 5.5, -48, -39.5], "the deep cave": ["bottom", 94, -30, 60, 60, -61, -48],
  "room of warriors": ["bottom", 33, 23, 10, 10, -42.5, -38], "under the clay floor": ["bottom", 34, 28, 8, 5, -45.5, -42.5], "the nine's way": ["bottom", 16, 33, 23, 2, -45.5, -43.2] };
const LEVELS = { front: "The front and the ledge", brim: "The kings' floor, at the brim", high: "The high floor", low: "The low floor", well: "The well and the stair beside it", bottom: "The bottom" };
const boxes = Object.entries(R).map(([n, [, ...r]]) => [n, ...r]), chain = (...L) => L.slice(1).map((b, i) => [L[i], b]);
const open = [...chain("front passage", "outer washing room", "way under the water", "inner washing room", "first stair", "ledge", "ledge watching room"), ...chain("ledge", "well", "collar", "foot of the well", "keepers' stair", "quiet room", "the yard", "the beast's hole", "the deep cave"),
  ...chain("ledge", "near stair", "stair's lowest arch", "well"), ...chain("well", "upper gallery", "near stair", "lower gallery", "well"), ["upper gallery", "upper watching room"], ["well", "upper watching room"], ["well", "near stair"], ["ledge watching room", "well"],
  ...chain("near stair", "raft hall", "behind the figure", "dry store"), ...chain("well", "lower doorway", "hall of the bowl", "bowl gate", "hatching hall", "nurses' way", "nurses' way, west end", "hall of trees", "drying loft"), ...chain("hatching hall", "low clayed door", "hall of trees"),
  ...chain("well", "upper doorway", "upper hall", "way of the blades", "hall of roots", "slime room", "clayed way", "clayed way, east end", "upper hall", "burning place", "offering hole", "offering room", "robing room", "great doorway", "well"), ...chain("well", "woodcarver's doorway", "woodcarver's room"),
  ...chain("the yard", "room of warriors", "under the clay floor", "the nine's way")];
const levels = Object.entries(LEVELS).map(([m, name]) => ({ name, rooms: Object.entries(R).filter(([, r]) => r[0] === m).map(([n, [, x, y, w, h]]) => [n, x, y, w, h]), ways: [], marks: [] }));
/* What the machinery does. `water` is the well's height. Both levers stand in a watching room whose gate and shutter are down while anything moves, so nobody is ever in him or on him then. The one exception is the last way out, where the screen is dark. */
const LOW = { water: "low" }, HIGH = { water: "high" }, BRIM = { water: "brim" }, DRY = { water: ["low", "high"] }, links = [
  ["shore", "outer washing room", {}], ["outer washing room", "way under the water", {}], ["way under the water", "inner washing room", {}], ["inner washing room", "ledge", {}], ["ledge", "ledge watching room", {}], ["ledge", "near stair", { t1: 1 }],
  ["near stair", "upper gallery", DRY], ["near stair", "lower gallery", LOW], ["near stair", "raft hall", DRY], ["raft hall", "dry store", HIGH], ["upper gallery", "upper watching room", { leverkey: 1 }],
  ["lower gallery", "in his mouth, low", LOW], ["in his mouth, low", "hall of the bowl", LOW], ["hall of the bowl", "hatching hall", { bowl: 1 }], ["hatching hall", "the ninth nest", {}], ["the ninth nest", "hall of trees", {}], ["hatching hall", "hall of trees", { clay0: 1 }], ["hall of trees", "drying loft", { t2: 1 }],
  ["upper gallery", "in his mouth, high", HIGH], ["in his mouth, high", "upper hall", HIGH], ["in his mouth, low", "behind his eyes", { water: "low", eyekey: 1 }], ["in his mouth, high", "behind his eyes", { water: "high", eyekey: 1 }],
  ["upper hall", "hall of roots", { rootkey: 1 }], ["hall of roots", "the porch", {}], ["the porch", "slime room", { t3: 1, slime: 0 }, "oneway", "bars drop behind them until one of the two is dead"], ["the porch", "slime room", { t3: 1, slime: 1 }], ["slime room", "upper hall", { slime: 1, clay1: 1 }],
  ["upper gallery", "under his tongue", HIGH], ["under his tongue", "in his mouth, high", { water: "high", handle: 1 }], ["upper gallery", "the foot, drowned", HIGH], ["ledge", "the foot, drowned", BRIM],
  ["ledge", "his crown", BRIM], ["his crown", "robing room", { water: "brim", clay2: 1, doorkey: 1 }], ["his crown", "woodcarver's room", BRIM], ["robing room", "offering room", { t4: 1 }],
  ["in his mouth, low", "foot of the well", { water: "low", handle: 1 }], ["foot of the well", "quiet room", { water: "low", kingskey: 1 }], ["quiet room", "the yard", { boss: 0 }, "oneway", "a bronze gate drops behind them until one of the two is dead"], ["quiet room", "the yard", { boss: 1 }], ["the yard", "room of warriors", { boss: 1 }],
  ["room of warriors", "under the clay floor", { floor: 1 }], ["under the clay floor", "the nine's way", { t5: 1 }], ["the nine's way", "his crown", { water: "brim", ring: 1 }, "oneway", "the hatch in the top of his head has no handle on the outside"],
  ["shore", "out, with all five read", { t5: 1 }]];
const once = (at, d, set, cond) => ({ at, do: d, ...(cond ? { if: cond } : {}), set, once: true }), again = (at, d, cond, set) => ({ at, do: d, if: cond, set });
const acts = [
  once("ledge", "read the Tablet of the Jewel", { t1: 1 }), once("hall of the bowl", "tip the bowl under the spout", { bowl: 1 }), once("hall of trees", "read the Tablet of the Trees", { t2: 1 }), once("drying loft", "climb above the line for the lever room's key", { leverkey: 1 }),
  again("upper watching room", "bring him to the high floor", LOW, HIGH), again("upper watching room", "let him down to the low floor", HIGH, LOW),
  once("dry store", "take the key with an eye on it from the dry store", { eyekey: 1 }), once("behind his eyes", "look out through his eyes at the gallery floor", { saw: 1 }, HIGH), once("upper gallery", "lift the stone that's his eye", { rootkey: 1 }, { saw: 1 }),
  once("the porch", "read the Tablet of the Knot", { t3: 1 }), once("slime room", "beat the voriplasm", { slime: 1, maul: 1 }), once("slime room", "break the clay in the slime room's doorway", { clay1: 1 }, { maul: 1, slime: 1 }), once("hatching hall", "break the clay in the low door", { clay0: 1 }, { maul: 1 }),
  once("under his tongue", "pull the handle out from under the bars", { handle: 1 }),
  again("ledge watching room", "fill the well to the brim", { handle: 1, water: ["low", "high"] }, BRIM), again("ledge watching room", "let him down from the brim", { handle: 1, water: "brim" }, HIGH),
  once("woodcarver's room", "take the woodcarver's key", { doorkey: 1 }), once("his crown", "break the clay off the great door", { clay2: 1 }, { maul: 1 }), once("robing room", "read the Tablet of the Coils", { t4: 1 }), once("offering room", "break the clay egg, and the kings' key falls", { egg: 1 }, { maul: 1 }), once("upper hall", "find the kings' key in the burning place", { kingskey: 1 }, { egg: 1 }),
  once("the yard", "beat the wamasu", { boss: 1 }, { maul: 1 }), once("room of warriors", "break the floor under the warriors", { floor: 1 }, { maul: 1 }), once("under the clay floor", "read the Tablet of the Warriors", { t5: 1 }), again("the nine's way", "pull the nine's ring", {}, { water: "brim", ring: 1 })];
const flags = ["t1", "t2", "t3", "t4", "t5", "bowl", "leverkey", "eyekey", "saw", "rootkey", "slime", "maul", "clay0", "clay1", "handle", "doorkey", "clay2", "egg", "kingskey", "boss", "floor", "ring"];
/* Every lock: between which two places, what it is, and what opens it. A plain one can be picked. */
const locks = [["upper gallery", "upper watching room", "key only", "leverkey"], ["in his mouth, low", "behind his eyes", "key only", "eyekey"], ["in his mouth, high", "behind his eyes", "key only", "eyekey"], ["upper hall", "hall of roots", "key only", "rootkey"], ["his crown", "robing room", "key only", "doorkey"], ["foot of the well", "quiet room", "key only", "kingskey"]];
/* Every puzzle: what's done or where it leads (neither can be left out), the room that its clue is in and the light there, what fails first, and the thing that's done at the bottom of it. */
const P = (no, name, size, at, clue, light, wrong, under) => ({ no, name, size, do: at, clue, light, wrong, under });
const puzzles = [
  P(1, "The washing rooms", "small", "way under the water", "outer washing room", "daylight from the front door", "looking for a door in the walls", "dive"),
  P(2, "The bowl", "middling", "tip the bowl under the spout", "hall of the bowl", "moss", "standing in the middle, seeing the gate lift and running for it", "stand on the right spot"),
  P(3, "The ninth nest", "small", "the ninth nest", "hatching hall", "glowing moss in the nests", "the clay door at the west end", "look where she stood"),
  P(4, "The drying loft", "small", "climb above the line for the lever room's key", "drying loft", "moss above the line", "searching the jars and the lower pegs", "climb"),
  P(5, "The floor that floats", "middling", "take the key with an eye on it from the dry store", "raft hall", "a lamp of glowing fungus", "diving under the raft", "walk behind the figure"),
  P(6, "His eyes", "middling", "lift the stone that's his eye", "upper gallery", "daylight from the well", "pressing the gallery's walls and its one carved face", "look from somewhere else"),
  P(7, "The hall of roots", "middling", "the porch", "hall of roots", "glowing roots", "killing the man on the floor, then walking in or running for it", "climb"),
  P(8, "Under his tongue", "big", "pull the handle out from under the bars", "in his mouth, high", "daylight from the well", "breaking the bars, or reaching through them", "dive"),
  P(9, "To the brim", "middling", "his crown", "ledge", "daylight from the well", "pulling the lever again, or going down to look for his mouth", "walk over him"),
  P(10, "The worn line", "small", "take the woodcarver's key", "his crown", "daylight from the well", "breaking the clay off the great door, which is still locked", "follow the other branch"),
  P(11, "The clay egg", "middling", "find the kings' key in the burning place", "offering room", "a slit to the sky", "reaching between the bars, or looking for a way down here", "go back to a room under this one"),
  P(12, "Down his throat", "big", "foot of the well", "woodcarver's room", "daylight from the well", "diving for the door with a drop on it", "send the water away"),
  P(13, "The wall of warriors", "big", "break the floor under the warriors", "room of warriors", "a lamp of glowing fungus", "breaking the clay door in the side wall", "break what they stand on")];
/* Every piece of water, each height it stands at, and each way out: [what, its lowest point, its highest, where, the ceiling over it]. */
const stair = ["stair", -20, 7, "the near stair, which comes up out of the water at every height", 11];
const waters = [
  { name: "washing rooms", heights: [0], out: [["steps", -3.5, 1, "a flight at each end, down to the bottom", 5]] },
  { name: "well", heights: Object.values(WATER), out: [stair] },
  { name: "low halls and lower gallery", heights: [WATER.high, WATER.brim], out: [stair] }, { name: "high halls and upper gallery", heights: [WATER.brim], out: [stair] },
  { name: "raft hall", heights: [WATER.high, WATER.brim], out: [stair] }, { name: "dry store", heights: [WATER.brim], out: [stair] },
  { name: "under his tongue", heights: [WATER.high], out: [["ledge with a step", -11, -10, "the wooden shelf, a metre under the water", WATER.high + GOD.mouth]] },
  { name: "foot of the well, drowned", heights: [WATER.high, WATER.brim], out: [stair] },
  { name: "the yard and the hole", heights: [-43.2, -42.55], out: [["slope", -48, -42.5, "up out of the hole and up the floor to the shelf", -39.5]] }];
/* Every creature, by its race's record, with the attacks that the design gives it. `changed`: the ones whose chance we raise from nothing on the record. `hides`: where it has to fit out of sight. */
const creatures = [
  { race: "WamasuRace", attacks: ["Attack1", "Attack2", "AttackLeft1", "AttackRight1", "AttackLeft2"], changed: ["AttackLeft1", "AttackRight1", "AttackLeft2"], hides: ["the beast's hole"] },
  { race: "VoriplasmRace01", attacks: ["Attack2", "AttackLeft1", "AttackLeft2", "ForwardPowerShort"] },
  { race: "BW21_SmallLeechRace", attacks: ["AttackLeft1", "AttackRight1", "ForwardPowerShort", "HorkerSwim"], hides: ["way under the water"] }, { race: "BW21_MediumLeechRace", attacks: ["AttackLeft1", "AttackRight1", "ForwardPowerShort", "HorkerSwim"] },
  { race: "ArgonianSkeletonRace", attacks: ["attackStart1HMSwipe", "attackStart1HMForwardPower", "attackStart2HMSlash", "attackStart2HMForwardPowerChop"] }];
const d = { id: "xalbok", name: "Xal-Bok", levels, boxes, open, waters, creatures, locks, puzzles, start: "shore", goal: "out, with all five read", exit: "shore", outside: ["shore", "out, with all five read"], locked: ["slime room", "the yard"], fights: ["beat the voriplasm", "beat the wamasu"],
  state: { water: "low", ...Object.fromEntries(flags.map(f => [f, 0])) }, links, acts, needed: acts.map(a => a.do).filter(a => !/^let him down from|^break the clay in|^pull the nine/.test(a)) };
fs.writeFileSync(path.join(__dirname, "plan.json"), JSON.stringify({ dungeons: [d] }, null, 1).replace(/\n {5,}/g, " ") + "\n");

/* the section, looking west: south is on the right, where the player stands, and north is on the left, where the far doors are. Three small ones beside it show the well alone at each height */
const s = [], K = 9, X = y => 380 + y * K, Y = h => 190 - h * K, r = (y0, y1, lo, hi, fill, more) => s.push(`<rect x="${X(y0)}" y="${Y(hi)}" width="${(y1 - y0) * K}" height="${(hi - lo) * K}" fill="${fill}" ${more || ""}/>`), t = (y, h, words, more) => s.push(`<text x="${X(y)}" y="${Y(h)}" ${more || ""}>${words}</text>`);
const AIR = "#f6edd6", WET = "#7fb0ba", WOOD = "#6d4a2b", LINE = 'stroke="#2c2117" stroke-width="1.5"', WIDE = 1470, TALL = 700;
s.push(`<rect width="${WIDE}" height="${TALL}" fill="${AIR}"/><path d="M0 ${Y(-3)}L${X(-41)} ${Y(2)}H${X(-36)}V${Y(14)}H${X(-18)}V${Y(17)}H${X(0)}V${Y(13)}H${X(17)}V${Y(17)}H${X(24)}V${Y(13)}H${X(36)}V${Y(7)}H${X(55)}V${Y(1)}H${X(68)}L${X(74)} ${Y(-3)}V${TALL}H0Z" fill="#cdb78f"/>`);
const rooms = names => { for (const n of names) { const [, , y, , w, f, c] = R[n]; r(y, y + w, f, c, AIR, LINE); } };
rooms(["front passage", "outer washing room", "way under the water", "inner washing room", "first stair", "robing room", "great doorway", "upper hall", "upper doorway", "way of the blades", "hall of roots", "hall of the bowl", "lower doorway", "bowl gate", "hatching hall", "foot of the well", "collar", "well", "ledge", "upper gallery", "lower gallery", "the yard"]);
r(42, 54, -3.5, 0, WET); r(36, 42, -3.5, -1.2, WET); r(30, 36, -3.5, 0, WET);
r(0, 16.8, -20, WATER.low, WET); r(5, 12, -28, WATER.low, AIR);
const god = (x, w, wet) => { const gx = y => x(y), gy = h => Y(w + h); s.push(`<path d="M${gx(.4)} ${gy(GOD.under)}V${gy(GOD.mouth)}H${gx(5)}V${gy(GOD.under)}ZM${gx(12)} ${gy(GOD.under)}V${gy(GOD.mouth)}H${gx(16.4)}V${gy(GOD.under)}ZM${gx(.4)} ${gy(GOD.crown)}H${gx(16.4)}V${gy(GOD.crown - 3)}L${gx(10)} ${gy(GOD.mouth + 2.6)}H${gx(.4)}Z" fill="${WOOD}" stroke="#2c2117"/><path d="M${gx(15.6)} ${gy(GOD.crown)}V${gy(GOD.crown + 2)}" stroke="${WOOD}" stroke-width="5"/><path d="M${gx(5)} ${gy(GOD.mouth)}H${gx(12)}" stroke="#2c2117" stroke-width="2" stroke-dasharray="3 3"/>`); if (wet) s.push(`<path d="M${gx(12)} ${gy(GOD.gap[1])}H${gx(16.4)}V${gy(GOD.gap[0])}H${gx(12)}Z" fill="${WET}"/>`); };
god(X, WATER.low);
r(0, 16.8, 13, 13.7, "#cdb78f", LINE); for (let y = 6; y < 11.5; y += .9) r(y, y + .55, 13, 13.7, AIR);
s.push(`<path d="M0 ${Y(0)}H${X(-41)}" stroke="#1f5f8b" stroke-width="2" stroke-dasharray="7 6"/>`); t(-41.5, .8, "The lake, 0", 'fill="#1f5f8b"');
for (const [y, h, w] of [[-9, 7.6, "Robing room, 7"], [-10, -7.4, "Upper hall, -8"], [-31, -7.4, "Hall of roots, -8"], [-9, -16.4, "Hall of the bowl, -17"], [-26, -16.4, "Hatching hall, -17"], [19.6, 7.5, "Ledge, 7"], [20, -7.4, "High, -8"], [20, -16.4, "Low, -17"], [48, .6, "Washing"], [33, .6, "rooms"], [8, -32.4, "Foot, -33"], [7, -43, "The yard, -42.5 to -43.5"], [8.4, -13, "The god"]]) t(y, h, w, 'text-anchor="middle" font-size="12"');
[["Low", WATER.low], ["High", WATER.high], ["To the brim", WATER.brim]].forEach(([name, w], i) => { const x0 = 1060 + i * 140, x = y => x0 + y * 6.3; s.push(`<rect x="${x(0)}" y="${Y(13)}" width="${16.8 * 6.3}" height="${33 * K}" fill="${AIR}" ${LINE}/><rect x="${x(.4)}" y="${Y(-20)}" width="${16 * 6.3}" height="${8 * K}" fill="${AIR}" ${LINE}/><rect x="${x(2)}" y="${Y(-28)}" width="${12 * 6.3}" height="${5 * K}" fill="${AIR}" ${LINE}/><rect x="${x(0)}" y="${Y(w)}" width="${16.8 * 6.3}" height="${(w + 20) * K}" fill="${WET}"/>`); if (w > WATER.low) s.push(`<rect x="${x(.4)}" y="${Y(-20)}" width="${16 * 6.3}" height="${8 * K}" fill="${WET}"/><rect x="${x(2)}" y="${Y(-28)}" width="${12 * 6.3}" height="${5 * K}" fill="${WET}"/>`); else s.push(`<rect x="${x(5)}" y="${Y(w)}" width="${7 * 6.3}" height="${10 * K}" fill="${AIR}"/>`); god(x, w, w > WATER.low); for (const h of [7, -8, -17]) s.push(`<path d="M${x(-1.6)} ${Y(h)}H${x(0)}" stroke="#a3271b" stroke-width="5"/><path d="M${x(16.8)} ${Y(h)}H${x(18.4)}" stroke="#1f5f8b" stroke-width="5"/>`); s.push(`<text x="${x(8.4)}" y="${Y(15)}" text-anchor="middle" font-weight="700">${name}</text>`); });
s.push(`<text x="1040" font-size="12" y="${Y(-37)}">Red: the far doors, on the north side. Blue: where you stand, on the south side.</text><text x="1040" font-size="12" y="${Y(-39)}">Low: through his mouth, and it's dry inside him down to the foot.</text><text x="1040" font-size="12" y="${Y(-41)}">High: through his mouth one floor up, with water under the bars.</text><text x="1040" font-size="12" y="${Y(-43)}">To the brim: over the top of his head.</text>`);
fs.writeFileSync(path.join(__dirname, "section.svg"), `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${WIDE} ${TALL}" font-family="Alegreya Sans,sans-serif" font-size="14" fill="#2c2117" role="img" aria-label="Xal-Bok cut from north to south, with the god at low water, and beside it the well alone at each of its three heights">${s.join("")}</svg>\n`);
console.log(boxes.length, "spaces,", links.length, "ways,", acts.length, "acts");
