// The studio says what of the place shown the game has (ingame.js), and shows a ref at the start as the game does
// (states.js: a parent no state names is dropped by the build).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { gameLine } from '../js/ingame.js';
import { stateView } from '../js/states.js';

test('a session with edits says how many are not in the game and what puts them there', () => {
  const t = gameLine({ in_game: true, game_place: 'p', unfinalised: [], build_behind: false }, 218, 'Reed-Sill Weir');
  assert.match(t, /218 edits shown here are not in the game yet/);
  assert.match(t, /Save and finalise/);
  assert.match(t, /next places build/);
});

test('a named save not finalised is named; nothing differs, nothing is said', () => {
  const g = { in_game: true, game_place: 'p', unfinalised: [{ name: 'for agents', edits: 3 }], build_behind: false };
  assert.match(gameLine(g, 0, 'X'), /"for agents" holds 3 edits/);
  assert.equal(gameLine({ in_game: true, unfinalised: [], build_behind: false }, 0, 'X'), '');
});

test('a variant draft says which draft the game has', () => {
  const t = gameLine({ in_game: false, game_place: 'helstrom', unfinalised: [] }, 4, 'Helstrom (earlier clustered draft)', 'Helstrom');
  assert.match(t, /The game has Helstrom, not this draft/);
});

test('a ref under a parent no state names shows at the start, as the build drops that parent', () => {
  const states = [{ id: 'start', default: true, parents: { 'p.STATE': true } }, { id: 'dead', parents: { 'p.STATE': false } }];
  const refs = [{ id: 'tent', enable_parent: { ref: 'p.CWMARKER', flags: '0' } },
    { id: 'opp', enable_parent: { ref: 'p.CWMARKER', flags: 'SetEnableStateToOppositeOfParent' } },
    { id: 'tree', enable_parent: { ref: 'p.STATE', flags: '0' } }];
  assert.deepEqual([...stateView(states, 'start', refs).hidden], []);
  assert.deepEqual([...stateView(states, 'dead', refs).hidden], ['tree']);
});
