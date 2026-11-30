// The save line tells the truth (save_state.js): stored only on a revision; not stored stays until a store.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { nextSaveState, readSaveAnswer } from '../js/save_state.js';

test('no revision in the answer means not stored', () => {
  assert.equal(readSaveAnswer(200, {}).stored, false);                       // a sign-in page read as JSON: nothing
  assert.equal(readSaveAnswer(200, { ok: true }).stored, false);
  assert.equal(readSaveAnswer(204, null).stored, false);
  assert.equal(readSaveAnswer(200, { rev: 'x' }).stored, false);
  assert.equal(readSaveAnswer(200, { rev: 3, kept: 'disk+bucket' }).stored, true);
  assert.equal(readSaveAnswer(409, { error: 'another tab' }).conflict, true);
  assert.equal(readSaveAnswer(500, { error: 'boom' }).error, 'boom');
});

test('not stored stays until a store succeeds', () => {
  for (const red of ['failed', 'conflict']) {
    assert.equal(nextSaveState(red, 'unsaved'), red);   // an edit after the refusal
    assert.equal(nextSaveState(red, 'saving'), red);    // the retry under way
    assert.equal(nextSaveState(red, 'saved'), 'saved'); // only a store clears it
  }
  assert.equal(nextSaveState('saved', 'unsaved'), 'unsaved');
});
