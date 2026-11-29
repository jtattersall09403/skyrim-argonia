// A place's units (js/units.js): the one membership rule, and a unit's rigid move.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { unitsOf, rigid, spotIn } from '../js/units.js';

const B = {
  hull: { edid: 'ShipImperial', bounds: [[-600, -200, 0], [600, 200, 300]] },
  sail: { edid: 'ShipSail', bounds: [[-300, -150, 200], [300, 150, 1200]] },
  tent: { edid: 'ImperialTentLarge', bounds: [[-250, -250, 0], [250, 250, 300]] },
  bedroll: { edid: 'Bedroll01F', bounds: [[-40, -100, 0], [40, 100, 20]] },
  house: { edid: 'SOMRStonehouse01', bounds: [[-300, -250, 0], [300, 250, 400]] },
  door: { edid: 'DoorLoad', bounds: [[-60, -10, 0], [60, 10, 200]] },
  fern: { edid: 'Fern01', bounds: [[-30, -30, 0], [30, 30, 40]] },
  light: { edid: 'CandleLight', bounds: [[-5, -5, 0], [5, 5, 5]] },
  wall: { edid: 'CollisionMarker', bounds: null },
};
const r = (id, base, kind, pos, extra = {}) => ({ id, base, kind, pos, rot: [0, 0, 0], scale: 1, seat: { mode: 'free' }, ...extra });
const baseOf = (x) => B[x.base];

test('a ship of hull and sail, with what sits on it, is one unit named for its hull', () => {
  const refs = [r('hull', 'hull', 'building', [0, 0, 0]), r('sail', 'sail', 'building', [20, 0, 0]),
    r('door', 'door', 'door', [500, 0, 300], { seat: { mode: 'on', on: 'hull', dz: 300 } }), r('lamp', 'light', 'light', [100, 50, 320])];
  const { units, of } = unitsOf(refs, baseOf);
  assert.equal(units.size, 1);
  const u = [...units.values()][0];
  assert.deepEqual(new Set(u.members), new Set(['hull', 'sail', 'door', 'lamp']));
  assert.equal(u.head, 'hull'); assert.match(u.name, /ship/i);
  assert.equal(of.get('sail'), u.id);
});

test("a bedroll inside a tent belongs to the tent's unit; a fern there stays with the ground", () => {
  const refs = [r('tent', 'tent', 'static', [0, 0, 0], { struct: 's01' }), r('peg', 'bedroll', 'static', [200, 200, 0], { struct: 's01' }),
    r('roll', 'bedroll', 'furniture', [50, 0, 4]), r('fern', 'fern', 'plant', [10, 10, 0]), r('far', 'bedroll', 'furniture', [900, 0, 0])];
  const { units, of } = unitsOf(refs, baseOf);
  assert.equal(of.get('roll'), 's.s01');
  assert.equal(of.get('fern'), undefined);
  assert.equal(of.get('far'), undefined);
  assert.equal(units.get('s.s01').members.length, 3);
});

test("a ref's own unit wins: put in by hand, or taken out of every unit", () => {
  const refs = [r('house', 'house', 'building', [0, 0, 0]), r('door', 'door', 'door', [0, -250, 0]), r('roll', 'bedroll', 'furniture', [0, 0, 0], { unit: '' }),
    r('far', 'bedroll', 'furniture', [2000, 0, 0], { unit: 'u.house' })];
  const { of } = unitsOf(refs, baseOf);
  assert.equal(of.get('door'), 'u.house');
  assert.equal(of.get('roll'), undefined);
  assert.equal(of.get('far'), 'u.house');
});

test('a building with only its invisible wall is no unit', () => {
  const refs = [r('house', 'house', 'building', [0, 0, 0]), r('wall', 'wall', 'marker', [0, 0, 100], { seat: { mode: 'on', on: 'house', dz: 100 }, primitive: { bounds: [100, 10, 50] } })];
  assert.equal(unitsOf(refs, baseOf).units.size, 0);
});

test('a rigid move turns about the centre clockwise from above, as the game turns', () => {
  const xf = rigid([0, 0], Math.PI / 2, [10, 0, 5]);
  const p = xf([0, 100, 7]);   // north of the centre turns to east
  assert.ok(Math.abs(p[0] - 110) < 1e-9 && Math.abs(p[1]) < 1e-9 && p[2] === 12, p);
  assert.ok(spotIn({ box: { x0: 0, y0: 0, x1: 10, y1: 10 } }, [5, 5]));
});

test("a draft cluster (a neighbourhood laid as one) never makes its houses one unit; a source structure stays whole and apart", () => {
  // Helstrom's tap once took 944 pieces: every house of a cluster, then every cluster lying in another's box
  const refs = [r('h1', 'house', 'building', [0, 0, 0], { cluster: 'b20', struct: 'house.01' }),
    r('d1', 'door', 'door', [0, 260, 0], { cluster: 'b20', struct: 'house.01' }),
    r('h2', 'house', 'building', [700, 0, 0], { cluster: 'b20', struct: 'house.02' }),
    r('d2', 'door', 'door', [700, 260, 0], { cluster: 'b20', struct: 'house.02' }),
    r('shed', 'tent', 'building', [100, 0, 0], { struct: 'small.01' }), r('roll', 'bedroll', 'furniture', [120, 0, 4], { struct: 'small.01' })];
  const { units, of } = unitsOf(refs, baseOf);
  assert.equal(units.size, 3);
  assert.notEqual(of.get('h1'), of.get('h2'));
  assert.equal(of.get('d1'), of.get('h1'));
  assert.equal(of.get('shed'), 's.small.01');   // inside house 1's box, yet its own structure
});

test('an added house where the source had one takes the source posts it stands in; an effect never makes a body', () => {
  const B2 = { ...B, post: { edid: 'MossPost', bounds: [[-20, -20, 0], [20, 20, 300]] }, mist: { edid: 'FXMistLow', bounds: [[-900, -900, 0], [900, 900, 100]] } };
  const refs = [r('house', 'house', 'building', [0, 0, 0]), r('p1', 'post', 'building', [-200, 0, 0], { struct: 'house.07' }),
    r('p2', 'post', 'building', [200, 0, 0], { struct: 'house.07' }),
    r('fog', 'mist', 'other', [3000, 0, 0], { struct: 'small.03' }), r('lamp', 'light', 'light', [3100, 0, 10]), r('lamp2', 'light', 'light', [2900, 0, 10])];
  const { units, of } = unitsOf(refs, (x) => B2[x.base]);
  assert.equal(of.get('p1'), of.get('house'));
  assert.equal(of.get('lamp'), undefined);
  assert.equal(units.size, 1);
});
