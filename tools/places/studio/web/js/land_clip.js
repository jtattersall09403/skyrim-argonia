// The land a subject stands in, for the capture check's "subject alone" pass (agent.js idPass): the subject is drawn
// alone over the land's depth (no colour) clipped to the subject's own plan box, so a part of it under the land (a
// hearth's ground disc sunk under the dirt) is hidden there as in the picture and never counted as unseen, while land
// elsewhere (a hill between the eye and the subject) hides nothing in that pass.

// The world plan box [minX, minY, maxX, maxY] of model boxes ({min: [x,y,z], max: [x,y,z]}) under 4x4 matrices given
// as 16 numbers in column order (three.js Matrix4.elements); null when there is none.
export function subjectBox(parts, margin = 0) {
  let b = null;
  for (const { box, matrices } of parts) {
    if (!box) continue;
    for (const e of matrices) {
      for (const x of [box.min[0], box.max[0]]) for (const y of [box.min[1], box.max[1]]) for (const z of [box.min[2], box.max[2]]) {
        const wx = e[0] * x + e[4] * y + e[8] * z + e[12], wy = e[1] * x + e[5] * y + e[9] * z + e[13];
        if (!b) b = [wx, wy, wx, wy];
        else { b[0] = Math.min(b[0], wx); b[1] = Math.min(b[1], wy); b[2] = Math.max(b[2], wx); b[3] = Math.max(b[3], wy); }
      }
    }
  }
  return b && [b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin];
}

// The four upright planes [nx, ny, nz, c] that keep only what lies over the plan box (n . p + c >= 0 is kept, as
// three.js clips).
export function boxPlanes(b) {
  return [[1, 0, 0, -b[0]], [0, 1, 0, -b[1]], [-1, 0, 0, b[2]], [0, -1, 0, b[3]]];
}

export const kept = (planes, p) => planes.every(([a, b, c, d]) => a * p[0] + b * p[1] + c * p[2] + d >= 0);
