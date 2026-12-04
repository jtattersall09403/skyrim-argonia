import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spotsFor, slopeOk, waterOk } from '../js/grass_rules.js';
test('density gives spots per cell, slope limits are degrees, water rule follows the type', () => {
  // the engine's 20-unit grid: a 150-unit cell holds 56.25 points, each growing a grass with chance density / 100
  assert.equal(spotsFor(0, 0.1), 0); assert.equal(spotsFor(100, 0.0), 57); assert.equal(spotsFor(100, 0.9), 56);
  assert.equal(spotsFor(40, 0.9), 22); assert.equal(spotsFor(70, 0.99), 39);
  assert.equal(spotsFor(70, 0.99, 0.08), 3, 'the browser\'s light density');
  const deg = (d) => (d * Math.PI) / 180;
  assert.ok(slopeOk({ min_slope: 0, max_slope: 30 }, deg(20))); assert.ok(!slopeOk({ min_slope: 0, max_slope: 30 }, deg(40)));
  assert.ok(!slopeOk({ min_slope: 10, max_slope: 30 }, deg(5))); assert.ok(slopeOk({}, deg(40)));
  assert.ok(waterOk({ units_from_water: 100, units_from_water_type: 0 }, 150)); assert.ok(!waterOk({ units_from_water: 100, units_from_water_type: 0 }, 50));
  assert.ok(waterOk({ units_from_water: 100, units_from_water_type: 1 }, 50)); assert.ok(!waterOk({}, 3)); assert.ok(waterOk({}, 20));
});
test('the bundle writes the water type by name and the height range as one number', async () => {
  const { heightScale } = await import('../js/grass_rules.js');
  assert.ok(waterOk({ units_from_water: 0, units_from_water_type: 'EitherAtLeast' }, -50));
  assert.ok(waterOk({ units_from_water: 10, units_from_water_type: 'AboveAtLeast' }, 20)); assert.ok(!waterOk({ units_from_water: 10, units_from_water_type: 'AboveAtLeast' }, -5));
  assert.equal(heightScale({ height_range: 0.35 }, 0), 0.65); assert.equal(heightScale({ height_range: 0.35 }, 1), 1.35);
  assert.equal(heightScale({ height_range: [0.8, 1.2] }, 0.5), 1);
});
test('grass thins with distance instead of stopping: full near, fewer and larger far, the ring widening with the view', async () => {
  const { grassKeep, ringRadius, GRASS_NEAR, GRASS_FAR } = await import('../js/grass_rules.js');
  assert.deepEqual(grassKeep(GRASS_NEAR), { p: 1, scale: 1 });
  const at = (d) => grassKeep(d);
  assert.ok(at(9000).p > 0 && at(9000).p < 1 && at(18000).p < at(9000).p, 'kept, but fewer, further out');
  assert.ok(Math.abs(at(9000).p * at(9000).scale ** 2 - 1) < 1e-9, 'cover kept to twice the near range');
  assert.equal(at(40000).scale, 2);
  assert.ok(GRASS_FAR >= 20000, 'a town viewed from 200 m still has grass');
  assert.equal(ringRadius(1000), 3600); assert.equal(ringRadius(9000), 10800); assert.equal(ringRadius(80000), 16000);
});
test('a shot standing far from the studio view grows its grass round where it stands', async () => {
  const { growCentre, shotPin, PIN_AHEAD, ringRadius } = await import('../js/grass_rules.js');
  const rig = { target: { x: 10, y: 20 }, dist: 800 };
  assert.deepEqual(growCentre(rig, [1000, 2000], null), { cx: 1010, cy: 2020, d: 800 });
  const pin = shotPin([50000, 60000, 120], [50000, 62800, 120]);
  assert.deepEqual([pin.x, pin.y], [50000, 60000 + PIN_AHEAD]);
  const c = growCentre(rig, [1000, 2000], pin);
  assert.equal(c.cx, 50000);
  assert.ok(ringRadius(c.d) >= PIN_AHEAD + 1000, 'the ring reaches back under the eye');
});
test('a quadrant grows its base grass everywhere and a leading layer its own: the textures alone decide', async () => {
  const { growingTextures } = await import('../js/grass_rules.js');
  const alpha = (v) => new Array(289).fill(v);
  const q = { base: 'reeds', layers: [{ tex: 'road', alpha: alpha(1) }] };
  assert.deepEqual(growingTextures(q, 3, 3), ['reeds', 'road']);
  assert.deepEqual(growingTextures({ base: 'reeds', layers: [{ tex: 'moss', alpha: alpha(0.2) }] }, 0, 0), ['reeds']);
  // the game's rule is the textures alone: a road painted over a grassy base still grows the base's grass (Helstrom's
  // south road in the old build: base swamp mud, road layers summing to 1 at the vertex, bulrushes to the chest)
  const road = { base: 'reeds', layers: [{ tex: 'track', alpha: alpha(1) }] };
  assert.deepEqual(growingTextures(road, 0, 0), ['reeds', 'track']);
  // and a road quadrant the build rebases on its track (groundtex.choose_base) grows grass only where the grass leads
  const rebased = { base: 'track', layers: [{ tex: 'reeds', alpha: alpha(0.3) }] };
  assert.deepEqual(growingTextures(rebased, 0, 0), ['track']);
  assert.deepEqual(growingTextures({ base: 'track', layers: [{ tex: 'reeds', alpha: alpha(0.8) }] }, 0, 0), ['track', 'reeds']);
  assert.deepEqual(growingTextures(null, 0, 0), []);
});
test('a painted texture that leads grows its own grass, and the ground under it none (texesAt asks paintLeadAt first)', async () => {
  const { paintLeadAt } = await import('../js/paint_rule.js');
  const mud = { id: 'paint.0001', texture: 'mud', brush: 'hard', size: 200, strength: 1, points: [[0, 0, 1]] };
  assert.equal(paintLeadAt([mud], 0, 0), 'mud');
  assert.equal(paintLeadAt([mud], 500, 0), null, 'beyond the stroke the ground leads');
  assert.equal(paintLeadAt([{ ...mud, strength: 0.3 }], 0, 0), null, 'a light stroke leaves the ground leading');
  assert.equal(paintLeadAt([mud, { ...mud, id: 'paint.0002', erase: true }], 0, 0), null, 'an eraser gives the ground back');
});
test('the bare stage\'s row (hard, the streets\' grassless texture) leads inside its outline and not beyond: no grass there', async () => {
  const { paintLeadAt } = await import('../js/paint_rule.js');
  const row = { id: 'paint.0001', texture: 'T.esm:000001', brush: 'hard', size: 64, softness: 0, strength: 1,
    polygon: [[0, 0], [256, 0], [256, 256], [0, 256]], stage: 'bare', under: 'p.FIRE' };
  assert.equal(paintLeadAt([row], 128, 128), 'T.esm:000001');
  assert.equal(paintLeadAt([row], 400, 128), null);
});
