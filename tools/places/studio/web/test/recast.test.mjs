// A recast (a person's base_from, a people-source fact) made after his session: his edit of the person's place
// replays with no conflict, keeps the recast and lands his change (edits.py PERSON_FACTS, the same rule).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { modelFromFiles, applyOp } from '../js/edits.js';

const here = dirname(fileURLToPath(import.meta.url));
const place = JSON.parse(readFileSync(join(here, '../../../../tests/places_edits/place.json'), 'utf8'));

test('his move of a recast person keeps the recast', () => {
  const p0 = JSON.parse(JSON.stringify(place.people[0]));
  const files = JSON.parse(JSON.stringify(place));
  files.people[0].base_from = 'Black Marsh.esm:015194';
  const m = modelFromFiles(files);
  applyOp(m, { n: 1, op: 'person.edit', person: { ...p0, placed_at: [1, 2, 3] }, before: p0 });
  const got = m.people.get(p0.id);
  assert.equal(got.base_from, 'Black Marsh.esm:015194');
  assert.deepEqual(got.placed_at, [1, 2, 3]);
});

test('his change of the fact itself from a stale before is a conflict', () => {
  const p0 = JSON.parse(JSON.stringify(place.people[0]));
  const files = JSON.parse(JSON.stringify(place));
  files.people[0].base_from = 'Black Marsh.esm:015194';
  const m = modelFromFiles(files);
  assert.throws(() => applyOp(m, { n: 1, op: 'person.edit', person: { ...p0, base_from: 'Skyrim.esm:000007' }, before: p0 }));
});
