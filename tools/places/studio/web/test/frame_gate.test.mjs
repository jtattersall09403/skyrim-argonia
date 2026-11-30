// A place opens for editing only when its bundles are in the world's frame now (frame_gate.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { frameGate, REBUILDING } from '../js/frame_gate.js';

const at = (dx, dy) => ({ space: 'exterior', pos: [dx * 4096, dy * 4096] });
const now = at(-8, 166);

test('a stale-frame bundle refuses editing, and says why plainly', () => {
  const g = frameGate([{ frame: at(0, 0), frame_now: now }, { frame: now, frame_now: now }]);
  assert.equal(g.ok, false);
  assert.equal(g.why, REBUILDING);
});

test('a bundle whose frame cannot be told refuses editing', () => {
  assert.equal(frameGate([{ frame: null, frame_now: now }]).ok, false);
});

test('current bundles open as before, stamped with their frame', () => {
  const g = frameGate([{ frame: now, frame_now: now }, { frame: now, frame_now: now }]);
  assert.equal(g.ok, true);
  assert.deepEqual(g.frame, now);
});

test('offline, a held copy opens and its work carries the held frame', () => {
  const g = frameGate([{ frame: at(0, 0), frame_now: now }], { offline: true });
  assert.equal(g.ok, true);
  assert.deepEqual(g.frame, at(0, 0));
});

test('an older server with no frames opens as before', () => {
  assert.equal(frameGate([{ bundle_id: 'ground.x' }]).ok, true);
});
