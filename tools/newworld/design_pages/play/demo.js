var Paper = (typeof globalThis !== "undefined" ? globalThis : window).Paper;
// A small room of everything, for testing the engine. It is no dungeon.
Paper.dungeon({ id: "demo", name: "The test yard", kind: "Test", band: "D2", intro: "A yard with one of everything.", start: { map: "a", at: [2, 12], face: "N" },
  maps: { a: { name: "Yard", light: .5, tiles: `
####################
#........#.........#
#........#.........#
#........D.........#
#...~~~..#...123...#
#...~~~..#...4H5...#
#...~~~..#.........#
#........###########
#..................#
#..................#
#..................#
#..................#
#..................#
####################`, legend: { "~": { h: -3, pool: "p" }, D: {}, 1: { h: .4 }, 2: { h: .8 }, 3: { h: 1.2 }, 4: { h: 1.7 }, 5: { h: 1.7 }, H: { h: 5 } }, pools: [{ id: "p", level: -.3 }],
    rooms: [{ id: "yard", name: "The yard", x: 1, y: 8, w: 18, h: 5, ceil: 6, look: "A long yard. A lamp burns at the far end." }, { id: "pond", x: 1, y: 1, w: 8, h: 7, ceil: 6 }, { id: "keep", name: "The keep", x: 10, y: 1, w: 9, h: 6, ceil: 9, light: .3, look: "A dark square room with a block of stone in the middle." }] } },
  things: [{ id: "door", kind: "door", map: "a", at: [9, 3], turn: 90, name: "A plank door" }, { id: "lev", kind: "lever", map: "a", at: [1, 1], name: "An iron lever" }, { id: "pil", kind: "pillar", map: "a", at: [8, 10], name: "A stone post", life: 3 }, { id: "lamp", kind: "lamp", map: "a", at: [17, 9], light: 7, name: "A lamp", glow: 1 }, { id: "key", kind: "chest", map: "a", at: [17, 1], name: "A chest", look: "It isn't locked." }, { id: "wire", kind: "wire", map: "a", at: [5, 9], turn: 90, name: "A line on the floor", faint: .3, look: "A black thread, a hand above the stones." }],
  foes: [{ id: "man", map: "a", at: [15, 11], face: "W", name: "A man with a spear", life: 3, patrol: [{ at: [15, 11], wait: 4, face: "W" }, { at: [12, 9], wait: 4, face: "W" }], moves: [{ id: "t", tell: "He draws the spear right back.", pose: "back", sort: "thrust", reach: 3, open: 2 }, { id: "s", tell: "He drops the point low, to his right.", pose: "low", sort: "sweep", reach: 3, open: 1, late: true }, { id: "c", tell: "He takes two steps back and lowers his head.", pose: "low", sort: "charge", reach: 9, min: 4, open: 1, breaks: true }] }],
  zones: [{ id: "wire", map: "a", area: [5, 8, 1, 3], ground: true }],
  rules(g) { g.on("use", "lev", () => { g.fill("p", -3, 4); g.say("Water drains somewhere."); }); g.on("use", "key", () => g.win("The chest holds a cheese. You've tested the yard.")); g.on("enter", "wire", () => { if (g.v.sprung || g.s.looked.wire) return; g.v.sprung = 1; g.trap("A stone from the roof killed you.", 1); g.say("Something heavy hits you from above."); }); } });
