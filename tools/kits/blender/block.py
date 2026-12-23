# blender -b -P block.py -- job.json   (written by tools/kits/block.py)
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
W, H = J["size"], int(J["size"] * .62)


def surface(name, d, n, tint):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .82
    if d:
        i = t.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(d, check_existing=True)
        col = i.outputs["Color"]
        if tint:
            a, x = t.nodes.new("ShaderNodeAttribute"), t.nodes.new("ShaderNodeMix")
            a.attribute_name, x.data_type, x.blend_type = "tint", "RGBA", "MULTIPLY"
            x.inputs["Factor"].default_value = 1
            t.links.new(col, x.inputs["A"])
            t.links.new(a.outputs["Color"], x.inputs["B"])
            col = x.outputs["Result"]
        t.links.new(col, b.inputs["Base Color"])
    if n:
        i, s, inv, c, k = (t.nodes.new(x) for x in ("ShaderNodeTexImage", "ShaderNodeSeparateColor", "ShaderNodeMath",
                                                   "ShaderNodeCombineColor", "ShaderNodeNormalMap"))
        i.image = bpy.data.images.load(n, check_existing=True)
        i.image.colorspace_settings.name = "Non-Color"
        i.image.alpha_mode = "CHANNEL_PACKED"
        inv.operation, inv.inputs[0].default_value = "SUBTRACT", 1
        t.links.new(i.outputs["Color"], s.inputs[0])
        t.links.new(s.outputs[1], inv.inputs[1])      # the game's green runs down the picture, Blender's up
        t.links.new(s.outputs[0], c.inputs[0])
        t.links.new(inv.outputs[0], c.inputs[1])
        t.links.new(s.outputs[2], c.inputs[2])
        t.links.new(c.outputs[0], k.inputs["Color"])
        t.links.new(k.outputs[0], b.inputs["Normal"])
    return m


def wire():
    m = bpy.data.materials.new("wire")
    m.use_nodes = True
    t, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    w, x = t.nodes.new("ShaderNodeWireframe"), t.nodes.new("ShaderNodeMix")
    w.use_pixel_size, w.inputs[0].default_value, x.data_type = True, .6, "RGBA"
    x.inputs["A"].default_value, x.inputs["B"].default_value = (.82, .82, .8, 1), (.02, .05, .3, 1)
    t.links.new(w.outputs[0], x.inputs["Factor"])
    t.links.new(x.outputs["Result"], b.inputs["Base Color"])
    return m


def mesh(z, count):
    """One mesh of a model, a material slot a texture."""
    n = [len(z[f"P{i}"]) for i in range(count)]
    f = [len(z[f"I{i}"]) for i in range(count)]
    off = np.cumsum([0, *n[:-1]])
    tri = np.vstack([z[f"I{i}"].reshape(-1, 3) + off[i] for i in range(count)])
    m = bpy.data.meshes.new("m")
    m.vertices.add(sum(n))
    m.vertices.foreach_set("co", np.vstack([z[f"P{i}"] for i in range(count)]).astype("f").ravel())
    m.loops.add(len(tri) * 3)
    m.loops.foreach_set("vertex_index", tri.astype("i").ravel())
    m.polygons.add(len(tri))
    m.polygons.foreach_set("loop_start", np.arange(0, len(tri) * 3, 3, "i"))
    m.polygons.foreach_set("material_index", np.repeat(np.arange(count), f).astype("i"))
    uv = np.vstack([z[f"U{i}"] for i in range(count)])[tri.ravel()].astype("f")
    uv[:, 1] = 1 - uv[:, 1]
    m.uv_layers.new(name="uv").data.foreach_set("uv", uv.ravel())
    col = np.vstack([np.asarray(z[f"C{i}"])[:, :4] if f"C{i}" in z else np.ones((n[i], 4)) for i in range(count)]).astype("f")
    m.color_attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", col.ravel())
    m.update(calc_edges=True)
    m.normals_split_custom_set_from_vertices(np.vstack([z[f"N{i}"] for i in range(count)]).astype("f"))
    return m


for num, job in enumerate(J["jobs"]):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising = "CYCLES", J["samples"], True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.view_settings.view_transform = "Standard"
    sc.cycles.max_bounces = 4
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .66, .78, 1)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    to = Vector(J["to"])
    side = math.degrees(math.atan2(to.y, to.x)) - 90
    sun.data.energy, sun.data.angle = 3.4, .01
    sun.rotation_euler = (math.radians(48), 0, math.radians(side + 48))
    sc.collection.objects.link(sun)
    mats = {u: surface(u, v["d"], v["n"], True) for u, v in J["tex"].items()}
    obs = []
    for m in job["models"]:
        me = mesh(np.load(m["npz"]), len(m["tex"]))
        for u in m["tex"]:
            me.materials.append(mats[u])
        for x, y, z, rx, ry, rz, s in m["at"]:
            o = bpy.data.objects.new("o", me)
            # Skyrim turns clockwise about each axis, Z first
            o.matrix_world = (Matrix.Translation((x, y, z)) @ Euler((-rx, -ry, -rz), "XYZ").to_matrix().to_4x4()
                              @ Matrix.Diagonal((s, s, s, 1)))
            sc.collection.objects.link(o)
        obs.append(me)
    if J["land"]:
        L = np.load(J["land"])
        gx, gy = np.meshgrid(L["x"], L["y"])
        P = (np.stack([gx, gy, L["z"]], -1) - np.array(J["eye"])) / 70
        a = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2])
        q = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new("land")
        me.from_pydata(P.reshape(-1, 3).tolist(), [], q.tolist())
        g = surface("land", None, None, False)
        g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .1, .06, 1)
        me.materials.append(g)
        sc.collection.objects.link(bpy.data.objects.new("land", me))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens, cam.data.clip_start, cam.data.clip_end = abs(J["lens"]), .05, 3000
    cam.rotation_euler = to.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    for row in J["rows"]:
        if row == "wire":
            w = wire()
            for me in obs:
                for i in range(len(me.materials)):
                    me.materials[i] = w
        sc.render.filepath = f"{J['out']}/{num}-{row}.png"
        bpy.ops.render.render(write_still=True)
