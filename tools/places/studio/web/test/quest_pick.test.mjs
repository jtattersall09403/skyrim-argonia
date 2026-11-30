// A quest thing is picked by a tap on any part of it, and named in plain words, never by its id.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { nearestOnScreen, labelOf } from '../js/quest_ops.js';
import { questName } from '../js/placemap.js';

const cands = [
  { id: 'q/npc.mn03.sap-taker-1', pts: [{ x: 100, y: 300 }, { x: 100, y: 250 }, { x: 100, y: 200 }] },   // foot, middle, top
  { id: 'q/thing.mn.unbound-note', pts: [{ x: 400, y: 300 }, { x: 400, y: 260 }, { x: 400, y: 220, behind: true }] },
];

test('a tap on a person\'s feet, middle or head picks them', () => {
  assert.equal(nearestOnScreen(cands, 102, 298), 'q/npc.mn03.sap-taker-1');
  assert.equal(nearestOnScreen(cands, 98, 252), 'q/npc.mn03.sap-taker-1');
  assert.equal(nearestOnScreen(cands, 101, 203), 'q/npc.mn03.sap-taker-1');
});

test('a tap on a small thing\'s own spot picks it; far away or behind the camera picks nothing', () => {
  assert.equal(nearestOnScreen(cands, 405, 302), 'q/thing.mn.unbound-note');
  assert.equal(nearestOnScreen(cands, 400, 220), null);   // only its hidden top is there
  assert.equal(nearestOnScreen(cands, 700, 700), null);
});

test('labels and map names are plain words', () => {
  assert.equal(labelOf({ name: 'Unbound Sap-Taker', hostile: true, code: 'MN03' }), 'Unbound Sap-Taker (hostile), quest MN03');
  assert.equal(questName({ name: 'Note to the Sap-Takers', thing: 'thing.mn.unbound-note' }), 'Note to the Sap-Takers');
  assert.equal(questName({ thing: 'npc.mn01.mudcrab-1' }), 'Mudcrab 1');   // a map drawn before names: never the id
});
