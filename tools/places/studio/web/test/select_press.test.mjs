// A pen or mouse press under the Select tool (select_press.js): a person first, then a quest thing, else the lasso.
// The owner could not pick or drag quest things with the pen: the press went to the lasso, which picks only the
// place's own things.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { SelectPress } from '../js/select_press.js';

function app({ person = false, quest = false, onShape = false } = {}) {
  const calls = [];
  const a = {
    calls,
    people: { drag: null, dragStart: () => { if (person) a.people.drag = { at: [0, 0], from: [0, 0] }; return person; },
      dragMove: () => calls.push('person.move'), dragEnd: () => calls.push('person.end'), refresh: () => {} },
    quests: { hit: null, pick: () => { a.quests.hit = onShape ? 'ray' : 'near'; return quest ? 'q' : null; }, tool: { down: () => { calls.push('quest.down'); return quest; }, move: () => calls.push('quest.move'),
      up: () => calls.push('quest.up'), cancel: () => calls.push('quest.cancel') } },
    panels: { open: (n) => calls.push(`panel:${n}`) },
  };
  const tools = { use: (n) => calls.push(`tool:${n}`) };
  return { a, tools };
}

test('a press on a quest thing picks it, a drag moves it, and the quest tool and panel take over', () => {
  const { a, tools } = app({ quest: true });
  const p = new SelectPress(a, tools);
  assert.equal(p.down({}), true, 'the press is taken, no lasso');
  assert.equal(p.move({}), true);
  assert.equal(p.up({}), true);
  assert.deepEqual(a.calls, ['quest.down', 'quest.move', 'quest.up', 'tool:quests', 'panel:quests']);
  assert.equal(p.move({}), false, 'the drag is over');
});

test('a person under the press is picked before a quest thing', () => {
  const { a, tools } = app({ person: true, quest: true });
  const p = new SelectPress(a, tools);
  assert.equal(p.down({}), true);
  assert.deepEqual(a.calls, [], 'the quest tool is never asked');
  a.people.drag.at = [20, 0];
  p.move({}); p.up({});
  assert.deepEqual(a.calls, ['person.move', 'person.end']);
});

test('a press on nothing of either is left to the lasso, and a cancelled quest drag is cancelled', () => {
  const { a, tools } = app();
  const p = new SelectPress(a, tools);
  assert.equal(p.down({}), false);
  assert.equal(p.move({}), false);
  assert.equal(p.up({}), false);
  const q = app({ quest: true }), pq = new SelectPress(q.a, q.tools);
  pq.down({}); pq.cancel({});
  assert.deepEqual(q.a.calls, ['quest.down', 'quest.cancel']);
  assert.equal(pq.up({}), false);
});

test('a quest person whose own shape is under the press is picked before a place person beside it', () => {
  const { a, tools } = app({ person: true, quest: true, onShape: true });
  const p = new SelectPress(a, tools);
  assert.equal(p.down({}), true);
  assert.deepEqual(a.calls, ['quest.down']);
  assert.equal(a.people.drag, null);
});
