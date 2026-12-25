// An idle marker has no model and stands as a box: a look's still, which shows what the game shows, hides it too.
import test from 'node:test';
import assert from 'node:assert/strict';
import { hideDrawn } from '../js/markers.js';

test('a marker drawn as a box is hidden with the helpers and given back', () => {
  const g = { kind: 'marker', base: { edid: 'SweepIdleMarker', type: 'IDLM' }, box: { visible: true } };
  const off = hideDrawn(g);
  assert.equal(g.box.visible, false);
  assert.deepEqual(off, [g.box]);
});
