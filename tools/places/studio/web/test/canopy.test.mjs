import assert from 'node:assert/strict';
import { cutsCanopy } from '../js/canopy.js';

const hist = { kind: 'static', base: { edid: 'HistTree04', model: 'argonia/trees/hist trees/histtree02b.nif' }, refs: [{ id: 'pg.hist' }] };
const pool = { kind: 'activator', base: { edid: 'ArgoniaHistSapPool', model: 'water/waterpuddle01.nif' }, refs: [{ id: 'pg.sap' }] };
const tree = { kind: 'tree', base: { edid: 'SwampTree01' }, refs: [{ id: 'w.1' }] };
const roots = { kind: 'static', base: { edid: 'HistGland03Roots' }, refs: [{ id: 'pg.r' }] };

// a tree's and a Hist's crowns are cut; roots and a sap pool on the ground never
assert.ok(cutsCanopy(tree) && cutsCanopy(hist));
assert.ok(!cutsCanopy(pool) && !cutsCanopy(roots));
// the shot's own subject keeps its crown: a survey of the Hist shows the Hist, not a stump
assert.ok(!cutsCanopy(hist, new Set(['pg.hist'])));
assert.ok(cutsCanopy(tree, new Set(['pg.hist'])));
console.log('canopy: ok');
