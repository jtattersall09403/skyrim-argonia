/* Plays Fort Blackdoor from end to end without being seen, by trying each stage at every moment of the round, and writes what worked to stealth.play.txt.
     node gen.js [west] [health-first|stamina-first|mage]     `west` goes by the mess instead of the counting room, and writes nothing */
const fs = require("fs"), path = require("path"), D = __dirname, ROOT = path.resolve(D, "../../../../.."), Paper = globalThis.Paper = require(ROOT + "/tools/newworld/design_pages/play/core.js"); require("./stealth.js");
const west = process.argv.includes("west"), build = ["stamina-first", "mage"].find(b => process.argv.includes(b)) || "health-first";
const bands = JSON.parse(require("child_process").execFileSync(process.env.HOME + "/.argonia/venv/bin/python", ["-c", "import json;from tools.newworld import bands;print(json.dumps(bands.play()))"], { cwd: ROOT }));
const g = new Paper.Game(Paper.dungeons.stealth, build, bands), L = ["// Fort Blackdoor crept through from end to end, unseen, with nobody touched. Written by gen.js, which tries each stage at every moment of the round and", "// keeps the first that works, so every 'wait' is somebody standing where nobody can see them. Coordinates are the squares of geo.js."];
let log = [], fired = null; const fin = g.finish.bind(g); g.finish = a => { fired = a.id + a.verb; return fin(a); };
const flush = () => { for (const o of g.out) log.push(o.how + ": " + o.text); g.out = []; };
const bad = () => !g.s.won && (g.dead || g.v.gut > g.s.t || Object.entries(g.s.foes).some(([i, f]) => f.life > 0 && ["look", "hunt"].includes(f.state) && (f.map === g.s.map || f.state === "hunt")));
const set = (snap, n, l) => { g.s = JSON.parse(snap); g.touch(); g.dead = null; g.modal = null; g.out = []; L.length = n; log.length = l; };
const run = c => { L.push(c); g.run(); flush(); return !bad(); };
const wait = n => { const t = g.s.t + n; while (t - g.s.t > .05) { const w = Math.round((t - g.s.t) * 10) / 10; g.wait(w); if (!run("wait " + w)) return false; } return true; };
const one = c => { const [a, b, p] = c.split(" ");
  if (a === "go") { const [x, y] = b.split(",").map(Number), m = g.s.map; for (let k = 0; k < 40; k++) { if (g.s.won || g.s.map !== m || Math.hypot(g.s.x - x - .5, g.s.y - y - .5) < .3) return true; if (!g.go(x + .5, y + .5, p)) return false; if (!run(c)) return false; } return false; }
  if (a === "wait") return wait(+b); if (a === "do") { const o = JSON.parse(c.slice(3)); g.s.v[o.name] = o.value; L.push(c); return true; } if (a === "choose") { L.push(c); g.choose(0); g.stop = false; flush(); return true; }
  fired = null; for (let k = 0; k < 40; k++) { if (g.thingDef[b] && !g.s.met[b]) { log.push("NOT SEEN: " + b); return false; } if (!g.act(a, b, p)) return false; if (!run(c)) return false; if (fired === b + a) { while (g.s.act) if (!wait(Math.ceil((g.s.act.t || 1) * 10) / 10)) return false; return true; } if (g.modal) return true; } return false; };
/* every stage is tried after every length of waiting; when none works, the stage before it is tried again a little later */
const LEGS = [], leg = (note, cs, max = 260) => LEGS.push([note, cs, max]); let deepest = -1, why = "", tries = 0;
const solve = i => { if (i === LEGS.length) return true; if (process.env.SAVE) fs.writeFileSync(process.env.SAVE + i + ".json", JSON.stringify([g.snapshot(), L, log]));   /* for work on one stage by itself */
  const [note, cs, max] = LEGS[i]; L.push("// " + note); let n0 = L.length; const l0 = log.length, t0 = g.s.t; let base = g.snapshot(), got = 0;
  for (let n = 0; n <= max; n++) { set(base, n0, l0); if (n) { if (!wait(1)) { if (i >= deepest) why = `${note}: seen while waiting ${n} s: ` + log.slice(-1); break; } base = g.snapshot(); n0 = L.length; } const waited = Math.round((g.s.t - t0) * 10) / 10;
    tries++; if (!cs.every(one)) { if (process.env.WHY && i >= deepest) console.log("   ", note, n, "t" + g.s.t.toFixed(1), g.s.map, g.s.x.toFixed(1), g.s.y.toFixed(1), Object.entries(g.s.foes).filter(([, f]) => f.map === g.s.map && f.life > 0 && (f.sus > 0 || f.state === "look")).map(([k, f]) => `${k} ${f.x.toFixed(1)},${f.y.toFixed(1)} ${f.state}`).join(" "), log.slice(-1).join().slice(0, 90)); continue; }
    if (i > deepest) deepest = i; if (process.env.SHOW) console.log(`${"  ".repeat(0)}${i} ${note}: after ${waited} s, at ${g.s.t.toFixed(0)} s`); got++; if (solve(i + 1)) return true; if (got > (+process.env.GOT || 6)) break; }
  return false; };
flush();
leg("tree to tree, while he watches the road", ["go 15,53 creep"]); leg("the next", ["go 15,44 creep"]); leg("to the outside of the ring wall", ["go 14,38 creep", "go 14,27 creep"]);
leg("over the cord and up the yard to the hatch, behind his back", ['do {"do":"var","name":"cord","value":1}', "go 15,21 creep", "go 21,12 creep", "use hatch creep"]);
leg("down the chute, back under it, and into the store behind the wall stub", ["go 8,3 creep", "go 5,6 creep", "go 5,9 creep"]);
leg("to the dark, while he's adding up", ["go 7,9 creep", "go 6,11 creep", "go 2,13 creep"]); leg("along the sacks", ["go 1,20 creep"]); leg("to the south wall", ["go 4,27 creep"]); leg("and out", ["go 12,26 creep"]);
leg("into the water, along the south wall, and out by the arch", ["go 13,27 creep", "go 16,28 creep", "go 22,28 creep", "go 26,27 creep", "go 33,28 creep"]);
leg("into the gutter", ["go 30,27 creep", "go 30,25 creep", "go 29,25 creep", "use guttermouth creep"]); leg("under the third grating", ["go 28,17 creep"]); leg("under the second", ["go 28,12 creep"]); leg("under the first", ["go 28,7 creep"]);
leg("out at the stair foot, and behind the kegs before he comes down", ["go 34,7 creep", "go 34,6 creep", "go 36,5 creep", "go 38,5 creep", "wait 14"]); leg("up the stair, when he's gone in", ["wait 45", "go 38,3 creep", "use cellarstair creep"]);
leg("round the backs of the chimneys", ["go 28,6 creep"]); leg("to the dresser", ["go 27,11 creep", "go 28,14 creep"]); leg("down behind his back to the barrels", ["go 29,23 creep"]);
leg("through the door behind him", ["go 28,23 creep", "go 27,26 creep", "go 25,27 creep", "go 25,24 creep", "go 23,24 creep"]); leg("to the shadow of the south-west pillar", ["go 22,22 creep", "go 18,22 creep", "wait 1"]); leg("to the back of the cart", ["go 14,22 creep", "go 14,20 creep"]);
leg("out to the stable, behind the hay", ["go 12,20 creep", "go 8,20 creep"]); leg("behind the man with the fork", ["go 2,21 creep", "go 2,24 creep"]);
leg("the stair door, from the side", ["go 5,26 creep", "use stairdoor creep", "wait 3", "go 9,27 creep", "use guardstair creep", "go 2,24 creep"]);
leg("over his head, as far as the chimney", ["go 4,21 creep", "go 4,14 creep"]); leg("and over to the corridor", ["go 13,14 creep", "go 14,16 creep"]);
leg("the bunkroom, by the shelf, over three men's heads", ["go 15,19 creep", "go 16,18 creep", "go 17,18 creep", "go 30,18 creep", "go 33,18 creep"]); leg("a look through the slot", ["look slot creep"]);
leg("behind the man with the torch, shutting the door, to the shelves", ["go 33,14 creep", "go 29,10 creep", "go 29,7 creep", "use odoorA creep", "go 32,5 creep"], 400); leg("out of the window after him", ["go 33,4 creep", "go 38,6 creep", "go 40,6 creep"]);
leg("the ledge, and up the tree", ["go 40,19 creep", "use fig creep"]);
if (west) { leg("behind the man in the cloak, to the dark corner of the mess", ["go 36,28 creep", "go 22,25 creep", "go 23,20 creep"], 600); leg("the hammer starts: run", ["go 24,14 run", "go 25,13 run", "go 26,11 run", "go 27,8 run", "use slophole run"]); }
else { leg("to the back of the roll of lead", ["go 36,28 creep", "go 35,26 creep", "go 35,23 creep"], 400); leg("after the man on the east wall, and in at the first door, behind the painted cart", ["go 35,15 creep", "go 33,15 creep", "wait 4"]);
  leg("past the tallyman", ["go 31,13 creep", "go 32,11 creep"]); leg("round to the end of the oven", ["go 33,10 creep", "go 33,9 creep"]); leg("the hammer starts, and he goes behind it: run", ["go 33,8 run", "use slophole run"]); }
leg("the bright staple out first, and up", ["look staples creep", "use bright creep", "use staples creep"]);
leg("through the soldiers' room to the iron door", ["go 18,5 creep", "go 18,7 creep", "go 19,10 creep", "look shutter creep"]);
leg("he has hammered and sat down: the bar up, out, and to the back of his chair", ["use bar creep", "use irondoor creep", "go 19,13 creep", "use irondoor creep", "go 19,14 creep"]);
leg("\"Right\": to the chest, and back, and the bar down", ["go 23,14 creep", "use chest creep", "go 19,13 creep", "use irondoor creep", "go 19,11 creep", "use irondoor creep", "use bar creep", "wait 30"], 40);
leg("the grille, the breastplate, and down the well", ["use grille creep", "go 25,11 creep", "take cuirass creep", "go 18,7 creep", "go 21,4 creep", "use wellmouth creep", "choose 1", "wait 1", "take reesa creep", "use outlet creep"]);
leg("out of the ditch, and away", ["go 24,1 creep", "go 18,1 creep"]);
let first = 0; if (process.env.LOAD) { const [a, b, c] = JSON.parse(fs.readFileSync(process.env.LOAD)); set(a, 0, 0); L.push(...b); log.push(...c); first = +process.env.FROM; }
if (!solve(first)) { console.log("STUCK after", LEGS[deepest] && LEGS[deepest][0], "|", why, tries); process.exit(1); }
if (!west && build === "health-first") fs.writeFileSync(D + "/stealth.play.txt", L.join("\n") + "\n"); console.log(g.s.won ? "WON" : "NOT WON", g.s.t.toFixed(0), "s, spaces entered:", Object.keys(g.s.rooms).length); if (process.env.LOG) fs.writeFileSync(process.env.LOG, log.join("\n"));
