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
