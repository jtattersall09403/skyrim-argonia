/* The warden's walk, proved. Run it with "node walk.js". For every stop where the dead man can be killed, can somebody in the dark room get into the wall's shade and push it from there?
   It reads the walk, the doorway and the railed opening from spire.js. Where a guess has to be made, it goes against the player. */
const path = require("path"), R = path.join(__dirname, "../../../../../");
globalThis.Paper = require(R + "tools/newworld/design_pages/play/core.js"); require("./spire.js");
const D = Paper.dungeons.spire, T = D.things.filter(t => t.map === "mid"), rows = D.maps.mid.tiles.replace(/^\n/, "").split("\n"), win = T.find(t => t.id === "window"), wall = T.find(t => t.id === "railwall");
const STOPS = 12, NEAR = 51.4, FAR = wall.at[1] + .5, STEP = (NEAR - FAR) / (STOPS - 1), ARM = 1.15, SUN = [14.5, 8], HEAD = 1.8, HIGH = wall.size[2], RUN = 5.3, LIFE = 2, X = 54;
const shade = y => { const d = y - SUN[0]; return d * ((SUN[1] - HEAD) / (SUN[1] - HIGH) - 1); }, free = (x, y) => !"#v".includes((rows[Math.floor(y)] || "")[Math.floor(x)] || "#");
const Y0 = win.at[1] + .5 - win.size[1] / 2, Y1 = Y0 + win.size[1], room = []; for (let y = 38; y < 53; y += .25) for (let x = 56.3; x < 59; x += .25) if (free(x, y)) room.push([x, y]);
/* from the dark room, through the rails or the doorway (y 49 to 51), with the man on the far side of his wall */
const hit = w => room.some(([x, y]) => { const m = w - ARM, k = (x - 55.5) / (x - X), c = y + (m - y) * k; return c < w - .2 && (c > Y0 && c < Y1 || c > 49 && c < 51); });
let last = 0; for (let i = 0; i < STOPS; i++) for (let f = 0; f <= 1; f += .1) if (i + f <= STOPS - 1 && hit(NEAR - (i + f) * STEP)) last = Math.max(last, Math.ceil(i + f - 1e-9));
console.log("the man can be reached from the dark room with his wall on its way to stop", last, "of", STOPS - 1, "at the furthest");
for (let i = 0; i <= last; i++) { const y = NEAR - i * STEP, s = y + shade(y), go = Math.max(0, 49 - (s - .25)); console.log("stop", i, "at", y.toFixed(1) + ", shade to", Math.min(s, 52).toFixed(1) + ":", i === 0 ? "pull it from the doorway" : go ? go.toFixed(1) + " m in the light, " + (go / RUN).toFixed(2) + " s at a run" + (go / RUN < LIFE ? "" : "  TOO FAR") : "its shade reaches the doorway"); }
