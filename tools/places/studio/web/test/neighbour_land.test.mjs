import assert from 'node:assert/strict';
import { Terrain, applyNeighbourLand } from '../js/bundle.js';

// two made-up cells side by side, flat at 0; a neighbour's rows reach them and go into the heights the build's way
const n = 33 * 33;
const json = { cells: [{ cell: [0, 0], heights: 0 }, { cell: [1, 0], heights: n }] };
const t = new Terrain(json, new Float32Array(2 * n), json.cells.map((c) => ({ ...c })));
const clashes = applyNeighbourLand(t, [
  { cell: [0, 0], verts: [[5, 32, 40], [6, 32, 10]], place: 'a' },   // on the shared edge: both copies move
  { cell: [0, 0], verts: [[5, 32, 2]], place: 'b' },                  // rows of one cell add: 42
  { cell: [1, 0], verts: [[6, 0, 99]], place: 'a' },                  // disagrees with the 10 of (6,32) in cell 0,0
]);
assert.equal(t.h([0, 0], 5, 32), 42);
assert.equal(t.h([1, 0], 5, 0), 42);
assert.equal(clashes.length, 1);
assert.deepEqual(clashes[0].vertex, [32, 6]);
assert.equal(t.h([0, 0], 6, 32), t.h([1, 0], 6, 0));   // one height per vertex: the first kept in both copies
// applied once only; own edits still go over it
assert.equal(applyNeighbourLand(t, [{ cell: [0, 0], verts: [[5, 32, 40]] }]).length, 0);
assert.equal(t.h([0, 0], 5, 32), 42);
t.override = new Map([['0,0', new Map([[5 * 33 + 32, 3]])]]);
assert.equal(t.h([0, 0], 5, 32), 45);
// an edge both places write: the copy in the place's own cell is its own rows', never added to twice
const e = new Terrain(json, new Float32Array(2 * n), json.cells.map((c) => ({ ...c })));
applyNeighbourLand(e, [{ cell: [1, 0], verts: [[7, 0, 40]], place: 'a' }], [{ cell: [0, 0], verts: [[7, 32, 40]] }]);
e.override = new Map([['0,0', new Map([[7 * 33 + 32, 40]])]]);
assert.equal(e.h([0, 0], 7, 32), 40);
assert.equal(e.h([1, 0], 7, 0), 40);
console.log('neighbour land ok');
