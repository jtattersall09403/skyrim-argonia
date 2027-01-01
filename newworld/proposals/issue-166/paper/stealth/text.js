/* Everything the map draws of Fort Blackdoor besides the squares and the rounds in geo.js: who stands where, and what stands beside them. The words about the place are in ../../pages/stealth.js. */
const G = geometry();
const T = (id, kind, map, at, o) => ({ id, kind, map, at, ...o });
const lampAt = id => { const l = LAMPS.find(x => x[0] === id); return T(id, /fire|coals/.test(id) ? "fire" : "lamp", l[1], [l[2], l[3]], { light: l[4], glow: 1, solid: false }); };
const boxAt = b => T(b[0], b[1], b[2], [b[3], b[4]], { size: b.slice(5), solid: true });
const man = (id, name, o) => { const r = ROUNDS[id]; return { id, name, map: r.map, at: r.at, see: 60, wide: 95, hear: 1, far: r.out || r.map === "field" ? 40 : 17, life: 2, speed: 4.4, shout: 16, face: r.face || (r.patrol && r.patrol[0].face), ...(r.patrol ? { patrol: r.patrol.map(({ at, wait, face }) => ({ at, wait, face })) } : {}), ...(r.state ? { state: r.state } : {}), ...o }; };
const foes = [
  man("lookout", "A Khajiit woman with a longbow", { holds: true }), man("spear", "An Argonian man with a spear"),
  man("carrier", "An Argonian woman with a torch"), man("bucket", "A young Argonian woman with a bucket"), man("jailer", "The jailer, an Argonian man", { life: 4 }), man("drafts", "An Argonian woman on her way to the jailer"),
  man("cook", "The cook, a Breton man"), man("mender", "The armourer, an Imperial woman"), man("porter", "The porter, an Argonian woman", { life: 4 }), man("groom", "An old Argonian man in the stable"), man("bracken", "An Argonian man asleep in the moss"),
  man("sleep1", "An Argonian woman asleep"), man("sleep2", "An Argonian man asleep on his back"), man("sleep3", "An Argonian woman in the far bunk"), man("lamp", "An Argonian man with a torch"), man("stairman", "An Argonian woman against the door", { life: 4 }),
  man("sentry1", "The Argonian man on the south wall"), man("sentry2", "The Argonian woman on the east wall"), man("thief", "An Argonian man who steals from the others"), man("slops", "The tanner, an Argonian woman"),
  man("leader", "Deetum, the bandits' leader, an Argonian man", { life: 8, stays: true }), man("guard", "An Argonian woman at the head of the stair", { life: 4, stays: true }),
  { id: "above", map: "gutter", at: [27, 7], face: "S", state: "still", name: "The jailer, overhead", see: 60, hear: 1, holds: true, stays: true, life: 4 },   // the jailer's place on the map of the drain under him: minds.js moves him
  { id: "captive", map: "cellar", at: [31, 14], face: "W", name: "Heedul, a young Argonian man", friend: true }
];
const IRON = { size: [1.9, 1.9, .04], colour: "#4a4f55" };
const things = [
  ...TRUNKS.map(([x, y], i) => T("trunk" + i, "pillar", "field", [x, y], { size: [.9, .9, 2.4] })), ...LAMPS.map(l => lampAt(l[0])), ...BOXES.map(boxAt),
  T("road", "box", "field", [59, 42], { size: [31, 3, .01], colour: "#b59c6c" }), T("nails", "plate", "field", [16, 20.5], { size: [1, 2, .02], solid: false, colour: "#8a6a55" }),
  ...[9.5, 13.5, 20.5].flatMap((y, i) => [T("iron" + i, "plate", "cellar", [27.5, y], IRON), T("under" + i, "plate", "gutter", [27.5, y], IRON)]),
  T("ratholeN", "box", "cellar", [12, 13], { size: [.3, .7, .3], colour: "#2c2117" }), T("ratholeS", "box", "cellar", [12, 21], { size: [.3, .7, .3], colour: "#2c2117" }),
  T("moss", "cyl", "ground", [8, 24], { size: [2, 1.6, .8], colour: "#6f7f4a" }), T("mace", "ball", "ground", [7, 27.5], { size: [.8, .8, .8], colour: "#3a3d42" }), T("worn", "plate", "ground", [5, 26], { size: [.8, .8, .02], solid: false, colour: "#e3d3a4" }), T("plaster", "box", "ground", [.9, 27.5], { size: [.3, 1.1, .05], solid: false, colour: "#c9a27a" }),
  T("purse", "item", "first", [22, 26]), T("tailbands", "box", "first", [29, .7], { size: [3, .35, .3], colour: "#b9873a" }), T("burningbow", "item", "first", [40, 1], { size: [.5, 1, .2] }), T("fig", "root", "first", [40, 24], { size: [1, 7, 1], colour: "#55783f" }),
  ...["third"].flatMap(m => G[m].flatMap((r, y) => r.flatMap((c, x) => c === "k" || c === "p" ? [T("bits" + x + "_" + y, "plate", m, [x, y], { size: [.55, .45, .02], turn: 0, solid: false, colour: c === "k" ? "#b98b3e" : "#8a4b2e" })] : []))),
  T("boards", "plate", "first", [24.5, 21.5], { size: [16, 9.6, .01], solid: false, colour: "#c9ab78" }),
  T("oil", "cyl", "top", [19, 18], { size: [5, 3, .01], solid: false, colour: "#3b2c17" }), T("hanglamp", "cyl", "top", [19, 18], { size: [1, 1, .4], up: 4, solid: false, colour: "#e0b13a" }),
  T("well-n", "box", "third", [24, 2.5], { size: [4, 1, 5], colour: "#1f1d1c" }), T("well-w", "box", "third", [22.5, 4], { size: [1, 4, 5], colour: "#1f1d1c" }), T("well-e", "box", "third", [25.5, 3], { size: [1, 2, 5], colour: "#1f1d1c" }),   // the tower goes on round its well
  ...["ground", "first", "third"].map(m => T("tower" + m, "box", m, [24, m === "third" ? 8.6 : 6], { size: m === "third" ? [4.8, 5.6, 5] : [5, 11, 5], colour: "#1f1d1c" })),
  T("vine", "root", "third", [25.3, 3.2], { size: [.7, 1.4, 2.6], up: 1, solid: false, colour: "#4a4a35" }), T("loose", "plate", "first", [14, 18], { size: [.9, .9, .02], solid: false, colour: "#c9ab78" }),
  T("bones", "box", "third", [25.2, 3], { size: [.8, .3, .3], solid: false, colour: "#e8e2cf" }), T("bones2", "box", "cellar", [23, 3], { size: [.8, .3, .3], solid: false, colour: "#e8e2cf" }),
  T("silver", "table", "third", [27, 18], { size: [.6, 1.2, 1], solid: false }), T("rungs", "ladder", "third", [25, 4], { size: [.3, .6, 5] }),
  T("chest", "chest", "top", [21, 14]), T("workbench", "table", "top", [21, 23.3], { size: [2.4, .6, .9] }),
  T("post", "cyl", "field", [40, 46], { size: [2, 1, 5], solid: false }),
  T("frontdoor", "door", "field", [43, 34], { size: [2, 0.3, 2.6] }),
  T("hatchladder", "ladder", "cellar", [1, 4], { size: [0.3, 1, 1] }),
  T("rice", "crate", "cellar", [1, 19], { size: [0.4, 17, 1.1], solid: false }),
  T("cask", "barrel", "cellar", [14, 13], { size: [1, 1, 1.8], solid: false }),
  T("jailtable", "table", "cellar", [27, 2], { size: [0.9, 0.6, 0.8], solid: false }),
  ...[11, 13, 17].map(y => T("bars" + y, "gate", "cellar", [29, y], { turn: 90 })), T("cellsteps", "stairs", "cellar", [29.5, 25], { size: [2, 1, .1] }), T("rubble", "crate", "cellar", [31.6, 28], { size: [1.2, 1, 1.3], solid: false, colour: "#8d8674" }),
  T("reedmat", "box", "cellar", [34, 3], { size: [.6, .6, .05], up: .6, solid: false, colour: "#c9ab58" }), T("hide", "box", "third", [27, 5], { size: [.15, 1, 1.5], solid: false, colour: "#a9764a" }),
  T("bench", "chair", "cellar", [34, 2], { size: [1, 0.6, 0.5] }),
  T("cellarstair", "stairs", "cellar", [37, 1], { size: [1, 1.5, 0.1] }),
  T("rattorch", "torch", "cellar", [10, 13], { size: [0.25, 0.25, 0.4], solid: false, hidden: true, light: 4, up: 1 }),
  T("jailtorch", "torch", "cellar", [28, 9], { size: [0.25, 0.25, 0.4], solid: false, hidden: true, light: 4, up: 1 }),
  T("downstair", "stairs", "ground", [37, 1], { size: [1, 1.5, 0.1] }),
  T("kitchendoor", "door", "ground", [26, 27], { size: [1, 0.15, 2.2], solid: false, blind: true, turn: 90 }),
  T("bench2", "table", "ground", [14, 13], { size: [1, 0.6, 0.9], solid: false }),
  T("supper", "table", "ground", [14, 27], { size: [0.8, 1.6, 0.5], solid: false }),
  T("bardoor", "door", "ground", [19, 29], { size: [2, 0.3, 2.6] }),
  T("stairdoor", "door", "ground", [6, 27.5], { size: [2, 0.2, 2.2], turn: 90 }),
  T("guardstair", "stairs", "ground", [12, 27.5], { size: [1, 2, 0.1] }),
  T("firststair", "stairs", "first", [11, 27], { size: [1, 1.5, 0.1] }),
  T("gangway", "bridge", "first", [13, 14], { size: [0.9, 0.6, 0.1] }),
  T("bed1", "bed", "first", [17, 25]),
  T("bed2", "bed", "first", [26, 22]),
  T("bed3", "bed", "first", [31, 25]),
  T("bed4", "bed", "first", [21, 25]),
  T("bigdesk", "table", "first", [37, 3], { solid: false }),
  T("leandoor", "door", "first", [37, 15], { size: [1, 0.2, 2.2] }),
  T("bigstair", "stairs", "first", [36, 26], { size: [2, 1, 0.1] }),
  T("torchlight", "torch", "first", [31, 12], { size: [0.25, 0.25, 0.4], solid: false, hidden: true, light: 4, up: 1 }),
  T("walkstair", "stairs", "third", [37, 28], { size: [1, 0.8, 0.1] }),
  T("countdoor", "door", "third", [34, 15], { size: [1, 0.15, 2.2], solid: false, blind: true, turn: 90 }),
  T("messdoor", "door", "third", [22, 23], { size: [1, 0.15, 2.2], solid: false, blind: true }),
  T("slopshutter", "door", "third", [26, 4], { size: [1, 0.15, 1.2], up: 1, solid: false, blind: true, turn: 90 }),
  T("northdoor", "door", "third", [31, 12], { size: [1, 0.15, 2.2], solid: false, blind: true }),
  T("messtable", "table", "third", [19, 18], { size: [1.2, 5, 0.8], solid: false }),
  T("messstair", "stairs", "third", [14, 15], { size: [1, 3, 0.1] }),
  T("bunkA", "bed", "top", [20, 1.6]),
  T("bunkB", "bed", "top", [22, 1.6]),
  T("table3", "table", "top", [19, 4], { solid: false }),
  T("shelf-step-1", "crate", "first", [31.5, 18], { size: [1, 2, 1.5], solid: false, colour: "#b9ab90" }), T("shelf-step-2", "crate", "first", [32.5, 18], { size: [1, 2, .8], solid: false, colour: "#d2c6ab" }),   // where the shelf has broken down into steps
  T("racks", "shelf", "top", [20, 7], { size: [6, 0.4, 2], solid: false }),
  T("grille", "gate", "top", [24, 11], { size: [1, 0.1, 2.6], turn: 90 }),
  T("cuirass", "item", "top", [25, 9], { size: [0.6, 0.6, 1.6] }),
  T("bar", "box", "top", [19, 11], { size: [1.6, 0.2, 0.25], up: 1 }),
  T("irondoor", "door", "top", [19, 12], { size: [1, 0.2, 2.4] }),
  T("topstair", "stairs", "top", [14, 21], { size: [1, 1, 0.1] }),
];
const MAPS = { field: ["Outside", 60, [["ditch", -6]]], cellar: ["The cellars", 5, [["vault", -.05], ["well", -.05]]], gutter: ["The drain under the cells", 1.9], ground: ["The ground floor", 5], first: ["The first floor", 5], third: ["The second floor", 5, [["well2", -14]]], top: ["The top floor", 6, [["well3", -20]]] };
const maps = Object.fromEntries(Object.entries(MAPS).map(([id, [name, ceil, pools]]) => [id, { name, ceil, tiles: G[id].text(), legend: LEGEND[id], rooms: [], pools: (pools || []).map(([id, level]) => ({ id, level })) }]));
Paper.dungeon({ id: "stealth", name: "Fort Blackdoor", kind: "Stealth", band: "D3", start: { map: "field", at: [11, 57], face: "N" }, maps, things, foes, rules: minds });
