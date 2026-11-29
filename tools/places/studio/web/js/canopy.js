// Which drawn groups the canopy cut takes the crown of (the same names as tools/places/look/canopy.py): a tree, a
// Hist, moss, vines or anything named for a canopy, never roots, stumps, logs or a Hist's sap pool on the ground, and
// never a group that holds the shot's own subject (a Hist looked at keeps its crown).
export const CANOPY = /tree|hist|canopy|moss|vine|willow|mangrove|palm|fern|hanging|leaves|branch/i;
export const ROOTS = /root|stump|log|pool|puddle/i;

export function cutsCanopy(g, own = null) {
  const name = `${g.base?.edid || ''} ${g.base?.model || ''}`;
  if (!(g.kind === 'tree' || CANOPY.test(name)) || ROOTS.test(g.base?.edid || '')) return false;
  return !(own && (g.refs || []).some((x) => own.has(x.id)));
}
