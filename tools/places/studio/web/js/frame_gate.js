// The frame of the world a place's bundles were built in (studio/frames.py; docs/design/place-studio.md, "The frame
// of the owner's work"). The server answers each draft or ground bundle.json with `frame` (the frame it was built in,
// null when that cannot be told) and `frame_now` (the world's). Work is stamped with the bundle's frame; online, a
// place opens for editing only when its bundles are in the world's frame now.
export const REBUILDING = 'This place is being rebuilt after a change to the world; it will open again shortly. Any work for it kept on this tablet stays here, safe, until then.';

const key = (f) => (f && Array.isArray(f.pos) ? `${f.pos[0]},${f.pos[1]}` : null);

// metas: the bundle.json answers of the place's bundles (missing ones left out). offline: working from held copies.
// {ok, frame, why}: frame is what the work made on these bundles is stamped with.
export function frameGate(metas, { offline = false } = {}) {
  const ms = metas.filter(Boolean);
  const withNow = ms.filter((m) => 'frame_now' in m);
  if (!withNow.length) return { ok: true, frame: null, why: 'an older server: no frames' };
  const frames = ms.map((m) => m.frame);
  const frame = frames.find((f) => key(f)) || null;
  if (offline) return { ok: true, frame, why: 'offline: stamped with the held copy\'s frame' };
  const now = key(withNow[0].frame_now);
  if (frames.some((f) => key(f) !== now)) return { ok: false, frame, why: REBUILDING };
  return { ok: true, frame, why: 'current' };
}
