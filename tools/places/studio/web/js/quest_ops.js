// A quest thing's spot as an edit (pure, no DOM: test/quests.test.mjs). The row is the place's quests.jsonl row
// (tools/places/quest_spots.py); the ops are edits.py's quest.add / quest.edit / quest.remove.
const rnd = (v) => Math.round(v * 100) / 100;
const clone = (o) => JSON.parse(JSON.stringify(o));

// The row for an item at a spot: where it stands and its heading (radians, clockwise from north).
export function spotRow(item, space, pos, heading) {
  return { id: item.id, quest: item.quest, ref: item.ref, space, pos: pos.map(rnd), rot: [0, 0, rnd(heading)] };
}
// The op that moves an item from the spot it has (or none) to a new one, or clears it (after null); null when nothing changes.
export function moveOp(before, after) {
  if (!after) return before ? { op: 'quest.remove', quest: clone(before), before: clone(before) } : null;
  if (!before) return { op: 'quest.add', quest: after };
  if (JSON.stringify(before) === JSON.stringify(after)) return null;
  return { op: 'quest.edit', quest: after, before: clone(before) };
}
// A heading turned by `by` radians, kept in [0, 2 pi).
export function turned(heading, by) {
  const t = 2 * Math.PI, h = ((heading || 0) + by) % t;
  return h < 0 ? h + t : h;
}
// A drafted spot (a row with `drafted` and `why`) kept as it stands: the same row without them, owner-set.
export function keptRow(row) {
  const { drafted, why, ...rest } = row; // eslint-disable-line no-unused-vars
  return rest;
}
// How an item is drawn: a person or creature as the standing figure (as the People layer draws one), a thing with a
// resolved model as that model, anything else as a pin.
export function drawAs(item) {
  if (item.kind === 'person') return 'person';
  return item.model ? 'model' : 'pin';
}

// The quest thing a tap lands on, from screen points: each candidate {id, pts: [{x, y, behind}]} (its foot, its
// middle and its top), the nearest within `radius` pixels of the tap; null when none. A tap on any part of a person
// or a thing picks it, not only one point above it.
export function nearestOnScreen(cands, x, y, radius = 40) {
  let best = null, bd = radius;
  for (const c of cands) for (const p of c.pts) {
    if (p.behind) continue;
    const d = Math.hypot(p.x - x, p.y - y);
    if (d < bd) { bd = d; best = c.id; }
  }
  return best;
}

// One plain line for a quest thing's label in the view: its name, hostile, and its quest's code; never an id.
export function labelOf(it) {
  return `${it.name}${it.hostile ? ' (hostile)' : ''}, quest ${it.code || ''}`.trim();
}

// A quest thing drawn as its model gets materials of its own: a drafted spot is drawn see-through, and the model's
// materials are shared with every placed piece of the same look (objects.js plainMaterial), so changing them in
// place would turn every door, crate or cage of that look in the place see-through with it.
export function ownMaterial(shared) {
  return Array.isArray(shared) ? shared.map((m) => m.clone()) : shared.clone();
}
