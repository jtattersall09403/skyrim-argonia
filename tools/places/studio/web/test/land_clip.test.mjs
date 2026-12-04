import assert from 'node:assert/strict';
import { subjectBox, boxPlanes, kept } from '../js/land_clip.js';

// a hearth's model: its ground disc 4.7 m (330 units) wide, its rocks 120 wide, placed at (1000, 2000) turned 90 degrees
const disc = { min: [-165, -165, -20], max: [165, 165, 5] }, rocks = { min: [-60, -60, 0], max: [60, 60, 40] };
const at = [0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, 1000, 2000, 50, 1];
const b = subjectBox([{ box: disc, matrices: [at] }, { box: rocks, matrices: [at] }], 8);
assert.deepEqual(b, [827, 1827, 1173, 2173]);
const P = boxPlanes(b);
// the land under the hearth is kept (it hides the sunk disc); land a few metres off, a hill before the eye, is not
assert.ok(kept(P, [1000, 2000, 40]) && kept(P, [1170, 1830, 0]));
assert.ok(!kept(P, [1300, 2000, 40]) && !kept(P, [1000, 1500, 400]));
assert.equal(subjectBox([]), null);
console.log('land_clip: ok');
