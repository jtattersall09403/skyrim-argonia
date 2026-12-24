import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

// LandTex (terrain_mesh.js) taken alone: the module itself pulls in three and the page's api
const src = readFileSync(process.env.LAND_TEX_SRC || new URL('../js/terrain_mesh.js', import.meta.url), 'utf8');
const at = src.indexOf('export class LandTex {');
const body = src.slice(at + 7, src.indexOf('\n}\n', at) + 2);
const LandTex = new Function('getJSON', 'texUrl', `return (${body});`)(async () => ({}), () => null);

test('a painted texture with no image is settled as none, so rebakeAll never asks for it again', async () => {
  const lt = new LandTex(); lt.table = {};
  assert.equal(await lt.load('ArgoniaNewWorld.esm:000967', {}), null);
  assert.ok(lt.imgs.has('ArgoniaNewWorld.esm:000967'), 'left unsettled, rebakeAll loaded it and rebaked every cell for ever');
});

test('the amber over patched land is the studio\'s own; an agent\'s still draws the ground\'s colour', () => {
  const from = src.indexOf('  tintCell(e) {'), fn = src.slice(from, src.indexOf('\n  }\n', from) + 4);
  const T = new Function(`return class { ${fn} };`)();
  const drawn = (showChanged) => {
    const t = Object.assign(new T(), { showChanged, t: { grid: 2, override: new Map([['1,2', new Map([[0, -8]])]]) } });
    const e = { lod: 'near', c: { cell: [1, 2] }, geo: { attributes: { color: { array: new Float32Array(12) } } } };
    t.tintCell(e); return [...e.geo.attributes.color.array.slice(0, 3)];
  };
  assert.deepEqual(drawn(false), [1, 1, 1]);
  assert.ok(drawn(true)[2] < 0.5);
  const main = readFileSync(new URL('../js/main.js', import.meta.url), 'utf8');
  assert.match(main, /showChanged: !AGENT/, 'the agent view asks for no tint');
});
