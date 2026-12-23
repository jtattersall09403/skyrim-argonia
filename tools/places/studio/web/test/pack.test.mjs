import assert from 'node:assert/strict';
import { packGeometry } from '../js/pack.js';

const THREE = { BufferAttribute: class { constructor(array, itemSize, normalized = false) { Object.assign(this, { array, itemSize, normalized, count: array.length / itemSize }); } } };
const geo = (points, index) => ({ attributes: { position: { count: points }, normal: new THREE.BufferAttribute(new Float32Array([0, 0, 1, -1, 0, 0]), 3) },
  index: new THREE.BufferAttribute(new Uint32Array(index), 1), setAttribute(k, a) { this.attributes[k] = a; }, setIndex(a) { this.index = a; } });

// normals as four signed bytes a point, the third part of their size; the index in two bytes
const g = packGeometry(THREE, geo(2, [0, 1, 0]));
assert.deepEqual([...g.attributes.normal.array], [0, 0, 127, 0, -127, 0, 0, 0]);
assert.ok(g.attributes.normal.normalized && g.attributes.normal.itemSize === 4);
assert.ok(g.index.array instanceof Uint16Array); assert.deepEqual([...g.index.array], [0, 1, 0]);
// a part with more points than two bytes can count keeps its index
assert.ok(packGeometry(THREE, geo(70000, [0, 69999, 1])).index.array instanceof Uint32Array);
console.log('pack: ok');
