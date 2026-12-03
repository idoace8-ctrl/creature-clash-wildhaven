#!/usr/bin/env python3
"""Wildhaven Emerald Meadows Art Pass V2.

Creates an editable Blender scene, a mobile-conscious environment GLB, three
separate effect kits, cinematic previews and a machine-readable QA manifest.
Run with Blender 4.x:
  blender -b --factory-startup --python generate_wildhaven_art_v2.py -- --output-dir cloud_output/art-v2
"""
from __future__ import annotations

import argparse
import json
import math
import random
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

SEED = 20261203
random.seed(SEED)
COLL = {}


def args_from_cli():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--render-scale", type=float, default=0.82)
    return parser.parse_args(argv)


def collection(name):
    result = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(result)
    COLL[name] = result
    return result


def link_obj(obj, coll):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def mat(name, color, rough=0.8, metallic=0.0, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if socket:
            socket.default_value = (*emission, 1.0)
        power = bsdf.inputs.get("Emission Strength")
        if power:
            power.default_value = strength
    return m


def make_tileable_texture(out, name, base_rgb, strength=0.18, resolution=512, seed=1):
    """Generate a compact seamless colour texture using periodic multi-octave fields."""
    import numpy as np

    texture_dir = out / "textures"
    texture_dir.mkdir(parents=True, exist_ok=True)
    axis = np.linspace(0.0, math.tau, resolution, endpoint=False, dtype=np.float32)
    xx, yy = np.meshgrid(axis, axis)
    rng = np.random.default_rng(seed)
    field = np.zeros((resolution, resolution), dtype=np.float32)
    total = 0.0
    # Integer spatial frequencies make the texture wrap seamlessly in both axes.
    for frequency, amplitude in [(2, 0.42), (4, 0.24), (9, 0.16), (18, 0.10), (37, 0.08)]:
        phase_a, phase_b = rng.uniform(0, math.tau, size=2)
        field += amplitude * (
            np.sin(frequency * xx + phase_a) *
            np.cos((frequency + 1) * yy + phase_b)
        )
        total += amplitude
    field /= max(total, 1e-6)
    # A second fine-grain field keeps the surface from looking airbrushed.
    grain = (
        np.sin(53 * xx + 1.7) * np.cos(47 * yy + 0.4) * 0.45 +
        np.sin(83 * xx + 0.6) * np.cos(71 * yy + 2.1) * 0.25
    ).astype(np.float32)
    values = np.empty((resolution, resolution, 4), dtype=np.float32)
    for channel, base in enumerate(base_rgb):
        channel_field = field * strength + grain * strength * 0.16
        values[:, :, channel] = np.clip(float(base) * (1.0 + channel_field), 0.0, 1.0)
    values[:, :, 3] = 1.0

    image = bpy.data.images.new(name, width=resolution, height=resolution, alpha=False, float_buffer=False)
    image.pixels.foreach_set(values.ravel())
    image.filepath_raw = str(texture_dir / f"{name.lower().replace(' ', '_')}.png")
    image.file_format = "PNG"
    image.save()
    image.pack()
    return image


def apply_texture(material, image, mix_vertex=False, bump_strength=0.075, multiply_base=False):
    """Connect a packed UV texture to Principled BSDF; keep vertex tint as a gentle overlay."""
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        raise RuntimeError(f"Material {material.name} has no Principled BSDF")
    tex = nodes.new("ShaderNodeTexImage")
    tex.name = f"{material.name}_Albedo"
    tex.label = "Packed tileable surface texture"
    tex.image = image
    tex.extension = "REPEAT"
    tex.interpolation = "Linear"
    uv = nodes.new("ShaderNodeTexCoord")
    links.new(uv.outputs["UV"], tex.inputs["Vector"])

    if mix_vertex:
        vertex = next((node for node in nodes if node.bl_idname == "ShaderNodeVertexColor"), None)
        if vertex is not None:
            mix = nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs["Fac"].default_value = 0.34
            links.new(vertex.outputs["Color"], mix.inputs["Color1"])
            links.new(tex.outputs["Color"], mix.inputs["Color2"])
            links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    elif multiply_base:
        base = nodes.new("ShaderNodeRGB")
        base.outputs["Color"].default_value = material.diffuse_color
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs["Fac"].default_value = 0.58
        links.new(base.outputs["Color"], mix.inputs["Color1"])
        links.new(tex.outputs["Color"], mix.inputs["Color2"])
        links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.035
    links.new(tex.outputs["Color"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return tex


def unwrap_for_gltf(objects):
    """Generate UV islands once per merged mesh so packed textures survive GLB export."""
    for obj in objects:
        if not obj or obj.type != "MESH" or len(obj.data.polygons) == 0:
            continue
        if len(obj.data.uv_layers) > 0:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.018, area_weight=0.25, angle_limit=math.radians(66))
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)


def mesh_object(name, verts, faces, materials, coll, smooth=False):
    data = bpy.data.meshes.new(name + "_Mesh")
    data.from_pydata(verts, [], faces)
    for material in materials:
        data.materials.append(material)
    data.update()
    obj = bpy.data.objects.new(name, data)
    coll.objects.link(obj)
    if smooth:
        for poly in data.polygons:
            poly.use_smooth = True
    return obj


def apply_transform(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)


def ico(name, loc, scale, material, coll, subdivisions=2, noise=0.0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if noise:
        for v in obj.data.vertices:
            p = v.co.normalized()
            n = math.sin(p.x * 7.1 + p.y * 2.3) * math.cos(p.z * 6.4 - p.x * 3.7)
            v.co *= 1.0 + noise * n
    for f in obj.data.polygons:
        f.use_smooth = subdivisions >= 2
    obj.data.materials.append(material)
    link_obj(obj, coll)
    return obj


def box(name, loc, scale, material, coll, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    apply_transform(obj)
    if bevel:
        mod = obj.modifiers.new("Soft worn edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.materials.append(material)
    link_obj(obj, coll)
    return obj


def cylinder_between(name, start, end, r0, r1, material, coll, vertices=12):
    a, b = Vector(start), Vector(end)
    direction = b - a
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices, radius1=r0, radius2=r1,
        depth=direction.length, location=(a + b) * 0.5
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(material)
    link_obj(obj, coll)
    return obj


def curve_mesh(name, points, radius, material, coll, resolution=12):
    curve = bpy.data.curves.new(name + "_Curve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = resolution
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, point in zip(spline.bezier_points, points):
        bp.co = point
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    coll.objects.link(obj)
    obj.data.materials.append(material)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    obj.name = name
    obj.select_set(False)
    return obj


def torus(name, loc, major, minor, material, coll, ground=True):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=48, minor_segments=10,
        major_radius=major, minor_radius=minor, location=loc
    )
    obj = bpy.context.object
    obj.name = name
    if ground:
        obj.rotation_euler[0] = math.pi / 2
    obj.data.materials.append(material)
    link_obj(obj, coll)
    return obj


def catmull(points, steps=10):
    pts = [Vector((p[0], p[1])) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0, p1 = pts[max(0, i - 1)], pts[i]
        p2, p3 = pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            p = 0.5 * (
                2*p1 + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2
                + (-p0+3*p1-3*p2+p3)*t3
            )
            out.append(p)
    out.append(pts[-1])
    return out


PATH_POINTS = [(-3, -46), (-4, -34), (-2, -25), (1, -17), (7, -11),
               (15, -7), (22, -5.5), (28, -5.5), (34, -1), (36, 7),
               (35, 16), (30, 23), (33, 27)]
PATH_SAMPLES = catmull(PATH_POINTS, 12)


def river_x(z):
    return 25.0 + 2.1 * math.sin(z * 0.057) + 0.55 * math.sin(z * 0.19)


def polyline_distance(x, z, points):
    best = 9999.0
    for a, b in zip(points[:-1], points[1:]):
        ax, az = a
        bx, bz = b
        dx, dz = bx-ax, bz-az
        denom = dx*dx + dz*dz
        t = 0.0 if denom == 0 else max(0.0, min(1.0, ((x-ax)*dx+(z-az)*dz)/denom))
        px, pz = ax+t*dx, az+t*dz
        best = min(best, math.hypot(x-px, z-pz))
    return best


def height(x, z):
    # More legible rolling hills: broad forms plus two smaller undulations.
    h = 0.62*math.sin(x*0.105)*math.cos(z*0.093)
    h += 0.42*math.sin((x+z)*0.16)
    h += 0.24*math.cos(z*0.23-x*0.07)
    h += 5.3*math.exp(-(((x-30)**2)/260 + ((z-25)**2)/180))
    h += 3.6*math.exp(-(((x-4)**2)/220 + ((z+34)**2)/155))
    h += 2.4*math.exp(-(((x-(-34))**2)/200 + ((z+26)**2)/220))
    # Lower, soften the river corridor and keep the main trail gently graded.
    h -= 1.05*math.exp(-((x-river_x(z))**2)/18.0)
    d = polyline_distance(x, z, PATH_POINTS)
    h -= 0.42*math.exp(-(d*d)/7.0)
    return h


def ribbon(name, samples, width, y_fn, material, coll, width_var=0.0, offset=0.05):
    verts, faces = [], []
    for i, p in enumerate(samples):
        if i == 0:
            tangent = samples[1] - samples[0]
        elif i == len(samples)-1:
            tangent = samples[-1] - samples[-2]
        else:
            tangent = samples[i+1] - samples[i-1]
        tangent.normalize()
        side = Vector((-tangent.y, tangent.x))
        w = width * (1.0 + width_var * math.sin(i * 0.18))
        for sign in (-1, 1):
            q = p + side * (0.5*w*sign)
            verts.append((q.x, y_fn(q.x, q.y) + offset, q.y))
    for i in range(len(samples)-1):
        a = i*2
        faces.append((a, a+2, a+3, a+1))
    return mesh_object(name, verts, faces, [material], coll, smooth=True)


def terrain(coll, ground_material):
    size, steps = 96.0, 112
    verts, faces = [], []
    colors = []
    for iz in range(steps+1):
        z = -size/2 + size*iz/steps
        for ix in range(steps+1):
            x = -size/2 + size*ix/steps
            y = height(x, z)
            verts.append((x, y, z))
            path_d = polyline_distance(x, z, PATH_POINTS)
            river_d = abs(x-river_x(z))
            alt = max(0.0, min(1.0, (y+0.45)/4.0))
            shade = 0.035*math.sin(x*0.8+z*0.6)*math.cos(z*0.7)
            if path_d < 2.05:
                c = (0.60+shade, 0.44+shade*0.7, 0.28+shade*0.45, 1)
            elif river_d < 4.0:
                c = (0.36+shade, 0.50+shade, 0.34+shade*0.5, 1)
            else:
                c = (0.42+alt*0.07+shade, 0.60+alt*0.08+shade, 0.30+shade*0.55, 1)
            colors.append(tuple(max(0.0, min(1.0, v)) for v in c))
    for iz in range(steps):
        for ix in range(steps):
            a = iz*(steps+1)+ix
            b, d = a+1, a+steps+1
            c = d+1
            faces.append((a, d, c, b))
    obj = mesh_object("EMV2_Terrain_96m", verts, faces, [ground_material], coll, smooth=True)
    # Surface color is supplied by the packed meadow albedo texture; do not
    # export a second vertex tint that would multiply the same color again.
    return obj


def create_tree_proto(coll, bark, leaf_dark, leaf_mid, leaf_light, variant=0):
    """Three distinct canopy silhouettes share one low-cost tree family."""
    parts = []
    heights = (5.25, 6.15, 4.65)
    height_scale = heights[variant % 3] / 5.25
    trunk_top = heights[variant % 3]
    parts.append(cylinder_between(
        "Tree_Trunk",
        (0,0,0),
        (0.10,trunk_top,0),
        0.46 if variant != 1 else 0.38,
        0.18,
        bark,
        coll,
        14,
    ))
    branch_sets = [
        [
            ((0,1.65,0),(-1.35,3.55,0.25)),
            ((0.05,2.2,0),(1.35,3.85,-0.18)),
            ((0.02,2.85,0),(-0.45,5.05,-0.32)),
            ((0,2.4,0.05),(0.55,3.8,1.28)),
            ((0,3.1,-0.05),(-0.20,4.35,-1.10)),
            ((-0.25,3.3,0.05),(-1.45,4.8,-0.55)),
            ((0.25,3.5,0.05),(1.30,4.9,0.55)),
        ],
        [
            ((0,2.1,0),(-1.20,4.20,0.15)),
            ((0.05,2.8,0),(1.25,4.65,-0.10)),
            ((0,3.4,0),(-0.50,5.75,-0.25)),
            ((0,3.1,0.05),(0.68,4.65,1.10)),
            ((-0.10,4.0,0),(0.35,5.75,-0.95)),
            ((-0.20,3.9,0.05),(-1.35,5.50,-0.55)),
        ],
        [
            ((0,1.45,0),(-1.55,3.25,0.20)),
            ((0.05,1.95,0),(1.55,3.45,-0.15)),
            ((0,2.4,0),(-0.35,4.15,-0.25)),
            ((0,2.15,0.05),(0.75,3.70,1.25)),
            ((0,2.5,-0.05),(-0.45,3.95,-1.18)),
            ((-0.2,2.7,0.05),(-1.6,4.0,-0.65)),
            ((0.25,2.8,0.05),(1.5,4.0,0.58)),
        ],
    ]
    for a,b in branch_sets[variant % 3]:
        parts.append(cylinder_between("Tree_Branch",a,b,0.17,0.045,bark,coll,8))

    canopy_sets = [
        [
            ((0.00,4.30,0.00),(1.48,0.92,1.26),leaf_mid),
            ((-1.05,3.85,0.22),(1.08,0.86,0.92),leaf_dark),
            ((1.10,4.08,-0.18),(1.10,0.88,0.98),leaf_light),
            ((0.08,5.18,-0.24),(1.02,0.98,0.96),leaf_mid),
            ((-0.52,4.70,0.86),(0.90,0.69,0.78),leaf_light),
            ((0.62,4.48,-0.88),(0.82,0.72,0.76),leaf_dark),
            ((-0.92,4.78,-0.50),(0.72,0.78,0.80),leaf_mid),
            ((1.28,4.65,0.53),(0.74,0.68,0.72),leaf_dark),
            ((-0.18,5.58,0.34),(0.74,0.72,0.77),leaf_light),
            ((0.28,3.92,0.94),(0.76,0.61,0.68),leaf_mid),
            ((-1.20,4.18,-0.78),(0.68,0.62,0.67),leaf_light),
        ],
        [
            ((0.00,5.05,0.00),(1.20,1.02,1.16),leaf_dark),
            ((-0.82,4.30,0.18),(0.92,0.78,0.88),leaf_mid),
            ((0.90,4.45,-0.20),(0.94,0.78,0.86),leaf_light),
            ((0.05,6.10,-0.18),(0.92,0.84,0.90),leaf_mid),
            ((-0.55,5.40,0.72),(0.78,0.72,0.78),leaf_light),
            ((0.65,5.30,-0.78),(0.75,0.72,0.78),leaf_dark),
            ((-1.18,4.85,-0.55),(0.65,0.62,0.68),leaf_mid),
            ((1.18,4.90,0.56),(0.68,0.64,0.70),leaf_light),
            ((-0.10,6.58,0.28),(0.62,0.66,0.67),leaf_dark),
        ],
        [
            ((0.00,3.75,0.00),(1.72,0.72,1.32),leaf_mid),
            ((-1.20,3.35,0.20),(1.08,0.68,0.92),leaf_dark),
            ((1.22,3.42,-0.18),(1.12,0.72,0.98),leaf_light),
            ((0.10,4.52,-0.24),(1.12,0.80,0.98),leaf_mid),
            ((-0.68,4.10,0.85),(0.95,0.62,0.75),leaf_light),
            ((0.72,3.92,-0.92),(0.92,0.63,0.77),leaf_dark),
            ((-1.45,3.86,-0.48),(0.72,0.60,0.75),leaf_mid),
            ((1.42,4.05,0.50),(0.76,0.65,0.78),leaf_dark),
        ],
    ]
    for index,(loc,scale,material) in enumerate(canopy_sets[variant % 3]):
        scaled_loc=(loc[0],loc[1]*height_scale,loc[2])
        scaled_size=(scale[0],scale[1]*height_scale,scale[2])
        parts.append(ico(
            "Tree_Canopy_Cluster",
            scaled_loc,
            scaled_size,
            material,
            coll,
            2,
            0.24 if index % 2 == 0 else 0.20,
        ))
        for face in parts[-1].data.polygons:
            face.use_smooth = False
    return join_group(parts, f"Tree_Prototype_V{variant+1}")

def join_group(objects, name):
    items = [o for o in objects if o and o.name in bpy.data.objects and o.type == "MESH"]
    if not items:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for obj in items:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = items[0]
    bpy.ops.object.join()
    result = bpy.context.object
    result.name = name
    result.data.name = name + "_Mesh"
    result.select_set(False)
    return result


def join_by_prefix(coll, prefix, name):
    items=[o for o in list(coll.objects) if o.type=="MESH" and o.name.startswith(prefix)]
    if len(items)<2:
        return items[0] if items else None
    return join_group(items,name)


def grass_field(coll, materials, count=720):
    verts, faces, indices = [], [], []
    for _ in range(count):
        x, z = random.uniform(-43,43), random.uniform(-43,43)
        if polyline_distance(x,z,PATH_POINTS) < 2.8 or abs(x-river_x(z)) < 4.2:
            continue
        base_y = height(x,z)+0.022
        # Wider multi-blade tufts read as soft meadow grass, not isolated black spikes.
        blade_count = random.randint(5,7)
        for _b in range(blade_count):
            angle = random.random()*math.tau
            length = random.uniform(0.13,0.30)
            width = random.uniform(0.07,0.13)
            dx,dz = math.cos(angle),math.sin(angle)
            lean = random.uniform(0.035,0.19)
            lateral = Vector((-dz,0,dx))
            base = Vector((x+random.uniform(-0.13,0.13),base_y,z+random.uniform(-0.13,0.13)))
            mid = base + Vector((dx*lean*0.55,length*0.62,dz*lean*0.55))
            tip = base + Vector((dx*lean,length,dz*lean))
            base_width = lateral * width
            mid_width = lateral * (width*0.62)
            start = len(verts)
            verts.extend([
                tuple(base-base_width),
                tuple(base+base_width),
                tuple(mid-mid_width),
                tuple(mid+mid_width),
                tuple(tip),
            ])
            front = [
                (start,start+1,start+3),
                (start,start+3,start+2),
                (start+2,start+3,start+4),
            ]
            faces.extend(front)
            faces.extend([tuple(reversed(face)) for face in front])
            material_index=random.randrange(len(materials))
            indices.extend([material_index]*6)
    obj = mesh_object("EMV2_Grass_Clusters",verts,faces,materials,coll,smooth=False)
    for i,poly in enumerate(obj.data.polygons):
        poly.material_index = indices[i]
    for material in materials:
        material.use_backface_culling=False
    return obj


def make_fern(coll, x, z, green_a, green_b, scale=1.0):
    # Build one batched mesh per fern instead of hundreds of separate leaf objects.
    verts, faces, material_ids = [], [], []
    y = height(x, z)
    for i in range(9):
        a = i * math.tau / 9
        dx, dz = math.cos(a), math.sin(a)
        length = 0.68 * scale
        base = Vector((x, y + 0.06 * scale, z))
        tip = Vector((x + dx * length, y + 0.78 * scale, z + dz * length))
        axis = (tip - base).normalized()
        side = Vector((-dz, 0.0, dx)).normalized()
        # Thin central rachis, with a slight upward curve.
        for j in range(5):
            t0, t1 = j / 5, (j + 1) / 5
            c0 = base.lerp(tip, t0)
            c1 = base.lerp(tip, t1)
            w0, w1 = 0.018 * scale * (1 - t0 * 0.55), 0.018 * scale * (1 - t1 * 0.55)
            start = len(verts)
            verts.extend([
                tuple(c0 - side * w0), tuple(c0 + side * w0),
                tuple(c1 + side * w1), tuple(c1 - side * w1),
            ])
            faces.extend([(start, start + 1, start + 2), (start, start + 2, start + 3)])
            material_ids.extend([1, 1])
        # Four pairs of pointed leaflets along each frond.
        for k in range(1, 5):
            t = k / 5
            center = base.lerp(tip, t)
            leaflet_len = (0.23 * (1 - t * 0.32)) * scale
            for sign in (-1, 1):
                direction = (side * sign * 0.82 + axis * 0.30).normalized()
                leaf_tip = center + direction * leaflet_len
                leaf_mid = center.lerp(leaf_tip, 0.55) + Vector((0, 0.045 * scale, 0))
                width = 0.065 * scale * (1 - t * 0.30)
                across = Vector((-direction.z, 0.0, direction.x)).normalized() * width
                start = len(verts)
                verts.extend([
                    tuple(center),
                    tuple(leaf_mid - across),
                    tuple(leaf_tip),
                    tuple(leaf_mid + across),
                ])
                faces.extend([
                    (start, start + 1, start + 2),
                    (start, start + 2, start + 3),
                    (start + 2, start + 1, start),
                    (start + 3, start + 2, start),
                ])
                material_ids.extend([0, 0, 0, 0])
    obj = mesh_object("Fern_Cluster", verts, faces, [green_a, green_b], coll, smooth=True)
    for index, poly in enumerate(obj.data.polygons):
        poly.material_index = material_ids[index]
    return obj


def flower_patch(coll, x, z, petal_mat, core_mat, stem_mat, scale=1.0):
    # One combined mesh per patch: low-poly petals remain dimensional but cheap.
    verts, faces, material_ids = [], [], []
    y0 = height(x, z)
    for flower_index in range(3):
        fx = x + random.uniform(-0.45, 0.45) * scale
        fz = z + random.uniform(-0.45, 0.45) * scale
        fy = height(fx, fz)
        h = random.uniform(0.25, 0.48) * scale
        # Stem as a tapered six-sided prism.
        sides = 6
        for ring_y, radius in [(fy, 0.018 * scale), (fy + h, 0.011 * scale)]:
            for side_index in range(sides):
                angle = side_index * math.tau / sides
                verts.append((fx + math.cos(angle) * radius, ring_y, fz + math.sin(angle) * radius))
        stem_start = len(verts) - sides * 2
        for side_index in range(sides):
            nxt = (side_index + 1) % sides
            faces.append((stem_start + side_index, stem_start + nxt,
                          stem_start + sides + nxt, stem_start + sides + side_index))
            material_ids.append(2)
        # Five rounded, pointed petals around a raised centre.
        for petal_index in range(5):
            a = petal_index * math.tau / 5
            direction = Vector((math.cos(a), 0.0, math.sin(a)))
            across = Vector((-math.sin(a), 0.0, math.cos(a)))
            center = Vector((fx, fy + h, fz))
            length = 0.16 * scale
            width = 0.072 * scale
            p0 = center + direction * 0.02
            p1 = center + direction * (length * 0.55) + across * width
            p2 = center + direction * length + Vector((0, 0.018 * scale, 0))
            p3 = center + direction * (length * 0.55) - across * width
            p4 = center + direction * (length * 0.52) + Vector((0, 0.035 * scale, 0))
            start = len(verts)
            verts.extend([tuple(p0), tuple(p1), tuple(p2), tuple(p3), tuple(p4)])
            faces.extend([
                (start, start + 1, start + 4),
                (start + 1, start + 2, start + 4),
                (start + 2, start + 3, start + 4),
                (start + 3, start, start + 4),
            ])
            material_ids.extend([0, 0, 0, 0])
        # Dark/golden flower heart.
        heart = (fx, fy + h + 0.045 * scale, fz)
        r = 0.052 * scale
        start = len(verts)
        verts.extend([
            (heart[0] - r, heart[1], heart[2]),
            (heart[0], heart[1] + r * 0.65, heart[2] - r),
            (heart[0] + r, heart[1], heart[2]),
            (heart[0], heart[1] + r * 0.65, heart[2] + r),
            (heart[0], heart[1] - r * 0.35, heart[2]),
        ])
        faces.extend([
            (start, start + 1, start + 4),
            (start + 1, start + 2, start + 4),
            (start + 2, start + 3, start + 4),
            (start + 3, start, start + 4),
        ])
        material_ids.extend([1, 1, 1, 1])
    obj = mesh_object("Flower_Patch", verts, faces, [petal_mat, core_mat, stem_mat], coll, smooth=False)
    for index, poly in enumerate(obj.data.polygons):
        poly.material_index = material_ids[index]
    return obj


def create_rock(coll,loc,scale,material,moss):
    x,y,z=loc
    rock=ico("Meadow_Rock",loc,scale,material,coll,2,0.13)
    rock.rotation_euler=(random.uniform(-0.2,0.2),random.random()*math.tau,random.uniform(-0.16,0.16))
    # Small moss pad on the upper plane breaks the single-material stone look.
    ico("Rock_Moss",(x,y+scale[1]*0.55,z),(scale[0]*0.58,scale[1]*0.18,scale[2]*0.52),moss,coll,1,0.08)
    return rock


def water_and_bank(coll, water, foam, stones, reeds, lily, sparkle):
    samples=[Vector((river_x(-46+i*92/180),-46+i*92/180)) for i in range(181)]
    ribbon("EMV2_Whispering_River",samples,5.6,lambda x,z:height(x,z)-0.02,water,coll,0.12,0.09)
    foam_points=[]
    for i in range(18,162,4):
        p=samples[i]
        foam_points.append((p.x-2.45,height(p.x-2.45,p.y)+0.15,p.y))
    curve_mesh("River_Whitewater_Thread",foam_points,0.055,foam,coll,10)
    for i in range(28):
        idx=random.randint(8,172)
        p=samples[idx]
        side=random.choice([-1,1])
        x=p.x+side*random.uniform(2.8,4.8)
        z=p.y+random.uniform(-1.5,1.5)
        y=height(x,z)+0.18
        size=random.uniform(0.22,0.72)
        ico("Riverbank_Stone",(x,y,z),(size,size*0.55,size*0.75),random.choice(stones),coll,2,0.08)
        if i%4==0:
            cylinder_between("Reed_Stem",(x+0.45,y,z),(x+0.48,y+random.uniform(0.7,1.2),z),0.025,0.008,reeds,coll,6)
    # Lily pads and their subtle warm flower centres.
    for i in range(13):
        idx=random.randint(24,156)
        p=samples[idx]
        x=p.x+random.uniform(-1.7,1.7)
        z=p.y+random.uniform(-1.6,1.6)
        pad=ico("Water_Lily_Pad",(x,height(x,z)+0.14,z),(0.45,0.045,0.34),lily,coll,2)
        pad.rotation_euler[1]=random.random()*math.tau
        ico("Water_Lily_Bloom",(x,height(x,z)+0.22,z),(0.12,0.055,0.12),sparkle,coll,1)
    # A small stepped spill and stylized waterfall at the northern bend.
    fx,fz=river_x(18),18
    base=height(fx,fz)
    box("River_Spill_Ledge",(fx,base+0.65,fz),(7.6,0.8,1.0),random.choice(stones),coll,0.22)
    verts=[(fx-2.2,base+0.75,fz),(fx+2.2,base+0.75,fz),(fx+2.0,base-0.7,fz+0.38),(fx-2.0,base-0.7,fz+0.38)]
    mesh_object("Waterfall_Sheet",verts,[(0,1,2,3)],[water],coll,smooth=True)
    curve_mesh("Waterfall_Foam",[(fx-1.7,base+0.12,fz+0.4),(fx-0.4,base-0.45,fz+0.42),(fx+1.2,base-0.62,fz+0.4)],0.11,foam,coll,12)
    for i in range(22):
        x=fx+random.uniform(-2.2,2.2)
        z=fz+random.uniform(-0.25,1.2)
        ico("Waterfall_Spray",(x,base+random.uniform(-0.1,0.85),z),(0.055,0.11,0.055),sparkle,coll,1)


def create_bridge(coll,stone,stone_light,bronze):
    z=-5.5
    x0,x1=17.4,32.4
    y=height(24.8,z)+0.55
    box("River_Bridge_Deck",(24.9,y,z),(15.0,0.7,4.2),stone,coll,0.28)
    # Raised parapets, broken into fitted blocks for a hand-built silhouette.
    for side in (-1,1):
        for i in range(8):
            x=x0+i*(x1-x0)/7
            box("Bridge_Rail_Block",(x,y+0.78,z+side*1.72),(1.42,0.68,0.36),stone_light,coll,0.12)
        curve_mesh("Bridge_Bronze_Inlay",[(x0,y+0.37,z+side*1.95),(24.8,y+0.42,z+side*1.95),(x1,y+0.37,z+side*1.95)],0.035,bronze,coll,8)
    # Three shallow arches visible below the bridge edge.
    for x in (20.0,24.8,29.6):
        curve_mesh("Bridge_Arch_Rib",[(x-1.4,y-0.05,z-1.9),(x-0.8,y-0.78,z),(x,y-0.95,z+0.1),(x+0.8,y-0.78,z),(x+1.4,y-0.05,z+1.9)],0.22,stone_light,coll,8)
    for i in range(5):
        box("Bridge_Approach_Paver",(x0-1.2-i*0.8,y-0.2,z),(1.0,0.28,4.0),stone,coll,0.12)


def create_observatory(coll,stone,stone_warm,stone_light,moss,bronze,crystal,gold):
    """A compact, climbable astral ruin with layered masonry and a clear core."""
    sx, sz = 33.0, 27.0
    ground_y = height(sx, sz)

    # Three offset masonry courses create a raised platform rather than one flat disc.
    platform_courses = [
        (4.75, 0.72, 0.00, stone_warm),
        (4.10, 0.52, 0.70, stone_light),
        (3.42, 0.34, 1.20, stone),
    ]
    platform_top = ground_y
    for index, (radius, depth, lift, material) in enumerate(platform_courses):
        center_y = ground_y + lift + depth * 0.5
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=96,
            radius=radius,
            depth=depth,
            location=(sx, center_y, sz),
        )
        obj = bpy.context.object
        obj.name = f"Observatory_Platform_Course_{index+1}"
        obj.rotation_euler[0] = math.pi / 2
        obj.data.materials.append(material)
        bevel = obj.modifiers.new("Worn platform bevel", "BEVEL")
        bevel.width = 0.12 if index < 2 else 0.075
        bevel.segments = 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=bevel.name)
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
        link_obj(obj, coll)
        platform_top = ground_y + lift + depth

    # Stone rim blocks break the perfect cylinder silhouette and provide scale.
    for i in range(24):
        a = i * math.tau / 24
        radius = 4.58
        x, z = sx + math.cos(a) * radius, sz + math.sin(a) * radius
        block = box(
            f"Observatory_Rim_Block_{i:02d}",
            (x, ground_y + 0.52, z),
            (0.74, 0.72, 0.46),
            stone_light if i % 3 == 0 else stone_warm,
            coll,
            0.10,
        )
        block.rotation_euler[1] = -a

    # The entrance stair climbs toward the central courtyard from the south.
    stair_count = 7
    for index in range(stair_count):
        fraction = (index + 1) / stair_count
        z = sz - 7.8 + index * 0.82
        top_y = ground_y + fraction * 1.56
        step = box(
            f"Observatory_Entrance_Step_{index+1:02d}",
            (sx, top_y - 0.14, z),
            (3.55 - index * 0.08, 0.28, 0.92),
            stone_warm if index % 2 == 0 else stone_light,
            coll,
            0.10,
        )
        step.rotation_euler[1] = random.uniform(-0.015, 0.015)
        for side in (-1, 1):
            ico(
                f"Observatory_Step_Rune_{index}_{side}",
                (sx + side * (1.20 - index * 0.025), top_y + 0.015, z),
                (0.045, 0.018, 0.19),
                gold,
                coll,
                1,
            )

    # Broken, uneven columns leave sight lines to the central relic.
    column_specs = [
        (18, 3.45), (62, 2.50), (108, 3.90), (154, 2.15),
        (202, 3.35), (246, 2.55), (292, 3.65), (336, 2.25),
    ]
    for index, (degrees, height_value) in enumerate(column_specs):
        angle = math.radians(degrees)
        radius = 3.02 + 0.10 * math.sin(angle * 2.0)
        px, pz = sx + math.cos(angle) * radius, sz + math.sin(angle) * radius
        base = platform_top - 0.02
        width = random.uniform(0.27, 0.37)
        cylinder_between(
            f"Observatory_Ruin_Column_{index:02d}",
            (px, base, pz),
            (px + random.uniform(-0.10, 0.10), base + height_value, pz + random.uniform(-0.08, 0.08)),
            width + 0.06,
            width * 0.72,
            stone_light if index % 3 == 0 else stone,
            coll,
            16,
        )
        cap = box(
            f"Observatory_Column_Capital_{index:02d}",
            (px, base + height_value + 0.08, pz),
            (width * 2.65, 0.24, width * 2.65),
            stone_warm,
            coll,
            0.08,
        )
        cap.rotation_euler[1] = angle
        if index % 2 == 0:
            ico(
                f"Observatory_Capital_Moss_{index:02d}",
                (px + 0.12, base + height_value + 0.22, pz - 0.08),
                (0.28, 0.11, 0.24),
                moss,
                coll,
                2,
                0.08,
            )

    # Two broken astral ribs and a short crossbar frame the central crystal.
    for start_angle, end_angle, radius, y in [
        (18, 152, 2.78, platform_top + 3.65),
        (206, 328, 2.78, platform_top + 3.35),
        (38, 124, 1.95, platform_top + 4.15),
    ]:
        points = []
        for j in range(22):
            a = math.radians(start_angle + (end_angle - start_angle) * j / 21)
            points.append((
                sx + math.cos(a) * radius,
                y + math.sin(a) * 0.30,
                sz + math.sin(a) * radius,
            ))
        curve_mesh("Observatory_Broken_Astral_Ring", points, 0.13, bronze, coll, 16)

    # Low wall fragments and fallen lintels make the ruin feel genuinely collapsed.
    for index, (loc, scale, rot) in enumerate([
        ((sx - 5.3, platform_top + 0.42, sz - 1.5), (2.0, 0.82, 0.50), 0.12),
        ((sx + 4.8, platform_top + 0.35, sz + 1.8), (1.8, 0.70, 0.48), -0.24),
        ((sx - 1.4, ground_y + 0.60, sz - 5.5), (2.7, 0.40, 0.62), 0.45),
        ((sx + 5.4, ground_y + 0.42, sz - 3.2), (1.4, 0.55, 0.65), -0.40),
    ]):
        fragment = box(f"Observatory_Fallen_Masonry_{index:02d}", loc, scale, stone_warm, coll, 0.14)
        fragment.rotation_euler[1] = rot

    # Central relic plinth, ring engravings and a brighter floating crystal.
    core_base_y = platform_top + 0.06
    box(
        "Observatory_Core_Plinth_Lower",
        (sx, core_base_y + 0.38, sz),
        (1.95, 0.76, 1.95),
        stone_warm,
        coll,
        0.18,
    )
    box(
        "Observatory_Core_Plinth_Upper",
        (sx, core_base_y + 0.91, sz),
        (1.48, 0.34, 1.48),
        stone_light,
        coll,
        0.12,
    )
    torus("Observatory_Core_Rune_Outer", (sx, core_base_y + 1.10, sz), 1.18, 0.055, gold, coll)
    torus("Observatory_Core_Rune_Inner", (sx, core_base_y + 1.13, sz), 0.82, 0.035, bronze, coll)
    ico(
        "Observatory_Heart_Crystal",
        (sx, core_base_y + 2.35, sz),
        (0.48, 0.96, 0.43),
        crystal,
        coll,
        3,
        0.035,
    )
    for i in range(6):
        a = i * math.tau / 6
        shard = ico(
            f"Observatory_Orbit_Shard_{i:02d}",
            (sx + math.cos(a) * 1.18, core_base_y + 1.95 + 0.25 * (i % 2), sz + math.sin(a) * 1.18),
            (0.11, 0.33, 0.11),
            gold if i % 2 == 0 else crystal,
            coll,
            2,
            0.04,
        )
        shard.rotation_euler[1] = -a

    # Small rune markers around the courtyard guide the player toward the relic.
    for i in range(8):
        a = i * math.tau / 8
        x, z = sx + math.cos(a) * 2.30, sz + math.sin(a) * 2.30
        box(
            f"Observatory_Floor_Inlay_{i:02d}",
            (x, platform_top + 0.025, z),
            (0.14, 0.035, 0.70),
            bronze,
            coll,
            0.025,
        ).rotation_euler[1] = -a

    # Three warm crystal lamps give the landmark a focal point at dusk.
    for i, degrees in enumerate((40, 160, 280)):
        a = math.radians(degrees)
        x, z = sx + math.cos(a) * 4.0, sz + math.sin(a) * 4.0
        cylinder_between(
            f"Observatory_Crystal_Stand_{i}",
            (x, platform_top, z),
            (x, platform_top + 1.10, z),
            0.10, 0.045, bronze, coll, 8,
        )
        ico(
            f"Observatory_Crystal_Lamp_{i}",
            (x, platform_top + 1.28, z),
            (0.16, 0.25, 0.16),
            crystal,
            coll,
            2,
            0.03,
        )

def create_trailhead_arch_and_camp(coll, mats, scene):
    """A readable entrance, wayfinding sign, small camp and warm lantern props."""
    center_x, center_z = -4.0, -40.5
    left_x, right_x = center_x - 3.2, center_x + 3.2
    for x, label in [(left_x, "Left"), (right_x, "Right")]:
        y = height(x, center_z)
        box(f"Trailhead_Stone_Foot_{label}", (x, y + 0.42, center_z),
            (0.92, 0.84, 0.92), mats["stone_warm"], coll, 0.16)
        cylinder_between(f"Trailhead_Timber_Post_{label}",
            (x, y + 0.75, center_z), (x, y + 4.7, center_z),
            0.28, 0.20, mats["bark"], coll, 10)
        # A brass collar and carved wood rings make the posts look crafted.
        for ring_y in (1.0, 3.8):
            torus(f"Trailhead_Brass_Collar_{label}_{ring_y}",
                  (x, y + ring_y, center_z), 0.24, 0.035, mats["bronze"], coll, ground=True)
    top_y = max(height(left_x, center_z), height(right_x, center_z)) + 4.55
    box("Trailhead_Arch_Header", (center_x, top_y, center_z),
        (7.2, 0.48, 0.62), mats["bark"], coll, 0.18)
    box("Trailhead_Arch_Crest", (center_x, top_y + 0.38, center_z),
        (2.6, 0.42, 0.72), mats["stone_warm"], coll, 0.16)
    # Cloth-like banner panels use a shallow folded silhouette, not a flat UI plane.
    for side, cloth in [(-1, mats["leaf_light"]), (1, mats["wind"])]:
        x = center_x + side * 2.15
        y = top_y - 0.32
        verts = [
            (x - 0.62, y, center_z + 0.34),
            (x + 0.62, y, center_z + 0.34),
            (x + 0.54, y - 1.55, center_z + 0.32),
            (x, y - 1.88, center_z + 0.42),
            (x - 0.54, y - 1.55, center_z + 0.32),
            (x - 0.62, y, center_z - 0.34),
            (x + 0.62, y, center_z - 0.34),
            (x + 0.54, y - 1.55, center_z - 0.32),
            (x, y - 1.88, center_z - 0.42),
            (x - 0.54, y - 1.55, center_z - 0.32),
        ]
        faces = [
            (0, 1, 2, 3, 4),
            (5, 9, 8, 7, 6),
            (0, 5, 6, 1),
        ]
        mesh_object(f"Trailhead_Banner_{'West' if side < 0 else 'East'}",
                    verts, faces, [cloth], coll, smooth=True)
    # The small wayfinding board sits beside the path, outside the movement lane.
    sx, sz = 4.4, -23.5
    sy = height(sx, sz)
    cylinder_between("Trailhead_Signpost", (sx, sy, sz), (sx, sy + 2.2, sz),
                     0.10, 0.075, mats["bark"], coll, 8)
    box("Trailhead_Sign_Board", (sx + 0.70, sy + 1.72, sz),
        (1.55, 0.58, 0.18), mats["bark"], coll, 0.09)
    box("Trailhead_Sign_Inlay", (sx + 0.70, sy + 1.72, sz + 0.105),
        (1.28, 0.36, 0.035), mats["gold"], coll, 0.045)
    for side in (-1, 1):
        ico("Trailhead_Sign_Rivet",
            (sx + 0.70 + side * 0.53, sy + 1.72, sz + 0.14),
            (0.045, 0.045, 0.025), mats["bronze"], coll, 1)
    # Two lanterns at the entry, with emissive glass and a warm preview-only point light.
    for x in (left_x - 0.75, right_x + 0.75):
        y = height(x, center_z)
        cylinder_between("Lantern_Post", (x, y, center_z), (x, y + 2.1, center_z),
                         0.075, 0.06, mats["bark"], coll, 8)
        box("Lantern_Cap", (x, y + 2.15, center_z), (0.48, 0.14, 0.42),
            mats["bronze"], coll, 0.06)
        ico("Lantern_Glow", (x, y + 1.75, center_z),
            (0.16, 0.23, 0.16), mats["gold"], coll, 2, 0.04)
        light_data = bpy.data.lights.new("Trailhead_Warm_Lantern", "POINT")
        light_data.energy = 32
        light_data.color = (1.0, 0.62, 0.28)
        light_data.shadow_soft_size = 1.1
        light_obj = bpy.data.objects.new("Trailhead_Lantern_Light", light_data)
        coll.objects.link(light_obj)
        light_obj.location = (x, y + 1.8, center_z)
    # Small rest spot: a stone fire ring, three seats and stacked travel supplies.
    camp_x, camp_z = -13.5, -20.5
    camp_y = height(camp_x, camp_z)
    for i in range(9):
        a = i * math.tau / 9
        x, z = camp_x + math.cos(a) * 1.05, camp_z + math.sin(a) * 1.05
        ico("Camp_Fire_Ring_Stone", (x, height(x,z) + 0.18, z),
            (0.32, 0.20, 0.28), mats["stone_warm"], coll, 1, 0.07)
    ico("Camp_Ember_Core", (camp_x, camp_y + 0.22, camp_z),
        (0.34, 0.13, 0.34), mats["gold"], coll, 2, 0.05)
    for i in range(3):
        a = i * math.tau / 3
        x, z = camp_x + math.cos(a) * 2.2, camp_z + math.sin(a) * 2.2
        cylinder_between("Camp_Log_Seat", (x, camp_y + 0.30, z),
                         (x + 0.9 * math.cos(a + 1.2), camp_y + 0.34,
                          z + 0.9 * math.sin(a + 1.2)),
                         0.17, 0.15, mats["bark"], coll, 9)
    box("Camp_Supply_Crate", (camp_x + 1.75, camp_y + 0.52, camp_z - 0.7),
        (0.9, 0.85, 0.82), mats["path_edge"], coll, 0.10)
    box("Camp_Crate_Band", (camp_x + 1.75, camp_y + 0.55, camp_z - 0.7),
        (0.94, 0.12, 0.86), mats["bronze"], coll, 0.035)
    ico("Camp_Rucksack", (camp_x - 1.4, camp_y + 0.52, camp_z + 1.25),
        (0.42, 0.52, 0.30), mats["leaf_dark"], coll, 2, 0.07)


def create_boundary_ridges(coll, mats):
    """Continuous rolling green-and-stone ridge that hides the square tile edge."""
    count = 160
    angles = [math.tau * i / count for i in range(count)]
    rows = [[], [], []]
    verts, faces, material_ids = [], [], []

    def superellipse(angle, scale):
        c, sn = math.cos(angle), math.sin(angle)
        # A soft square footprint rather than a round arena boundary.
        return (
            43.0 * scale * math.copysign(abs(c) ** 0.78, c),
            43.0 * scale * math.copysign(abs(sn) ** 0.78, sn),
        )

    for i, angle in enumerate(angles):
        x, z = superellipse(angle, 1.0)
        wave = (
            2.35
            + 1.15 * math.sin(angle * 3.0 + 0.4)
            + 0.72 * math.sin(angle * 7.0 - 0.6)
            + 0.36 * math.sin(angle * 13.0 + 1.1)
        )
        crest_height = max(1.5, wave)
        # Inner foot, irregular crest and outer foot create a connected hillside.
        for row_index, scale, rise in [
            (0, 0.91, 0.10),
            (1, 1.00, crest_height),
            (2, 1.075, 0.18),
        ]:
            px, pz = superellipse(angle, scale)
            py = height(px, pz) + rise
            rows[row_index].append((px, py, pz))
    verts = rows[0] + rows[1] + rows[2]
    for i in range(count):
        nxt = (i + 1) % count
        a, b = i, nxt
        c, d = count + nxt, count + i
        faces.append((a, b, c, d))
        material_ids.append(0)
        a, b = count + i, count + nxt
        c, d = 2 * count + nxt, 2 * count + i
        faces.append((a, b, c, d))
        material_ids.append(1 if i % 5 == 0 else 0)
    ridge = mesh_object(
        "EMV2_Continuous_Meadow_Ridge",
        verts,
        faces,
        [mats["ground"], mats["stone"]],
        coll,
        smooth=True,
    )
    for index, poly in enumerate(ridge.data.polygons):
        poly.material_index = material_ids[index]

    # Sparse, embedded stone shoulders break the crest at selected landmarks.
    for i in range(0, count, 14):
        angle = angles[i]
        x, z = superellipse(angle, 0.985)
        y = height(x, z) + 0.55
        scale = (
            random.uniform(1.0, 1.7),
            random.uniform(0.8, 1.4),
            random.uniform(1.0, 1.8),
        )
        rock = ico(
            "Ridge_Embedded_Stone",
            (x, y, z),
            scale,
            mats["stone_warm"] if i % 2 == 0 else mats["stone"],
            coll,
            2,
            0.23,
        )
        for polygon in rock.data.polygons:
            polygon.use_smooth = False
        if i % 2 == 0:
            ico(
                "Ridge_Shrub_Crown",
                (x + 0.55, y + 0.85, z - 0.35),
                (0.85, 0.50, 0.82),
                mats["leaf_dark"],
                coll,
                2,
                0.18,
            )

def create_wind_vfx(coll,wind,ice,gold):
    objs=[]
    for idx,points in enumerate([
        [(-2.2,0.4,-0.8),(-1.0,1.1,0.1),(0.3,1.45,0.65),(1.8,0.85,0.2),(2.25,0.35,-0.35)],
        [(-1.8,1.05,0.7),(-0.7,1.8,0.9),(0.8,1.65,0.15),(1.75,1.1,-0.5)],
        [(-1.25,0.15,0.1),(-0.2,0.65,-0.7),(0.95,0.9,-0.8),(1.7,0.35,-0.2)],
    ]):
        objs.append(curve_mesh("VFX_Wind_Ribbon_%02d"%idx,points,0.045-idx*0.008,wind if idx!=1 else ice,coll,16))
    for i in range(9):
        a=i*math.tau/9
        x,z=math.cos(a)*1.2,math.sin(a)*0.7
        objs.append(ico("VFX_Wind_Leaf",(x,0.35+0.3*math.sin(a*2),z),(0.12,0.035,0.22),gold if i%3==0 else wind,coll,1))
    return objs


def create_bond_vfx(coll,gold,ice):
    objs=[]
    objs.append(torus("VFX_Bond_Outer_Sigil",(0,0.08,0),1.55,0.045,gold,coll))
    objs.append(torus("VFX_Bond_Inner_Sigil",(0,0.10,0),1.08,0.026,ice,coll))
    for i in range(8):
        a=i*math.tau/8
        x,z=math.cos(a)*1.32,math.sin(a)*1.32
        shard=ico("VFX_Bond_Rune",(x,0.16,z),(0.10,0.22,0.08),gold if i%2==0 else ice,coll,1)
        shard.rotation_euler[1]=-a
        objs.append(shard)
    for i in range(6):
        a=i*math.tau/6
        objs.append(ico("VFX_Bond_Mote",(math.cos(a)*0.7,0.45+0.22*(i%2),math.sin(a)*0.7),(0.055,0.055,0.055),ice,coll,1))
    return objs


def create_water_vfx(coll,water,foam,ice):
    objs=[]
    for i in range(4):
        radius=0.42+i*0.23
        objs.append(torus("VFX_Water_Ripple",(0,0.12+i*0.035,0),radius,0.022,water if i%2==0 else ice,coll))
    for i in range(16):
        a=i*math.tau/16
        x,z=math.cos(a)*1.15,math.sin(a)*1.15
        objs.append(ico("VFX_Water_Droplet",(x,0.35+0.28*(i%3),z),(0.045,0.10,0.045),foam,coll,1))
    return objs


def scene_lighting(scene, coll):
    world=bpy.data.worlds.new("Wildhaven_Soft_Sky")
    scene.world=world
    world.use_nodes=True
    world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.38,0.52,0.62,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.58
    data=bpy.data.lights.new("Warm_Sun","SUN")
    data.energy=2.55
    data.angle=math.radians(16)
    sun=bpy.data.objects.new("Warm_Sun",data)
    coll.objects.link(sun)
    sun.rotation_euler=(math.radians(28),math.radians(-24),math.radians(-32))
    fill_data=bpy.data.lights.new("Sky_Fill","AREA")
    fill_data.energy=1550
    fill_data.shape="DISK"
    fill_data.size=16
    fill=bpy.data.objects.new("Sky_Fill",fill_data)
    coll.objects.link(fill)
    fill.location=(4,30,-16)
    fill.rotation_euler=(math.radians(18),0,math.radians(18))
    return sun,fill


def aim(obj, target):
    # This art scene is authored Y-up. Build camera basis explicitly so the
    # Blender Z-up default cannot introduce a 90-degree roll in previews.
    forward = (Vector(target) - obj.location).normalized()
    world_up = Vector((0, 1, 0))
    right = forward.cross(world_up)
    if right.length < 1e-6:
        world_up = Vector((0, 0, 1))
        right = forward.cross(world_up)
    right.normalize()
    up = right.cross(forward).normalized()
    rotation = Matrix((right, up, -forward)).transposed().to_4x4()
    obj.rotation_euler = rotation.to_euler()


def make_camera(coll,name,loc,target,lens=48):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data)
    coll.objects.link(cam)
    cam.location=loc
    aim(cam,target)
    data.lens=lens
    return cam


def configure_render(scene,out,scale):
    engines={item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    if hasattr(scene,"eevee") and hasattr(scene.eevee,"taa_render_samples"):
        scene.eevee.taa_render_samples=48
    scene.render.resolution_x=int(1920*scale)
    scene.render.resolution_y=int(1080*scale)
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA"
    scene.render.image_settings.color_depth="8"
    scene.view_settings.view_transform="AgX"
    try:
        scene.view_settings.look="AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure=0.58
    scene.render.film_transparent=False
    scene.use_nodes=True
    nodes=scene.node_tree.nodes
    nodes.clear()
    layer=nodes.new("CompositorNodeRLayers")
    glare=nodes.new("CompositorNodeGlare")
    glare.glare_type="FOG_GLOW"
    glare.threshold=1.8
    glare.quality="MEDIUM"
    comp=nodes.new("CompositorNodeComposite")
    scene.node_tree.links.new(layer.outputs["Image"],glare.inputs["Image"])
    scene.node_tree.links.new(glare.outputs["Image"],comp.inputs["Image"])
    scene.render.filepath=str(out/"emerald_meadows_overview_v2.png")


def export_glb(path,objects):
    bpy.ops.object.select_all(action="DESELECT")
    selected=[o for o in objects if o and o.name in bpy.data.objects and o.type=="MESH"]
    if not selected:
        raise RuntimeError("No mesh objects selected for "+str(path))
    for obj in selected:
        obj.hide_set(False)
        obj.select_set(True)
    bpy.context.view_layer.objects.active=selected[0]
    options=dict(
        filepath=str(path),export_format="GLB",use_selection=True,
        export_apply=True,export_animations=False,export_yup=False,
        export_materials="EXPORT",export_cameras=False,export_lights=False,
    )
    # Vertex-color export property differs across bundled glTF exporter revisions.
    try:
        bpy.ops.export_scene.gltf(**options, export_vertex_color="ACTIVE")
    except TypeError:
        bpy.ops.export_scene.gltf(**options)
    bpy.ops.object.select_all(action="DESELECT")


def glb_summary(path):
    data=Path(path).read_bytes()
    if len(data)<20:
        raise RuntimeError("GLB too small: "+str(path))
    magic,version,total=struct.unpack_from("<4sII",data,0)
    if magic!=b"glTF" or version!=2 or total!=len(data):
        raise RuntimeError("Invalid GLB header: "+str(path))
    jlen,jtype=struct.unpack_from("<I4s",data,12)
    if jtype!=b"JSON":
        raise RuntimeError("GLB JSON chunk is missing: "+str(path))
    gltf=json.loads(data[20:20+jlen].decode("utf-8").rstrip(" \\t\\r\\n\\0"))
    return {
        "file":Path(path).name,
        "size_bytes":Path(path).stat().st_size,
        "nodes":len(gltf.get("nodes",[])),
        "meshes":len(gltf.get("meshes",[])),
        "materials":len(gltf.get("materials",[])),
        "textures":len(gltf.get("textures",[])),
        "skins":len(gltf.get("skins",[])),
        "animations":[animation.get("name","") for animation in gltf.get("animations",[])],
        "vertex_color_attributes":sum(1 for mesh in gltf.get("meshes",[]) for primitive in mesh.get("primitives",[]) if "COLOR_0" in primitive.get("attributes",{})),
        "node_names":[node.get("name","") for node in gltf.get("nodes",[])[:40]],
    }


def reset():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)


def create_explorer_character(scene):
    """Build a smooth, rigged field-explorer with three looping actions."""
    coll = collection("WILDHAVEN V2 | Rigged Field Explorer")
    materials = {
        "coat": mat("Explorer V2 Deep Teal Coat", (0.075,0.22,0.21), 0.84),
        "coat_light": mat("Explorer V2 Sage Cloth", (0.30,0.43,0.31), 0.90),
        "leather": mat("Explorer V2 Worn Leather", (0.24,0.12,0.065), 0.90),
        "leather_light": mat("Explorer V2 Leather Edge", (0.48,0.30,0.15), 0.82),
        "skin": mat("Explorer V2 Warm Skin", (0.69,0.43,0.29), 0.78),
        "hair": mat("Explorer V2 Chestnut Hair", (0.12,0.068,0.038), 0.91),
        "boot": mat("Explorer V2 Boot Leather", (0.075,0.085,0.075), 0.84),
        "brass": mat("Explorer V2 Brass", (0.72,0.49,0.22), 0.38, 0.32),
        "eye": mat("Explorer V2 Eye Ivory", (0.94,0.90,0.78), 0.35),
        "pupil": mat("Explorer V2 Eye Dark", (0.035,0.045,0.04), 0.28),
    }
    parts = []

    def finish_part(obj, bone_name):
        obj.name = "ExplorerV2_" + obj.name
        # Bake transforms so the joined body mesh shares the armature's origin.
        apply_transform(obj)
        group = obj.vertex_groups.new(name=bone_name)
        group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        parts.append(obj)
        return obj

    def sphere(name, bone, loc, scale, material, segments=28, rings=18):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=segments, ring_count=rings, radius=1, location=loc
        )
        obj = bpy.context.object
        obj.name = name
        obj.scale = scale
        obj.data.materials.append(material)
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
        return finish_part(obj, bone)

    def cylinder(name, bone, start, end, bottom_radius, top_radius, material, vertices=16):
        obj = cylinder_between(name, start, end, bottom_radius, top_radius, material, coll, vertices)
        return finish_part(obj, bone)

    # Body silhouette: wider shoulders, tapered waist and layered explorer coat.
    sphere("Coat_Torso", "Spine", (0,1.30,0), (0.43,0.52,0.29), materials["coat"], 32, 24)
    sphere("Chest_Upper_Panel", "Chest", (0,1.48,0.245), (0.29,0.29,0.075), materials["coat_light"])
    sphere("Coat_Hem", "Pelvis", (0,0.98,0), (0.47,0.29,0.32), materials["coat"], 28, 18)
    sphere("Waist_Belt", "Pelvis", (0,1.02,0.015), (0.46,0.075,0.325), materials["leather"], 28, 14)
    sphere("Belt_Buckle", "Pelvis", (0,1.02,0.337), (0.085,0.085,0.035), materials["brass"], 16, 10)
    sphere("Neck", "Neck", (0,1.76,0), (0.15,0.18,0.15), materials["skin"], 20, 14)

    # Shoulder caps and articulated arms; each part is rigidly weighted to its bone.
    for side, label in [(-1,"L"), (1,"R")]:
        x = side
        sphere("Shoulder_"+label, "Chest", (0.39*x,1.57,0), (0.20,0.20,0.21), materials["coat_light"])
        cylinder("UpperArm_"+label, "UpperArm."+label,
                 (0.42*x,1.55,0), (0.55*x,1.25,0.015), 0.13,0.17,materials["coat"],14)
        sphere("Elbow_"+label, "Forearm."+label, (0.55*x,1.23,0.015), (0.12,0.12,0.13), materials["leather_light"])
        cylinder("Forearm_"+label, "Forearm."+label,
                 (0.55*x,1.24,0.015), (0.57*x,0.99,0.055), 0.095,0.13,materials["coat_light"],14)
        sphere("Glove_"+label, "Hand."+label, (0.57*x,0.94,0.075), (0.12,0.11,0.13), materials["leather"])
        sphere("Thigh_"+label, "UpperLeg."+label, (0.22*x,0.78,0), (0.17,0.30,0.18), materials["coat"],24,16)
        cylinder("Shin_"+label, "LowerLeg."+label,
                 (0.22*x,0.67,0), (0.22*x,0.24,0.01), 0.095,0.14,materials["coat_light"],14)
        sphere("Knee_Guard_"+label, "LowerLeg."+label, (0.22*x,0.47,0.12), (0.12,0.12,0.055), materials["leather_light"],16,10)
        sphere("Boot_"+label, "Foot."+label, (0.22*x,0.13,0.12), (0.17,0.16,0.28), materials["boot"],24,16)
        sphere("Boot_Sole_"+label, "Foot."+label, (0.22*x,0.055,0.13), (0.18,0.045,0.29), materials["leather"],20,12)

    # Face, ears, nose and layered hair. The head bone supports a gentle idle glance.
    sphere("Head", "Head", (0,1.99,0.015), (0.28,0.32,0.255), materials["skin"],32,24)
    sphere("Hair_Cap", "Head", (0,2.17,-0.005), (0.29,0.19,0.27), materials["hair"],28,18)
    sphere("Hair_Fringe", "Head", (0,2.06,0.235), (0.22,0.09,0.065), materials["hair"],22,14)
    for side, label in [(-1,"L"), (1,"R")]:
        sphere("Hair_Side_"+label, "Head", (0.22*side,2.02,0.03), (0.09,0.20,0.17), materials["hair"],18,12)
        sphere("Ear_"+label, "Head", (0.275*side,1.98,0.00), (0.075,0.11,0.08), materials["skin"],16,10)
        sphere("Eye_White_"+label, "Head", (0.105*side,2.015,0.249), (0.052,0.044,0.022), materials["eye"],16,10)
        sphere("Eye_Pupil_"+label, "Head", (0.105*side,2.012,0.267), (0.022,0.030,0.012), materials["pupil"],12,8)
        sphere("Brow_"+label, "Head", (0.105*side,2.085,0.244), (0.066,0.022,0.02), materials["hair"],14,8)
    sphere("Nose", "Head", (0,1.965,0.262), (0.036,0.045,0.032), materials["skin"],14,10)

    # Signature scarf, straps and expedition pack break up the rear silhouette.
    sphere("Scarf_Wrap", "Chest", (0,1.69,0.00), (0.34,0.11,0.30), materials["brass"],24,14)
    sphere("Scarf_Tail", "Chest", (-0.27,1.42,-0.18), (0.11,0.31,0.09), materials["coat_light"],18,12)
    sphere("Pack_Body", "Chest", (0,1.39,-0.32), (0.29,0.36,0.16), materials["leather"],24,16)
    sphere("Pack_Flap", "Chest", (0,1.60,-0.45), (0.24,0.11,0.045), materials["leather_light"],20,12)
    sphere("Pack_Bedroll", "Chest", (0,1.80,-0.31), (0.28,0.075,0.10), materials["coat_light"],20,12)
    for side, label in [(-1,"L"),(1,"R")]:
        sphere("Utility_Pouch_"+label,"Pelvis",(0.36*side,0.99,0.03),(0.11,0.14,0.13),materials["leather_light"],18,12)
        cylinder("Pack_Strap_"+label,"Chest",
                 (0.30*side,1.62,0.18),(0.21*side,1.19,0.245),0.035,0.035,materials["leather_light"],8)

    # Create the armature after the body parts; all weights use named deform bones.
    bpy.ops.object.armature_add(enter_editmode=True, location=(0,0,0))
    armature = bpy.context.object
    armature.name = "Wildhaven_Explorer_V2_Rig"
    armature.data.name = "Wildhaven_Explorer_V2_Skeleton"
    edit = armature.data.edit_bones
    root_bone = edit[0]
    root_bone.name = "Root"
    root_bone.head = (0,0,0)
    root_bone.tail = (0,0.55,0)

    specs = {
        "Pelvis": ((0,0.83,0),(0,1.08,0),"Root"),
        "Spine": ((0,1.08,0),(0,1.42,0),"Pelvis"),
        "Chest": ((0,1.42,0),(0,1.69,0),"Spine"),
        "Neck": ((0,1.68,0),(0,1.84,0),"Chest"),
        "Head": ((0,1.84,0),(0,2.20,0),"Neck"),
        "UpperArm.L": ((-0.37,1.57,0),(-0.54,1.27,0),"Chest"),
        "Forearm.L": ((-0.54,1.27,0),(-0.57,0.99,0),"UpperArm.L"),
        "Hand.L": ((-0.57,0.99,0),(-0.57,0.86,0),"Forearm.L"),
        "UpperArm.R": ((0.37,1.57,0),(0.54,1.27,0),"Chest"),
        "Forearm.R": ((0.54,1.27,0),(0.57,0.99,0),"UpperArm.R"),
        "Hand.R": ((0.57,0.99,0),(0.57,0.86,0),"Forearm.R"),
        "UpperLeg.L": ((-0.20,0.94,0),(-0.22,0.50,0),"Pelvis"),
        "LowerLeg.L": ((-0.22,0.50,0),(-0.22,0.17,0),"UpperLeg.L"),
        "Foot.L": ((-0.22,0.17,0),(-0.22,0.07,0.20),"LowerLeg.L"),
        "UpperLeg.R": ((0.20,0.94,0),(0.22,0.50,0),"Pelvis"),
        "LowerLeg.R": ((0.22,0.50,0),(0.22,0.17,0),"UpperLeg.R"),
        "Foot.R": ((0.22,0.17,0),(0.22,0.07,0.20),"LowerLeg.R"),
    }
    bones = {}
    for name,(head,tail,parent_name) in specs.items():
        bone = edit.new(name)
        bone.head = head
        bone.tail = tail
        bone.parent = root_bone if parent_name=="Root" else (bones[parent_name] if parent_name in bones else edit[parent_name])
        bone.use_connect = False
        bone.use_deform = True
        bones[name] = bone
    bpy.ops.object.mode_set(mode="OBJECT")

    # Join all weighted pieces into one draw-friendly skinned mesh.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = bpy.context.object
    body.name = "Wildhaven_Explorer_V2_Body"
    body.data.name = "Wildhaven_Explorer_V2_Mesh"
    modifier = body.modifiers.new("Explorer_Deformation_Rig", "ARMATURE")
    modifier.object = armature
    body.parent = armature
    armature.show_in_front = True
    armature.data.display_type = "STICK"
    armature.animation_data_create()

    def make_action(name, frames, pose_for_frame):
        action = bpy.data.actions.new(name)
        armature.animation_data.action = action
        for frame in frames:
            scene.frame_set(frame)
            pose = pose_for_frame(frame)
            for bone_name, rotation in pose.items():
                pose_bone = armature.pose.bones[bone_name]
                pose_bone.rotation_mode = "XYZ"
                pose_bone.rotation_euler = rotation
                pose_bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)
        track = armature.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, frames[0], action)
        strip.action_frame_start = frames[0]
        strip.action_frame_end = frames[-1]
        armature.animation_data.action = None
        action.use_fake_user = True
        return action

    def idle_pose(frame):
        t = (frame-1)/23.0 * math.tau
        return {
            "Spine": (0.025*math.sin(t),0,0.018*math.sin(t*0.5)),
            "Chest": (0.012*math.sin(t+0.4),0,0),
            "Head": (0.012*math.sin(t*0.65),0.045*math.sin(t*0.5),0),
            "UpperArm.L": (0,0,-0.025),
            "UpperArm.R": (0,0,0.025),
        }

    def walk_pose(frame):
        t = (frame-1)/23.0 * math.tau
        swing = math.sin(t)*0.46
        return {
            "UpperLeg.L": (swing,0,0),
            "UpperLeg.R": (-swing,0,0),
            "LowerLeg.L": (max(0,-swing)*0.50,0,0),
            "LowerLeg.R": (max(0,swing)*0.50,0,0),
            "UpperArm.L": (-swing*0.55,0,0),
            "UpperArm.R": (swing*0.55,0,0),
            "Forearm.L": (-0.08,0,0),
            "Forearm.R": (-0.08,0,0),
            "Spine": (0.025*math.cos(t*2),0,0),
        }

    def run_pose(frame):
        t = (frame-1)/23.0 * math.tau
        swing = math.sin(t)*0.78
        return {
            "UpperLeg.L": (swing,0,0),
            "UpperLeg.R": (-swing,0,0),
            "LowerLeg.L": (max(0,-swing)*0.85,0,0),
            "LowerLeg.R": (max(0,swing)*0.85,0,0),
            "UpperArm.L": (-swing*0.78,0,0),
            "UpperArm.R": (swing*0.78,0,0),
            "Forearm.L": (-0.18,0,0),
            "Forearm.R": (-0.18,0,0),
            "Spine": (0.07+0.025*math.cos(t*2),0,0),
        }

    make_action("Explorer_Idle", (1,13,25), idle_pose)
    make_action("Explorer_Walk", (1,13,25), walk_pose)
    make_action("Explorer_Run", (1,13,25), run_pose)
    scene.frame_set(1)
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    armature.select_set(True)
    bpy.context.view_layer.objects.active = armature
    return body, armature, coll


def main():
    args=args_from_cli()
    out=Path(args.output_dir).resolve()
    out.mkdir(parents=True,exist_ok=True)
    scale=max(0.55,min(1.0,args.render_scale))
    reset()
    env=collection("WILDHAVEN V2 | Emerald Meadows Environment")
    vfx_wind=collection("WILDHAVEN V2 | Wind VFX Kit")
    vfx_bond=collection("WILDHAVEN V2 | Bond VFX Kit")
    vfx_water=collection("WILDHAVEN V2 | Water VFX Kit")
    lights=collection("WILDHAVEN V2 | Preview Lighting")

    mats={
        "ground":mat("V2 Meadow Textured Ground",(0.48,0.62,0.38),0.94),
        "path":mat("V2 Warm Sandstone Path",(0.69,0.53,0.35),0.94),
        "path_edge":mat("V2 Path Pebble Edge",(0.76,0.66,0.49),0.86),
        "bark":mat("V2 Warm Tree Bark",(0.22,0.13,0.075),0.92),
        "leaf_dark":mat("V2 Deep Canopy",(0.15,0.34,0.18),0.88),
        "leaf_mid":mat("V2 Meadow Canopy",(0.25,0.50,0.25),0.84),
        "leaf_light":mat("V2 Sunlit Canopy",(0.54,0.70,0.36),0.80),
        "grass_a":mat("V2 Grass Sage",(0.22,0.39,0.16),0.92),
        "grass_b":mat("V2 Grass Sunlit",(0.46,0.58,0.25),0.92),
        "grass_c":mat("V2 Grass Deep",(0.12,0.29,0.14),0.92),
        "flower_gold":mat("V2 Buttercup Gold",(0.96,0.68,0.23),0.62),
        "flower_lilac":mat("V2 Meadow Lilac",(0.72,0.54,0.81),0.62),
        "flower_cream":mat("V2 Meadow Cream",(0.95,0.87,0.68),0.65),
        "flower_core":mat("V2 Flower Core",(0.30,0.19,0.08),0.76),
        "stone":mat("V2 Weathered Stone",(0.39,0.42,0.38),0.94),
        "stone_warm":mat("V2 Warm Ruin Stone",(0.52,0.43,0.32),0.90),
        "stone_light":mat("V2 Sunbleached Stone",(0.66,0.60,0.47),0.88),
        "moss":mat("V2 Stone Moss",(0.18,0.34,0.19),0.94),
        "bronze":mat("V2 Aged Bronze",(0.31,0.23,0.12),0.42,0.58),
        "water":mat("V2 Whispering River",(0.045,0.40,0.48),0.20,0.12,(0.02,0.12,0.16),0.18),
        "foam":mat("V2 River Foam",(0.48,0.84,0.78),0.22,0.02,(0.12,0.30,0.28),0.38),
        "lily":mat("V2 Lily Pad",(0.12,0.35,0.23),0.78),
        "crystal":mat("V2 River Crystal",(0.12,0.65,0.70),0.19,0.22,(0.04,0.38,0.45),1.1),
        "gold":mat("V2 Warm Rune Gold",(0.92,0.58,0.20),0.25,0.12,(0.52,0.23,0.035),1.4),
        "wind":mat("V2 Wind Teal",(0.08,0.75,0.72),0.22,0.0,(0.03,0.55,0.53),1.8),
        "ice":mat("V2 Ice Cyan",(0.45,0.94,0.90),0.18,0.0,(0.20,0.70,0.66),1.6),
    }

    # Packed, seamless PBR albedo maps add tactile surface detail in Blender and GLB runtime.
    texture_specs = [
        ("meadow_surface", (0.52,0.65,0.40), 0.18, mats["ground"], False, 0.095),
        ("warm_path_surface", (0.68,0.54,0.37), 0.18, mats["path"], False, 0.08),
        ("weathered_bark", (0.25,0.145,0.085), 0.28, mats["bark"], False, 0.12),
        ("weathered_stone", (0.43,0.45,0.42), 0.24, mats["stone"], False, 0.13),
        ("deep_leaf_surface", (0.19,0.38,0.19), 0.22, mats["leaf_mid"], False, 0.07),
        ("river_surface", (0.055,0.39,0.48), 0.10, mats["water"], False, 0.03),
    ]
    texture_manifest = {}
    for index, (name, base_rgb, strength, material, mix_vertex, bump) in enumerate(texture_specs):
        image = make_tileable_texture(out, name, base_rgb, strength, 512, SEED + index)
        apply_texture(material, image, mix_vertex=mix_vertex, bump_strength=bump)
        # Related materials share the same packed image to reduce texture count.
        if name == "weathered_stone":
            for related in (mats["stone_warm"], mats["stone_light"], mats["path_edge"]):
                apply_texture(related, image, bump_strength=0.10, multiply_base=True)
        if name == "deep_leaf_surface":
            for related in (mats["leaf_dark"], mats["leaf_light"], mats["grass_a"], mats["grass_b"], mats["grass_c"], mats["moss"]):
                apply_texture(related, image, bump_strength=0.06, multiply_base=True)
        texture_manifest[name] = {"file": image.filepath_raw, "size": [512,512], "packed": bool(image.packed_file)}

    # Sculpted rolling meadow with vertex-tinted trail and river banks.
    terrain(env,mats["ground"])
    path=ribbon("EMV2_Main_Winding_Trail",PATH_SAMPLES,4.25,height,mats["path"],env,0.06,0.10)
    # Path edging stones follow the path but leave a comfortable readable corridor.
    for side in (-1,1):
        for i in range(9, len(PATH_SAMPLES)-6, 7):
            p=PATH_SAMPLES[i]
            if i==0: tangent=PATH_SAMPLES[1]-PATH_SAMPLES[0]
            else: tangent=PATH_SAMPLES[i+1]-PATH_SAMPLES[i-1]
            tangent.normalize()
            nx,nz=-tangent.y*side,tangent.x*side
            x,z=p.x+nx*2.2,p.y+nz*2.2
            y=height(x,z)+0.22
            ico("Trail_Edge_Paver",(x,y,z),(0.25,0.16,0.36),mats["path_edge"],env,1,0.06)

    water_and_bank(env,mats["water"],mats["foam"],[mats["stone"],mats["stone_light"]],mats["bark"],mats["lily"],mats["flower_gold"])
    create_bridge(env,mats["stone"],mats["stone_light"],mats["bronze"])
    create_observatory(env,mats["stone"],mats["stone_warm"],mats["stone_light"],mats["moss"],mats["bronze"],mats["crystal"],mats["gold"])
    create_trailhead_arch_and_camp(env,mats,bpy.context.scene)
    create_boundary_ridges(env,mats)

    # Varied tree clusters frame the play space; every prototype is linked as shared geometry.
    tree_prototypes=[
        create_tree_proto(env,mats["bark"],mats["leaf_dark"],mats["leaf_mid"],mats["leaf_light"],variant)
        for variant in range(3)
    ]
    tree_spots=[]
    collision_circles=[]
    attempts=0
    while len(tree_spots)<66 and attempts<4200:
        attempts+=1
        x,z=random.uniform(-42,42),random.uniform(-42,42)
        path_d=polyline_distance(x,z,PATH_POINTS)
        river_d=abs(x-river_x(z))
        shrine_d=math.hypot(x-33,z-27)
        spawn_d=math.hypot(x,z+16.0)
        if path_d<6.0 or river_d<6.5 or shrine_d<10.5 or spawn_d<9.5:
            continue
        if any(math.hypot(x-a,z-b)<3.7 for a,b,_,_ in tree_spots):
            continue
        tree_spots.append((x,z,random.uniform(0.78,1.30),random.randrange(3)))
    tree_instances=[]
    for i,(x,z,s,variant) in enumerate(tree_spots):
        prototype=tree_prototypes[variant]
        obj=prototype.copy()
        obj.data=prototype.data
        obj.name="EMV2_Tree_%02d_V%d"%(i,variant+1)
        env.objects.link(obj)
        obj.location=(x,height(x,z),z)
        obj.scale=(s,s*random.uniform(0.92,1.18),s)
        obj.rotation_euler[1]=random.uniform(-math.pi,math.pi)
        tree_instances.append(obj)
        collision_circles.append({
            "x": round(x, 3), "z": round(z, 3),
            "radius": round(0.95 * s, 3), "kind": "tree",
        })
    for prototype in tree_prototypes:
        bpy.data.objects.remove(prototype,do_unlink=True)
    join_group(tree_instances,"EMV2_Tree_Clusters")

    # Bushes, ferns, grass, flowers and fallen timber create readable foreground detail.
    for i in range(105):
        x,z=random.uniform(-42,42),random.uniform(-42,42)
        if polyline_distance(x,z,PATH_POINTS)<3.2 or abs(x-river_x(z))<5.8:
            continue
        y=height(x,z)
        group=[]
        for j in range(4):
            a=j*math.tau/4
            group.append(ico("Shrub_Leaf",(x+math.cos(a)*0.32,y+0.32,z+math.sin(a)*0.32),(0.48,0.42,0.46),mats["leaf_light"] if j%3==0 else mats["leaf_mid"],env,1,0.04))
        if i%5==0:
            group.append(ico("Shrub_Bloom",(x,y+0.74,z),(0.12,0.12,0.12),mats["flower_gold"],env,1))
        join_group(group,"EMV2_Shrub_Cluster")
    for i in range(36):
        x,z=random.uniform(-40,40),random.uniform(-40,40)
        if polyline_distance(x,z,PATH_POINTS)>4.0 and abs(x-river_x(z))>5.5:
            make_fern(env,x,z,mats["leaf_light"],mats["leaf_dark"],random.uniform(0.65,1.15))
    grass_field(env,[mats["grass_a"],mats["grass_b"],mats["grass_c"]],2100)
    for i in range(60):
        x,z=random.uniform(-39,39),random.uniform(-39,39)
        if polyline_distance(x,z,PATH_POINTS)<3.0 or abs(x-river_x(z))<4.5:
            continue
        flower_patch(env,x,z,random.choice([mats["flower_gold"],mats["flower_lilac"],mats["flower_cream"]]),mats["flower_core"],mats["bark"],random.uniform(0.65,1.2))

    # Layered and irregular rock outcrops, not repeated cubes.
    rock_collision=[]
    for i in range(110):
        x,z=random.uniform(-42,42),random.uniform(-42,42)
        river_d=abs(x-river_x(z))
        path_d=polyline_distance(x,z,PATH_POINTS)
        spawn_d=math.hypot(x,z+16.0)
        if spawn_d<9.0:
            continue
        if i<34 and river_d>6.5:
            continue
        if i>=34 and (path_d<3.0 or river_d<4.5):
            continue
        sx,sy,sz=random.uniform(0.22,0.85),random.uniform(0.18,0.68),random.uniform(0.25,0.88)
        rock_material=random.choice([mats["stone"],mats["stone_warm"],mats["stone_light"]])
        moss_material=mats["moss"] if i%3==0 else mats["stone"]
        create_rock(env,(x,height(x,z)+sy*0.48,z),(sx,sy,sz),rock_material,moss_material)
        # Secondary stones turn isolated low-poly rocks into intentional natural clusters.
        for pebble_index in range(random.randint(2,4)):
            angle=random.random()*math.tau
            distance=random.uniform(0.45,1.35)
            px=x+math.cos(angle)*distance
            pz=z+math.sin(angle)*distance
            if polyline_distance(px,pz,PATH_POINTS)<2.8:
                continue
            psx,psy,psz=sx*random.uniform(0.32,0.55),sy*random.uniform(0.30,0.55),sz*random.uniform(0.32,0.56)
            ico("Meadow_Rock_Pebble",(px,height(px,pz)+psy*0.45,pz),(psx,psy,psz),rock_material,env,1,0.10)
        rock_collision.append({
            "x": round(x, 3), "z": round(z, 3),
            "radius": round(0.9 * max(sx, sz), 3), "kind": "rock",
        })
    collision_circles.extend(rock_collision)
    # Fallen logs and small path markers add narrative scale.
    for x,z,angle in [(-13,-19,0.5),(9,11,-0.3),(-30,-5,1.0),(12,30,-0.8)]:
        y=height(x,z)
        obj=cylinder_between("Meadow_Fallen_Log",(x,y+0.28,z),(x+math.cos(angle)*3.0,y+0.36,z+math.sin(angle)*3.0),0.22,0.18,mats["bark"],env,10)
        for side in (-1,1):
            ico("Log_Cut_End",(x+math.cos(angle)*3.0+side*0.04,y+0.36,z+math.sin(angle)*3.0),(0.19,0.18,0.18),mats["path_edge"],env,1)
    for x,z in [(-14,22),(-18,34),(28,17),(36,19),(12,-31)]:
        y=height(x,z)
        box("Old_Path_Marker",(x,y+0.65,z),(0.58,1.3,0.42),mats["stone"],env,0.11)
        ico("Marker_Rune",(x,y+1.24,z),(0.11,0.15,0.11),mats["gold"],env,1)

    # Glowing crystal groves and ambient motes frame the approach without hiding play space.
    for x,z in [(17,-18),(31,3),(18,24),(-7,13),(-29,22)]:
        y=height(x,z)
        for i in range(3):
            a=i*math.tau/3
            cx=x+math.cos(a)*0.34
            cz=z+math.sin(a)*0.34
            h=random.uniform(0.42,0.96)
            cylinder_between("Meadow_Crystal",(cx,y,cz),(cx+0.08,y+h,cz),0.16,0.012,mats["crystal"],env,7)
    # Subtle ambient motes are static seed markers; runtime may animate/emit pooled particles.
    for i in range(32):
        x,z=random.uniform(-34,34),random.uniform(-34,34)
        if polyline_distance(x,z,PATH_POINTS)<4.0:
            continue
        y=height(x,z)+random.uniform(0.65,2.2)
        ico("Ambient_Light_Mote",(x,y,z),(0.028,0.028,0.028),mats["ice"] if i%4==0 else mats["gold"],env,1)

    # Merge repeated static props by visual layer to keep draw-call and node counts mobile-conscious.
    for prefix,name in [
        ("Trail_Edge_Paver","EMV2_Path_Edge_Stones"),
        ("Riverbank_Stone","EMV2_Riverbank_Stones"),
        ("Reed_Stem","EMV2_River_Reeds"),
        ("Water_Lily","EMV2_Water_Lilies"),
        ("Waterfall_","EMV2_Waterfall_And_Spray"),
        ("Shrub_Leaf","EMV2_Shrub_Clusters"),
        ("Shrub_Bloom","EMV2_Shrub_Blooms"),
        ("Fern_Cluster","EMV2_Fern_Clusters"),
        ("Flower_","EMV2_Flower_Fields"),
        ("Meadow_Rock","EMV2_Rock_Outcrops"),
        ("Rock_Moss","EMV2_Rock_Moss"),
        ("Meadow_Fallen_Log","EMV2_Fallen_Timber"),
        ("Log_Cut_End","EMV2_Log_Details"),
        ("Old_Path_Marker","EMV2_Path_Markers"),
        ("Marker_Rune","EMV2_Marker_Runes"),
        ("Meadow_Crystal","EMV2_Crystal_Groves"),
        ("Ambient_Light_Mote","EMV2_Ambient_Motes"),
        ("Trailhead_","EMV2_Trailhead_Details"),
        ("Camp_","EMV2_Camp_Details"),
        ("Lantern_","EMV2_Trailhead_Lanterns"),
        ("Ridge_","EMV2_Boundary_Ridges"),
        ("Observatory_","EMV2_Observatory_Ruins"),
        ("Bridge_","EMV2_Stone_Bridge"),
        ("River_","EMV2_River_Details"),
        ("Waterfall_","EMV2_Waterfall_Details"),
        ("Flower_Patch","EMV2_Flower_Patches"),
    ]:
        join_by_prefix(env,prefix,name)

    # Create UVs before preview rendering so the Blender previews show the same
    # packed material textures that are exported to the runtime GLB.
    env_meshes=[o for o in env.objects if o.type=="MESH"]
    unwrap_for_gltf(env_meshes)

    # Effect kits are isolated from world geometry to let gameplay activate them selectively.
    wind_objs=create_wind_vfx(vfx_wind,mats["wind"],mats["ice"],mats["gold"])
    bond_objs=create_bond_vfx(vfx_bond,mats["gold"],mats["ice"])
    water_objs=create_water_vfx(vfx_water,mats["water"],mats["foam"],mats["ice"])
    # VFX kits are source geometry, not permanent scenery. Keep them out of preview renders.
    for vfx_collection in (vfx_wind, vfx_bond, vfx_water):
        for obj in vfx_collection.objects:
            obj.hide_render = True

    scene=bpy.context.scene
    explorer_body, explorer_armature, explorer_coll = create_explorer_character(scene)
    scene_lighting(scene,lights)
    overview=make_camera(lights,"EMV2_Overview_Camera",(100,78,-95),(7,1.5,-4),42)
    gameplay=make_camera(lights,"EMV2_Gameplay_Camera",(-7,4.3,-28),(-3,1.35,-10),48)
    ruin=make_camera(lights,"EMV2_Observatory_Detail_Camera",(61,19,51),(33,4.2,27),33)
    configure_render(scene,out,scale)

    # Render three distinct useful views.
    scene.camera=overview
    scene.render.resolution_x=int(1600*scale)
    scene.render.resolution_y=int(1000*scale)
    scene.render.filepath=str(out/"emerald_meadows_overview_v2.png")
    bpy.ops.render.render(write_still=True)

    scene.camera=gameplay
    scene.render.resolution_x=int(1600*scale)
    scene.render.resolution_y=int(900*scale)
    scene.render.filepath=str(out/"emerald_meadows_gameplay_v2.png")
    bpy.ops.render.render(write_still=True)

    scene.camera=ruin
    scene.render.resolution_x=int(1440*scale)
    scene.render.resolution_y=int(900*scale)
    scene.render.filepath=str(out/"forgotten_observatory_detail_v2.png")
    bpy.ops.render.render(write_still=True)

    scene.camera=overview
    scene.render.resolution_x=int(1600*scale)
    scene.render.resolution_y=int(1000*scale)
    scene.render.filepath=str(out/"emerald_meadows_overview_v2.png")
    blend=out/"WILDHAVEN_Emerald_Meadows_Visual_V2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))

    export_glb(out/"emerald_meadows_environment_v2.glb",env_meshes)
    export_glb(out/"wind_vfx_kit_v2.glb",wind_objs)
    export_glb(out/"bond_vfx_kit_v2.glb",bond_objs)
    export_glb(out/"water_vfx_kit_v2.glb",water_objs)
    bpy.ops.object.select_all(action="DESELECT")
    explorer_body.select_set(True)
    explorer_armature.select_set(True)
    bpy.context.view_layer.objects.active = explorer_armature
    bpy.ops.export_scene.gltf(
        filepath=str(out/"wildhaven_explorer_v2.glb"),
        export_format="GLB", use_selection=True,
        export_apply=True, export_animations=True, export_nla_strips=True,
        export_skins=True, export_yup=False, export_materials="EXPORT",
        export_cameras=False, export_lights=False,
    )
    bpy.ops.object.select_all(action="DESELECT")

    files={}
    for name in ["emerald_meadows_environment_v2.glb","wind_vfx_kit_v2.glb","bond_vfx_kit_v2.glb","water_vfx_kit_v2.glb","wildhaven_explorer_v2.glb"]:
        files[name]=glb_summary(out/name)
    render_names=["emerald_meadows_overview_v2.png","emerald_meadows_gameplay_v2.png","forgotten_observatory_detail_v2.png"]
    for name in render_names:
        p=out/name
        if not p.exists() or p.stat().st_size<10000:
            raise RuntimeError("Preview render missing/too small: "+name)
    manifest={
        "project":"CREATURE CLASH: WILDHAVEN",
        "art_pass":"Emerald Meadows Visual V2",
        "status":"created",
        "seed":SEED,
        "blender_version":bpy.app.version_string,
        "world_dimensions_m":[96,96],
        "hero_character":{
            "file":"wildhaven_explorer_v2.glb",
            "animation_targets":["Explorer_Idle","Explorer_Walk","Explorer_Run"],
            "purpose":"Rigged stylized field explorer for Visual V2 preview",
        },
        "design_reference":"docs/ART_DIRECTION_V1.md",
        "collision_circles":collision_circles,
        "height_map":{
            "width":49,
            "depth":49,
            "min_x":-48.0,
            "min_z":-48.0,
            "step":2.0,
            "values":[
                [round(height(-48.0 + ix*2.0, -48.0 + iz*2.0), 4) for ix in range(49)]
                for iz in range(49)
            ],
        },
        "counts":{
            "tree_clusters":len(tree_spots),
            "tree_variants":3,
            "grass_cluster_candidates":2100,
            "shrub_clusters":105,
            "fern_clusters":36,
            "flower_patches":60,
            "rock_outcrops":110,
            "ambient_motes":32,
            "trailhead_arch":1,
            "signposts":1,
            "campfire":1,
            "boundary_ridge_points":14,
        },
        "materials":len([m for m in bpy.data.materials if m]),
        "textures":texture_manifest,
        "environment_mesh_objects":len(env_meshes),
        "files":files,
        "previews":{name:{"size_bytes":(out/name).stat().st_size} for name in render_names},
        "quality_notes":[
            "This is an art-direction and environment-detail V2, not a final full game region.",
            "The map includes rolling terrain, vertex-tinted trail, a curved river, waterfall, stone crossing, ruins, vegetation layers and isolated VFX kits.",
            "VFX GLBs contain mesh source geometry; runtime timing, pooling and gameplay activation must be implemented in Babylon.js.",
            "The environment GLB must be integrated and measured in the actual Android browser before gameplay acceptance.",
        ],
    }
    (out/"wildhaven_art_v2_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(manifest,indent=2,ensure_ascii=False))
    if not files["emerald_meadows_environment_v2.glb"]["meshes"] or len(files)<4:
        raise RuntimeError("Art V2 acceptance manifest incomplete")


if __name__=="__main__":
    main()
