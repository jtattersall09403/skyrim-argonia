# blender -b -P picture.py -- jobs.json   (written by tools/kits/picture.py)
# One mesh a job, framed by its own size: "look" with its colour textures, "wire" with every triangle's edges drawn,
# "coll" with its collision in red over a pale copy.
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
W, H = J["size"], int(J["size"] * .8)


def mesh(name, P, I, U=None, C=None):
    m = bpy.data.meshes.new(name)
    m.vertices.add(len(P))
    m.vertices.foreach_set("co", np.asarray(P, "f").ravel())
    n = len(I)
    m.loops.add(n * 3)
    m.loops.foreach_set("vertex_index", np.asarray(I, "i").ravel())
    m.polygons.add(n)
    m.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, "i"))
    if U is not None:
        uv = U[np.asarray(I).ravel()].astype("f")
        uv[:, 1] = 1 - uv[:, 1]
        m.uv_layers.new(name="uv").data.foreach_set("uv", uv.ravel())
    if C is not None:
        m.color_attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.asarray(C, "f").ravel())
    m.update(calc_edges=True)
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def plain(name, rgb, alpha=1.0, wire=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = .9
    b.inputs["Alpha"].default_value = alpha
    if wire:
        w = t.nodes.new("ShaderNodeWireframe")
        w.use_pixel_size = True
        w.inputs[0].default_value = .7
        mix = t.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value, mix.inputs["B"].default_value = (*rgb, 1), (*wire, 1)
        t.links.new(w.outputs[0], mix.inputs["Factor"])
        t.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def textured(s, tint):
    m = plain("t", (.6, .6, .58))
    t, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    if s["tex"]:
        i = t.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(s["tex"], check_existing=True)
        out = i.outputs["Color"]
        if tint:
            a = t.nodes.new("ShaderNodeAttribute")
            a.attribute_name = "tint"
            x = t.nodes.new("ShaderNodeMix")
            x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            x.inputs["Factor"].default_value = 1
            t.links.new(out, x.inputs["A"])
            t.links.new(a.outputs["Color"], x.inputs["B"])
            out = x.outputs["Result"]
        t.links.new(out, b.inputs["Base Color"])
        if s["cut"] is not None:
            c = t.nodes.new("ShaderNodeMath")
            c.operation = "GREATER_THAN"
            c.inputs[1].default_value = s["cut"]
            t.links.new(i.outputs["Alpha"], c.inputs[0])
            t.links.new(c.outputs[0], b.inputs["Alpha"])
    return m


for job in J["jobs"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 24, False
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.62, .7, .78, 1)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 3.2, .05, (math.radians(50), 0, math.radians(J["az"] + 50))
    sc.collection.objects.link(sun)
    Z = np.load(job["npz"])
    obs, pts = [], []
    for s in job["shapes"]:
        k = s["i"]
        tint = f"C{k}" in Z
        o = mesh(f"s{k}", Z[f"P{k}"], Z[f"I{k}"], Z[f"U{k}"] if f"U{k}" in Z else None, Z[f"C{k}"] if tint else None)
        o.data.materials.append(textured(s, tint))
        obs.append(o)
        pts.append(Z[f"P{k}"])
    pts = np.vstack(pts)
    lo, hi = pts.min(0), pts.max(0)
    mid, rad = Vector(((lo + hi) / 2).tolist()), float(np.linalg.norm(hi - lo)) / 2
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens, cam.data.clip_end = 50, 5000
    az, el = math.radians(J["az"]), math.radians(18)
    cam.location = mid + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * rad * 3.05
    cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    for row in J["rows"]:
        if row == "wire":
            w = plain("wire", (.82, .82, .8), wire=(.02, .05, .3))
            for o in obs:
                o.data.materials[0] = w
        if row == "coll":
            g = plain("ghost", (.85, .85, .85), alpha=.35)
            for o in obs:
                o.data.materials[0] = g
            c = Z["coll"].reshape(-1, 3)
            if len(c):
                o = mesh("coll", c, np.arange(len(c)).reshape(-1, 3))
                o.data.materials.append(plain("red", (.8, .1, .05), alpha=.75, wire=(.2, 0, 0)))
        sc.render.filepath = f"{job['out']}/{row}.png"
        bpy.ops.render.render(write_still=True)
