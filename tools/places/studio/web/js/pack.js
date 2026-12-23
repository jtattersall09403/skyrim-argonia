// A model's arrays at the size their values need, as the game's own meshes store them: normals as signed bytes (four, so
// each starts on a word), the index in two bytes where the part has few enough points. They are held twice, by the page
// and by the graphics context, and the build machine's graphics context is ordinary memory.
export function packGeometry(THREE, g) {
  const n = g.attributes.normal, i = g.index;
  if (n?.array instanceof Float32Array && n.itemSize === 3 && !n.isInterleavedBufferAttribute) {
    const a = n.array, b = new Int8Array(n.count * 4);
    for (let k = 0, s = 0, d = 0; k < n.count; k++, s += 3, d += 4) for (let c = 0; c < 3; c++) b[d + c] = Math.round(Math.max(-1, Math.min(1, a[s + c])) * 127);
    g.setAttribute('normal', new THREE.BufferAttribute(b, 4, true));
  }
  if (i?.array instanceof Uint32Array && g.attributes.position.count <= 65535) g.setIndex(new THREE.BufferAttribute(new Uint16Array(i.array), 1));
  return g;
}
