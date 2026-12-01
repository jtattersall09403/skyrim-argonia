// The studio applies a place's clears as the build does (build.py plan_clear): a clear row takes the nearest world
// plant of its base within CLEAR_TOL in plan, one plant per row, so a plant the world reseated a little since its row
// was written is still drawn cleared, as the game has it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { clearRows, vegKey, CLEAR_TOL } from '../js/edits.js';

test('a reseated plant is still cleared, each row takes one plant, nothing past the tolerance', () => {
  const w1 = { base: 'B', pos: [100, 100, 128.8] }, w2 = { base: 'B', pos: [130, 100, 10] };
  const w3 = { base: 'C', pos: [100, 100, 0] }, w4 = { base: 'B', pos: [500, 500, 0] };
  const world = [w1, w2, w3, w4];
  const row = { base: 'B', pos: [100, 100, 129.4] };
  const clear = new Map([[vegKey(row), row]]);
  let got = clearRows(world, clear);
  assert.deepEqual([...got.keys()], [vegKey(w1)]);
  assert.equal(got.get(vegKey(w1)), vegKey(row));
  const row2 = { base: 'B', pos: [101, 100, 0] };
  clear.set(vegKey(row2), row2);
  got = clearRows(world, clear);
  assert.deepEqual(new Set(got.keys()), new Set([vegKey(w1), vegKey(w2)]));
  const far = { base: 'B', pos: [300, 300, 0] };
  assert.equal(clearRows(world, new Map([[vegKey(far), far]])).size, 0);
  assert.equal(CLEAR_TOL, 64);
});
