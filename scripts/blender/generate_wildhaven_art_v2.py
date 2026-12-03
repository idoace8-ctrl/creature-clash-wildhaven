#!/usr/bin/env python3
"""WILDHAVEN Blender Art Pass v1: Emerald Meadows, Zephyra and VFX kit.

Run with Blender 4.x:
  blender --background --factory-startup --python scripts/blender/generate_wildhaven_art_v2.py -- --output-dir cloud_output/art-v2
This creates source .blend, optimized GLB deliverables, preview renders and a manifest.
It is a first original art pass, not a claim of final sculpt/hand-painted production art.
"""
from __future__ import annotations

import json
import math
import random
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Vector

random.seed(240612)
WORLD_COLLISION_CIRCLES = []


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--render-scale", type=float, default=1.0)
    return parser.parse_args(argv)


def new_collection(name):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def move_to_collection(obj, coll):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def make_material(name, color, roughness=0.75, metallic=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        try:
            bsdf.inputs["Emission"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        except KeyError:
            pass
    return mat


def apply_transform(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)
    return obj


def assign_material(obj, mat):
    obj.data.materials.append(mat)
    return obj


def add_ico(name, location, scale, mat, coll, subdivisions=2, bone=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    for face in obj.data.polygons:
        face.use_smooth = True
    assign_material(obj, mat)
    apply_transform(obj)
    move_to_collection(obj, coll)
    if bone:
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        obj["wildhaven_bone"] = bone
    return obj


def add_uv_sphere(name, location, scale, mat, coll, segments=24, rings=12, bone=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    for face in obj.data.polygons:
        face.use_smooth = True
    assign_material(obj, mat)
    apply_transform(obj)
    move_to_collection(obj, coll)
    if bone:
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        obj["wildhaven_bone"] = bone
    return obj


def add_cylinder_between(name, start, end, radius_bottom, radius_top, mat, coll, vertices=12, bone=None):
    a, b = Vector(start), Vector(end)
    direction = b - a
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices, radius1=radius_bottom, radius2=radius_top,
        depth=direction.length, location=(a + b) * 0.5
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    assign_material(obj, mat)
    apply_transform(obj)
    move_to_collection(obj, coll)
    if bone:
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        obj["wildhaven_bone"] = bone
    return obj


def add_box(name, location, scale, mat, coll, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    apply_transform(obj)
    if bevel:
        mod = obj.modifiers.new("Soft worn stone edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    assign_material(obj, mat)
    move_to_collection(obj, coll)
    return obj


def add_torus(name, location, major_radius, minor_radius, mat, coll, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=48, minor_segments=10,
        location=location, major_radius=major_radius, minor_radius=minor_radius
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = rotation
    assign_material(obj, mat)
    apply_transform(obj)
    move_to_collection(obj, coll)
    return obj


def add_curve(name, points, bevel, mat, coll, bone=None, resolution=12):
    curve = bpy.data.curves.new(name + "_Curve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = resolution
    curve.bevel_depth = bevel
    curve.bevel_resolution = 4
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    coll.objects.link(obj)
    assign_material(obj, mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    obj.name = name
    apply_transform(obj)
    if bone:
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        obj["wildhaven_bone"] = bone
    return obj


def add_leaf(name, base, tip, width, mat, coll, bone=None, thickness=0.13):
    base_v, tip_v = Vector(base), Vector(tip)
    axis = (tip_v - base_v).normalized()
    helper = Vector((0, 1, 0))
    if abs(axis.dot(helper)) > 0.92:
        helper = Vector((1, 0, 0))
    side = axis.cross(helper).normalized()
    normal = axis.cross(side).normalized()
    verts, faces = [], []
    rings = 9
    sides = 6
    for row in range(rings):
        t = row / (rings - 1)
        center = base_v.lerp(tip_v, t) + normal * (math.sin(math.pi * t) * width * 0.10)
        half = max(0.012, width * (math.sin(math.pi * t) ** 0.78))
        for col in range(sides):
            angle = 2 * math.pi * col / sides
            pos = center + side * (math.cos(angle) * half) + normal * (math.sin(angle) * half * thickness)
            verts.append(tuple(pos))
    for row in range(rings - 1):
        for col in range(sides):
            a = row * sides + col
            b = row * sides + (col + 1) % sides
            c = (row + 1) * sides + (col + 1) % sides
            d = (row + 1) * sides + col
            faces.append((a, d, c, b))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    if bone:
        vg = obj.vertex_groups.new(name=bone)
        vg.add(list(range(len(mesh.vertices))), 1.0, "REPLACE")
        obj["wildhaven_bone"] = bone
    return obj


def join_meshes(objects, name):
    meshes = [obj for obj in objects if obj and obj.name in bpy.data.objects and obj.type == "MESH"]
    if not meshes:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    result = bpy.context.object
    result.name = name
    result.data.name = name + "_Mesh"
    return result


def surface_height(x, z):
    h = 0.28 * math.sin(x * 0.12) * math.cos(z * 0.10)
    h += 0.22 * math.sin((x + z) * 0.19)
    h += 0.14 * math.cos(z * 0.25 - x * 0.08)
    h += 1.05 * math.exp(-(((x + 23) ** 2) / 190 + ((z - 18) ** 2) / 150))
    h += 0.72 * math.exp(-(((x - 29) ** 2) / 170 + ((z + 21) ** 2) / 210))
    river_x = 23.0 + 2.1 * math.sin(z * 0.075)
    h -= 0.46 * math.exp(-((x - river_x) ** 2) / 12.0)
    return h


def add_grid_terrain(coll, mat):
    size = 80.0
    steps = 72
    verts, faces, colors = [], [], []
    for iz in range(steps + 1):
        z = -size / 2 + size * iz / steps
        for ix in range(steps + 1):
            x = -size / 2 + size * ix / steps
            y = surface_height(x, z)
            verts.append((x, y, z))
            variation = 0.035 * math.sin(x * 1.7 + z * 0.8) * math.cos(z * 1.3)
            slope_tint = min(1.0, max(0.0, (y + 0.5) / 2.2))
            colors.append((
                min(1, max(0, 0.31 + variation + slope_tint * 0.04)),
                min(1, max(0, 0.49 + variation * 0.65 + slope_tint * 0.06)),
                min(1, max(0, 0.23 + variation * 0.35 + slope_tint * 0.025)),
                1.0,
            ))
    for iz in range(steps):
        for ix in range(steps):
            a = iz * (steps + 1) + ix
            b = a + 1
            d = a + steps + 1
            c = d + 1
            # X/Z terrain grid with Y as up: wind faces upward (+Y).
            faces.append((a, d, c, b))
    mesh = bpy.data.meshes.new("EmeraldMeadows_Terrain_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    color_attr = mesh.color_attributes.new(name="MeadowTint", type="FLOAT_COLOR", domain="POINT")
    for i, color in enumerate(colors):
        color_attr.data[i].color = color
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.update()
    obj = bpy.data.objects.new("EmeraldMeadows_Terrain", mesh)
    coll.objects.link(obj)
    return obj


def sample_polyline(points, steps_per_segment=8):
    result = []
    for i in range(len(points) - 1):
        p0 = Vector(points[max(0, i - 1)])
        p1 = Vector(points[i])
        p2 = Vector(points[i + 1])
        p3 = Vector(points[min(len(points) - 1, i + 2)])
        for j in range(steps_per_segment):
            t = j / steps_per_segment
            t2, t3 = t * t, t * t * t
            p = 0.5 * (
                (2 * p1) + (-p0 + p2) * t +
                (2*p0 - 5*p1 + 4*p2 - p3) * t2 +
                (-p0 + 3*p1 - 3*p2 + p3) * t3
            )
            result.append(p)
    result.append(Vector(points[-1]))
    return result


def make_ribbon(name, samples, width, height_fn, mat, coll, height_offset=0.04):
    verts, faces = [], []
    for index, point in enumerate(samples):
        if index == 0:
            tangent = samples[1] - samples[0]
        elif index == len(samples) - 1:
            tangent = samples[-1] - samples[-2]
        else:
            tangent = samples[index + 1] - samples[index - 1]
        tangent.normalize()
        side = Vector((-tangent.y, tangent.x))
        left = point + side * width * 0.5
        right = point - side * width * 0.5
        for p in (left, right):
            x, z = p.x, p.y
            verts.append((x, height_fn(x, z) + height_offset, z))
    for i in range(len(samples) - 1):
        a = i * 2
        faces.append((a, a + 2, a + 3, a + 1))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def make_tree_prototype(coll, bark, leaves_a, leaves_b, leaves_c):
    pieces = []
    pieces.append(add_cylinder_between("Tree_Trunk", (0, 0, 0), (0, 4.6, 0), 0.34, 0.20, bark, coll, 9))
    pieces.append(add_cylinder_between("Tree_Branch_L", (0, 2.1, 0), (-1.05, 3.55, 0.12), 0.16, 0.08, bark, coll, 7))
    pieces.append(add_cylinder_between("Tree_Branch_R", (0, 2.7, 0), (1.0, 3.9, -0.1), 0.15, 0.07, bark, coll, 7))
    clusters = [
        ((0, 4.4, 0), (1.35, 1.1, 1.18), leaves_a),
        ((-0.95, 3.75, 0.05), (1.18, 0.88, 1.05), leaves_b),
        ((0.98, 4.0, -0.12), (1.08, 0.9, 1.0), leaves_c),
        ((0.1, 5.25, -0.05), (1.05, 0.95, 1.02), leaves_b),
        ((0, 3.55, 0.62), (0.92, 0.75, 0.92), leaves_a),
    ]
    for i, (loc, scale, mat) in enumerate(clusters):
        pieces.append(add_ico("Tree_Canopy_%02d" % i, loc, scale, mat, coll, 2))
    tree = join_meshes(pieces, "Tree_Prototype")
    return tree


def make_shrub_prototype(coll, leaf_a, leaf_b, bark):
    pieces = []
    for i, (loc, scale, mat) in enumerate([
        ((0, 0.42, 0), (0.62, 0.54, 0.55), leaf_a),
        ((0.46, 0.34, 0.1), (0.47, 0.42, 0.47), leaf_b),
        ((-0.4, 0.32, -0.12), (0.48, 0.39, 0.5), leaf_a),
    ]):
        pieces.append(add_ico("Shrub_Leaf_%02d" % i, loc, scale, mat, coll, 1))
    pieces.append(add_cylinder_between("Shrub_Twig", (0, 0, 0), (0.1, 0.55, 0.05), 0.08, 0.035, bark, coll, 6))
    return join_meshes(pieces, "Shrub_Prototype")


def scatter_grass(coll, materials, count=820):
    # One simple, double-sided triangle per blade avoids the invalid duplicate-face
    # index stream produced by the previous material-per-face implementation.
    verts, faces = [], []
    for _ in range(count):
        x = random.uniform(-37, 37)
        z = random.uniform(-37, 37)
        river_x = 23.0 + 2.1 * math.sin(z * 0.075)
        if abs(x - river_x) < 3.2:
            continue
        y = surface_height(x, z) + 0.025
        clump = random.uniform(0.22, 0.48)
        for _blade in range(random.randint(3, 5)):
            angle = random.random() * math.tau
            dx, dz = math.cos(angle), math.sin(angle)
            width = random.uniform(0.035, 0.075) * clump
            length = random.uniform(0.28, 0.62) * clump * 2.1
            lean = random.uniform(0.05, 0.28)
            base = Vector((x + random.uniform(-0.16, 0.16), y, z + random.uniform(-0.16, 0.16)))
            tip = base + Vector((dx * lean, length, dz * lean))
            side = Vector((-dz, 0, dx)) * width
            start = len(verts)
            verts.extend([
                tuple(base - side),
                tuple(base + side),
                tuple(tip + Vector((0, length * 0.13, 0))),
            ])
            faces.append((start, start + 1, start + 2))
    mesh = bpy.data.meshes.new("Meadow_Grass_Cluster_Mesh")
    mesh.from_pydata(verts, [], faces)
    grass_material = materials[0]
    grass_material.use_backface_culling = False
    mesh.materials.append(grass_material)
    mesh.validate(verbose=True, clean_customdata=True)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new("Meadow_Grass_Clusters", mesh)
    coll.objects.link(obj)
    return obj


def add_visual_upgrade(coll, mats):
    """Art V2: layered meadow dressing, readable landmarks and distant framing."""
    extra = []
    # Distant sculpted ridge silhouettes around the playable 80m clearing.
    ridge = []
    for i in range(22):
        a = math.tau * i / 22
        radius = random.uniform(45.0, 52.0)
        x, z = math.cos(a) * radius, math.sin(a) * radius
        y = surface_height(max(-39, min(39, x * 0.72)), max(-39, min(39, z * 0.72)))
        height = random.uniform(5.5, 12.0)
        rock = add_ico("Distant_Ridge_Rock_%02d" % i, (x, y + height * 0.42, z),
                       (random.uniform(4.0, 7.0), height, random.uniform(3.0, 6.0)),
                       random.choice([mats["stone"], mats["stone_moss"], mats["stone_warm"]]), coll, 2)
        rock.rotation_euler[1] = a + random.uniform(-0.3, 0.3)
        ridge.append(rock)
    extra.extend(ridge)

    # Fern rosettes: long layered leaves make the river bank read as a distinct biome.
    fern_parts = []
    for i in range(46):
        z = random.uniform(-34, 34)
        river_x = 23.0 + 2.1 * math.sin(z * 0.075)
        side = random.choice([-1, 1])
        x = river_x + side * random.uniform(3.0, 6.5)
        base = surface_height(x, z)
        for leaf in range(7):
            angle = leaf * math.tau / 7 + random.uniform(-0.18, 0.18)
            reach = random.uniform(0.55, 1.05)
            tip = (x + math.cos(angle) * reach, base + random.uniform(0.35, 0.72),
                   z + math.sin(angle) * reach)
            fern_parts.append(add_leaf("Riverbank_Fern_Frond", (x, base + 0.08, z), tip,
                                       random.uniform(0.12, 0.20),
                                       random.choice([mats["leaf_dark"], mats["leaf_mid"]]), coll,
                                       None, 0.18))
    fern_group = join_meshes(fern_parts, "Riverbank_Fern_Rosettes")
    if fern_group: extra.append(fern_group)

    # Mushroom families in shaded pockets, with distinct stems and warm caps.
    mushroom_parts = []
    for i in range(34):
        x, z = random.uniform(-34, 34), random.uniform(-34, 34)
        if abs(x - (23.0 + 2.1 * math.sin(z * 0.075))) < 5.0: continue
        if math.hypot(x, z + 2.0) < 8.0: continue
        y = surface_height(x, z)
        h = random.uniform(0.28, 0.62)
        mushroom_parts.append(add_cylinder_between("Meadow_Mushroom_Stem", (x, y, z),
            (x, y + h, z), 0.075, 0.055, mats["flower_cream"], coll, 8))
        cap_mat = random.choice([mats["flower_lilac"], mats["flower_gold"], mats["flower_cream"]])
        mushroom_parts.append(add_uv_sphere("Meadow_Mushroom_Cap", (x, y + h, z),
            (random.uniform(0.18,0.27), 0.13, random.uniform(0.18,0.27)), cap_mat, coll, 16, 8))
    mushroom_group = join_meshes(mushroom_parts, "Meadow_Mushroom_Families")
    if mushroom_group: extra.append(mushroom_group)

    # A few fallen trunks and broken branches give the meadow a lived-in scale.
    log_parts = []
    for i, (x, z, angle) in enumerate([(-27,-8,0.7), (12,28,-0.4), (-31,20,1.1), (4,-31,0.2), (31,-16,0.9)]):
        y = surface_height(x, z)
        end = (x + math.cos(angle)*3.2, y + 0.28, z + math.sin(angle)*3.2)
        log_parts.append(add_cylinder_between("Fallen_Oak_Trunk_%02d" % i, (x,y+0.28,z), end,
                         0.28, 0.21, mats["bark"], coll, 10))
        for j in range(3):
            bx = x + math.cos(angle)*(0.7+j*0.8)
            bz = z + math.sin(angle)*(0.7+j*0.8)
            log_parts.append(add_cylinder_between("Fallen_Branch", (bx,y+0.28,bz),
                (bx+0.6,y+0.48,bz+0.35), 0.09, 0.025, mats["bark"], coll, 7))
    log_group = join_meshes(log_parts, "Fallen_Oak_Trunks")
    if log_group: extra.append(log_group)

    # Warm trail lanterns and stone cairns provide repeated navigation language.
    landmark_parts = []
    for i, (x,z) in enumerate([(-5,-27),(-2,-12),(-7,4),(-14,19)]):
        y = surface_height(x,z)
        landmark_parts.append(add_cylinder_between("Trail_Lantern_Post", (x,y,z),(x,y+2.0,z),
                         0.13,0.10,mats["bark"],coll,8))
        landmark_parts.append(add_ico("Trail_Lantern_Glow",(x,y+2.05,z),(0.22,0.28,0.22),
                         mats["gold_emissive"],coll,2))
        for side in [-1,1]:
            landmark_parts.append(add_cylinder_between("Cairn_Stone",(x+side*0.38,y+0.22,z+0.28),
                         (x+side*0.38,y+0.48,z+0.28),0.22,0.18,mats["stone_moss"],coll,7))
    landmark_group = join_meshes(landmark_parts, "Trail_Lanterns_And_Cairns")
    if landmark_group: extra.append(landmark_group)

    # Crystal clusters become a small visual destination rather than isolated spikes.
    grove_parts = []
    for i, (x,z) in enumerate([(17,-15),(28,7),(18,22),(-8,13),(-19,25)]):
        y = surface_height(x,z)
        for j in range(5):
            a = j * math.tau / 5
            h = random.uniform(0.45,1.35)
            grove_parts.append(add_cylinder_between("Grove_Crystal",(x+math.cos(a)*0.65,y,z+math.sin(a)*0.65),
                (x+math.cos(a)*0.65,y+h,z+math.sin(a)*0.65),0.16,0.012,mats["crystal"],coll,6))
    grove = join_meshes(grove_parts, "Luminous_Crystal_Groves")
    if grove: extra.append(grove)
    return extra


def add_zephyra_art_details(parts, mats, coll):
    """Small silhouette and face accents, all weighted to the existing deform rig."""
    # Layered cheek ruffs, brow tufts and shoulder mantle improve face readability.
    for side in (-1, 1):
        parts.append(add_leaf("Zephyra_Cheek_Ruff", (side*0.34,1.20,1.20),
            (side*0.55,1.36,1.08),0.17,mats["fur_warm"],coll,"head",0.18))
        parts.append(add_leaf("Zephyra_Brow_Feather", (side*0.18,1.62,1.38),
            (side*0.31,1.75,1.52),0.09,mats["fur_cream"],coll,"head",0.12))
        parts.append(add_leaf("Zephyra_Shoulder_Mantle", (side*0.30,1.12,0.34),
            (side*0.58,1.02,0.08),0.16,mats["fur_warm"],coll,"spine",0.16))
    # Toe caps and small ice-blue markings make paws and legs legible at game distance.
    for side in (-1,1):
        for z in (0.56,-0.68):
            for toe in (-1,0,1):
                parts.append(add_ico("Zephyra_Paw_Toe_Mark",(side*0.44+toe*0.09,0.17,z+0.22),
                    (0.045,0.035,0.10),mats["ice"],coll,1,
                    "front_left" if z>0 and side<0 else "front_right" if z>0 else "hind_left" if side<0 else "hind_right"))
    # Decorative feather-like tail vanes follow each tail bone.
    for side, bone in [(-1,"tail_left"),(0,"tail_center"),(1,"tail_right")]:
        x = side*0.72
        parts.append(add_leaf("Zephyra_Tail_Vane",(x,1.28,-1.55),
            (x*1.28,1.62,-2.02),0.20,mats["ice"],coll,bone,0.14))


def add_vfx_art_details(objects, mats, coll):
    # Three extra orbiting motes and a ground rune make the bond effect legible.
    for i in range(16):
        a = math.tau*i/16
        x,z = math.cos(a)*1.12,math.sin(a)*1.12
        objects.append(add_ico("VFX_Bond_Orbit_Mote",(x,0.32+0.12*math.sin(a*2),z),
            (0.035,0.035,0.035),mats["ice_emissive"],coll,1))
    objects.append(add_torus("VFX_Wind_Ground_Rune",(0,0.04,0),1.18,0.018,
        mats["wind_emissive"],coll,(math.pi/2,0,0)))
    return objects


def create_environment(coll, mats):
    objects = []
    WORLD_COLLISION_CIRCLES.clear()
    objects.append(add_grid_terrain(coll, mats["grass_ground"]))

    path_points = [(-2.5, -40), (-2.8, -30), (-0.5, -21), (-4.0, -13),
                   (-6.0, -4), (-4.5, 5), (-10.0, 15), (-20.0, 27)]
    path_samples = sample_polyline(path_points, 10)
    objects.append(make_ribbon("Meadow_Main_Path", path_samples, 3.4, surface_height, mats["path"], coll, 0.055))

    river_samples = []
    for i in range(121):
        z = -40 + i * (80 / 120)
        x = 23.0 + 2.1 * math.sin(z * 0.075) + 0.55 * math.sin(z * 0.21)
        river_samples.append(Vector((x, z)))
    # Keep the water surface above the rolling terrain so it is visible from the game camera.
    objects.append(make_ribbon("Whispering_River_Entry", river_samples, 4.15, surface_height, mats["water"], coll, 0.075))

    # River glints are narrow, shallow strips rather than expensive animated refraction.
    glint_samples = []
    for i in range(24):
        z = -32 + i * 2.7
        x = 23.0 + 2.1 * math.sin(z * 0.075)
        glint_samples.extend([
            (x - 0.65, surface_height(x - 0.65, z) + 0.105, z),
            (x + 0.65, surface_height(x + 0.65, z) + 0.105, z + 0.35),
        ])
    glint_obj = add_curve("River_Light_Ripples", glint_samples[::2], 0.025, mats["water_glint"], coll)
    objects.append(glint_obj)

    # Trees: deterministic clusters frame the path and keep the centre playable.
    tree_proto = make_tree_prototype(coll, mats["bark"], mats["leaf_mid"], mats["leaf_light"], mats["leaf_dark"])
    tree_spots = []
    attempts = 0
    while len(tree_spots) < 26 and attempts < 600:
        attempts += 1
        x, z = random.uniform(-35, 35), random.uniform(-34, 35)
        river_x = 23.0 + 2.1 * math.sin(z * 0.075)
        path_distance = min(math.hypot(x - px, z - pz) for px, pz in path_points)
        shrine_distance = math.hypot(x + 21, z - 22)
        spawn_distance = math.hypot(x, z + 2.0)
        if (
            path_distance < 5.8
            or abs(x - river_x) < 6.2
            or shrine_distance < 9
            or spawn_distance < 9.0
        ):
            continue
        if any(math.hypot(x - ox, z - oz) < 5.0 for ox, oz, _ in tree_spots):
            continue
        tree_spots.append((x, z, random.uniform(0.78, 1.22)))
    for i, (x, z, scale) in enumerate(tree_spots):
        WORLD_COLLISION_CIRCLES.append({
            "x": round(x, 3), "z": round(z, 3),
            "radius": round(0.72 * scale, 3), "kind": "tree",
        })
        y = surface_height(x, z)
        obj = tree_proto.copy()
        obj.data = tree_proto.data
        obj.name = "Meadow_Tree_%02d" % i
        coll.objects.link(obj)
        obj.location = (x, y, z)
        obj.scale = (scale, scale * random.uniform(0.92, 1.13), scale)
        obj.rotation_euler[1] = random.uniform(-math.pi, math.pi)
        objects.append(obj)
    bpy.data.objects.remove(tree_proto, do_unlink=True)

    shrub_proto = make_shrub_prototype(coll, mats["leaf_light"], mats["leaf_mid"], mats["bark"])
    for i in range(78):
        x, z = random.uniform(-37, 37), random.uniform(-37, 37)
        river_x = 23.0 + 2.1 * math.sin(z * 0.075)
        path_distance = min(math.hypot(x - px, z - pz) for px, pz in path_points)
        spawn_distance = math.hypot(x, z + 2.0)
        if abs(x - river_x) < 3.5 or path_distance < 2.6 or spawn_distance < 6.5:
            continue
        obj = shrub_proto.copy()
        obj.data = shrub_proto.data
        obj.name = "Meadow_Shrub_%03d" % i
        coll.objects.link(obj)
        obj.location = (x, surface_height(x, z), z)
        s = random.uniform(0.65, 1.35)
        obj.scale = (s, s * random.uniform(0.8, 1.1), s)
        obj.rotation_euler[1] = random.uniform(-math.pi, math.pi)
        objects.append(obj)
    bpy.data.objects.remove(shrub_proto, do_unlink=True)

    # Grass and small flowering patches.
    objects.append(scatter_grass(coll, [mats["grass_a"], mats["grass_b"], mats["grass_c"]], 820))
    flower_objects = []
    for i in range(54):
        x, z = random.uniform(-34, 34), random.uniform(-34, 34)
        if abs(x - (23 + 2 * math.sin(z * 0.075))) < 4:
            continue
        y = surface_height(x, z)
        stem_top = y + random.uniform(0.22, 0.42)
        flower_objects.append(add_cylinder_between("Wildflower_Stem", (x, y, z), (x, stem_top, z), 0.018, 0.012, mats["bark"], coll, 5))
        petal_mat = random.choice([mats["flower_gold"], mats["flower_cream"], mats["flower_lilac"]])
        for p in range(5):
            a = p * math.tau / 5
            flower_objects.append(add_ico(
                "Wildflower_Petal", (x + math.cos(a)*0.085, stem_top, z + math.sin(a)*0.085),
                (0.105, 0.045, 0.07), petal_mat, coll, 1
            ))
        flower_objects.append(add_ico("Wildflower_Core", (x, stem_top + 0.015, z), (0.045, 0.045, 0.045), mats["flower_core"], coll, 1))
    flower_group = join_meshes(flower_objects, "Wildflower_Patches")
    if flower_group:
        objects.append(flower_group)

    # Stone clusters and a readable ancient observatory marker.
    rock_objects = []
    for i in range(84):
        x, z = random.uniform(-37, 37), random.uniform(-37, 37)
        river_x = 23.0 + 2.1 * math.sin(z * 0.075)
        if math.hypot(x, z + 2.0) < 6.5:
            continue
        if abs(x - river_x) > 5.3 and random.random() > 0.25:
            if min(math.hypot(x - px, z - pz) for px, pz in path_points) > 2.2:
                continue
        y = surface_height(x, z)
        rock_sx = random.uniform(0.22, 0.8)
        rock_sy = random.uniform(0.18, 0.52)
        rock_sz = random.uniform(0.24, 0.7)
        obj = add_ico("Meadow_River_Stone_%03d" % i, (x, y + 0.18, z),
                      (rock_sx, rock_sy, rock_sz),
                      random.choice([mats["stone"], mats["stone_warm"], mats["stone_moss"]]), coll, 1)
        WORLD_COLLISION_CIRCLES.append({
            "x": round(x, 3), "z": round(z, 3),
            "radius": round(0.78 * max(rock_sx, rock_sz), 3), "kind": "rock",
        })
        obj.rotation_euler = (random.uniform(-0.3, 0.3), random.random()*math.tau, random.uniform(-0.25, 0.25))
        apply_transform(obj)
        rock_objects.append(obj)
    rock_group = join_meshes(rock_objects, "Meadow_River_And_Path_Stones")
    if rock_group:
        objects.append(rock_group)

    # Small crystal accents beside the river and at the old path marker.
    crystal_objects = []
    for idx, (x, z) in enumerate([(18.2, -13), (27.3, 4), (19.7, 19), (-7.8, 12), (-18.5, 24)]):
        base = surface_height(x, z)
        for j in range(3):
            h = random.uniform(0.45, 1.05)
            crystal_objects.append(add_cylinder_between(
                "Meadow_Crystal", (x + (j-1)*0.22, base, z + (j%2)*0.18),
                (x + (j-1)*0.28, base + h, z + (j%2)*0.18),
                0.17, 0.015, mats["crystal"], coll, 6
            ))
    crystal_group = join_meshes(crystal_objects, "Meadow_Crystal_Clusters")
    if crystal_group:
        objects.append(crystal_group)

    # Forgotten Observatory foreshadowing: worn circular dais, pillars and broken arc.
    shrine = []
    sx, sz = -21.0, 22.0
    sy = surface_height(sx, sz)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=6.4, depth=0.46, location=(sx, sy + 0.23, sz))
    dais = bpy.context.object
    dais.name = "Observatory_Dais"
    dais.rotation_euler[0] = math.pi / 2
    assign_material(dais, mats["stone_warm"])
    move_to_collection(dais, coll)
    bevel = dais.modifiers.new("Worn Dais Edge", "BEVEL")
    bevel.width = 0.16
    bevel.segments = 3
    bpy.context.view_layer.objects.active = dais
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    shrine.append(dais)
    for i in range(8):
        angle = i * math.tau / 8
        px, pz = sx + math.cos(angle)*4.75, sz + math.sin(angle)*4.75
        ph = random.uniform(2.0, 3.25)
        shrine.append(add_cylinder_between(
            "Observatory_Pillar_%02d" % i, (px, sy + 0.45, pz), (px, sy + 0.45 + ph, pz),
            0.38, 0.31, mats["stone"], coll, 8
        ))
        shrine.append(add_ico("Pillar_Cap", (px, sy + 0.45 + ph, pz), (0.48, 0.20, 0.48), mats["stone_moss"], coll, 1))
    # Broken astronomical ring: two separated arcs leave an intentional gap.
    for side in (-1, 1):
        arc_points = []
        for step in range(13):
            ang = math.radians(28 + step * 9) if side > 0 else math.radians(154 + step * 9)
            arc_points.append((sx + math.cos(ang)*3.2, sy + 3.5 + math.sin(ang)*3.2, sz + math.sin(ang)*0.4))
        shrine.append(add_curve("Observatory_Broken_Astral_Ring", arc_points, 0.18, mats["bronze"], coll))
    shrine.append(add_ico("Observatory_Center_Crystal", (sx, sy + 1.6, sz), (0.42, 0.95, 0.42), mats["crystal"], coll, 2))
    shrine_group = join_meshes(shrine, "Forgotten_Observatory_Foreshadow")
    if shrine_group:
        objects.append(shrine_group)

    # Low environmental story props: old marker stones and fallen fragments.
    marker_objects = []
    for i, (x, z) in enumerate([(-12, 29), (-15, 32), (-25, 13), (12, 27)]):
        y = surface_height(x, z)
        marker_objects.append(add_box("Old_Marker_Stone", (x, y + 0.65, z), (0.7, 1.3, 0.38), mats["stone_moss"], coll, 0.10))
        marker_objects.append(add_ico("Marker_Glint", (x, y + 1.25, z), (0.14, 0.16, 0.14), mats["gold_emissive"], coll, 1))
    marker_group = join_meshes(marker_objects, "Old_Meadow_Markers")
    if marker_group:
        objects.append(marker_group)

    return objects


def create_armature(coll):
    data = bpy.data.armatures.new("Zephyra_Armature")
    arm = bpy.data.objects.new("Zephyra_Rig", data)
    coll.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = {
        "root": ((0, 0.05, 0), (0, 0.48, 0), None),
        "spine": ((0, 0.76, -0.82), (0, 1.06, 0.40), "root"),
        "neck": ((0, 1.03, 0.35), (0, 1.23, 0.87), "spine"),
        "head": ((0, 1.20, 0.78), (0, 1.40, 1.46), "neck"),
        "front_left": ((-0.42, 0.79, 0.48), (-0.47, 0.17, 0.54), "spine"),
        "front_right": ((0.42, 0.79, 0.48), (0.47, 0.17, 0.54), "spine"),
        "hind_left": ((-0.42, 0.77, -0.76), (-0.45, 0.15, -0.80), "spine"),
        "hind_right": ((0.42, 0.77, -0.76), (0.45, 0.15, -0.80), "spine"),
        "tail_center": ((0, 0.98, -0.95), (0, 1.35, -2.05), "spine"),
        "tail_left": ((-0.22, 0.98, -0.88), (-0.88, 1.22, -1.85), "spine"),
        "tail_right": ((0.22, 0.98, -0.88), (0.88, 1.22, -1.85), "spine"),
        "ear_left": ((-0.25, 1.56, 1.02), (-0.42, 2.10, 1.24), "head"),
        "ear_right": ((0.25, 1.56, 1.02), (0.42, 2.10, 1.24), "head"),
        "glider_left": ((-0.40, 1.32, 0.22), (-1.18, 1.20, -0.20), "spine"),
        "glider_right": ((0.40, 1.32, 0.22), (1.18, 1.20, -0.20), "spine"),
    }
    edit_bones = {}
    for name, (head, tail, parent) in bones.items():
        bone = data.edit_bones.new(name)
        bone.head = head
        bone.tail = tail
        bone.use_deform = name != "root"
        edit_bones[name] = bone
    for name, (_, _, parent) in bones.items():
        if parent:
            edit_bones[name].parent = edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    return arm


def create_zephyra(coll, mats):
    parts = []
    arm = create_armature(coll)

    # Main body mass, chest and haunches.
    parts.append(add_ico("Zephyra_Torso", (0, 0.99, -0.18), (0.57, 0.47, 1.13), mats["fur"], coll, 3, "spine"))
    parts.append(add_ico("Zephyra_Rump", (0, 0.96, -0.84), (0.58, 0.49, 0.59), mats["fur_warm"], coll, 2, "spine"))
    parts.append(add_ico("Zephyra_Chest", (0, 1.00, 0.54), (0.51, 0.50, 0.56), mats["fur"], coll, 3, "spine"))
    parts.append(add_ico("Zephyra_Chest_Bib", (0, 0.93, 0.83), (0.35, 0.38, 0.18), mats["ice"], coll, 2, "neck"))
    parts.append(add_ico("Zephyra_Neck", (0, 1.20, 0.79), (0.39, 0.42, 0.48), mats["fur"], coll, 2, "neck"))

    # Fox/lynx head, cheeks and muzzle.
    parts.append(add_ico("Zephyra_Head", (0, 1.39, 1.18), (0.48, 0.40, 0.48), mats["fur"], coll, 3, "head"))
    parts.append(add_ico("Zephyra_Muzzle", (0, 1.21, 1.54), (0.29, 0.22, 0.39), mats["fur_cream"], coll, 2, "head"))
    parts.append(add_ico("Zephyra_Nose", (0, 1.27, 1.88), (0.13, 0.10, 0.12), mats["indigo"], coll, 2, "head"))
    parts.append(add_ico("Zephyra_Jaw", (0, 1.08, 1.53), (0.22, 0.10, 0.25), mats["fur_warm"], coll, 2, "head"))
    for side in (-1, 1):
        parts.append(add_ico("Zephyra_Cheek_Patch", (side*0.34, 1.27, 1.43), (0.16, 0.15, 0.24), mats["indigo"], coll, 2, "head"))
        parts.append(add_ico("Zephyra_Eye_Socket", (side*0.34, 1.45, 1.40), (0.145, 0.13, 0.10), mats["indigo"], coll, 2, "head"))
        parts.append(add_ico("Zephyra_Eye", (side*0.35, 1.46, 1.475), (0.088, 0.088, 0.07), mats["eye_teal"], coll, 2, "head"))
        parts.append(add_ico("Zephyra_Pupil", (side*0.35, 1.46, 1.53), (0.035, 0.052, 0.025), mats["indigo"], coll, 1, "head"))
        parts.append(add_ico("Zephyra_Eye_Glint", (side*0.32, 1.49, 1.55), (0.022, 0.022, 0.016), mats["white_glint"], coll, 1, "head"))
        parts.append(add_curve("Zephyra_Cheek_Mark", [
            (side*0.36, 1.27, 1.56), (side*0.44, 1.31, 1.48), (side*0.48, 1.34, 1.39)
        ], 0.035, mats["ice"], coll, "head", 8))
        parts.append(add_leaf("Zephyra_Ear", (side*0.25, 1.60, 1.08), (side*0.43, 2.16, 1.31),
                              0.20, mats["fur_warm"], coll, "ear_left" if side < 0 else "ear_right", 0.20))
        parts.append(add_leaf("Zephyra_Ear_Inner", (side*0.28, 1.65, 1.12), (side*0.405, 2.06, 1.29),
                              0.105, mats["ear_inner"], coll, "ear_left" if side < 0 else "ear_right", 0.15))

    # Forehead wind crystal and eyebrow tufts.
    parts.append(add_ico("Zephyra_Forehead_Crystal", (0, 1.71, 1.30), (0.15, 0.23, 0.12), mats["crystal_char"], coll, 2, "head"))
    parts.append(add_leaf("Zephyra_Brow_Tuft", (-0.12, 1.63, 1.35), (-0.27, 1.78, 1.42), 0.10, mats["fur_warm"], coll, "head"))
    parts.append(add_leaf("Zephyra_Brow_Tuft", (0.12, 1.63, 1.35), (0.27, 1.78, 1.42), 0.10, mats["fur_warm"], coll, "head"))

    # Four articulated legs and distinct paws.
    leg_defs = [
        ("front_left", -0.43, 0.48, 0.77),
        ("front_right", 0.43, 0.48, 0.77),
        ("hind_left", -0.43, -0.80, 0.75),
        ("hind_right", 0.43, -0.80, 0.75),
    ]
    for name, x, z, shoulder_y in leg_defs:
        knee_y = 0.40
        foot_y = 0.13
        parts.append(add_cylinder_between("Zephyra_" + name + "_Upper", (x*0.88, shoulder_y, z), (x, knee_y, z+0.04),
                                          0.19 if "front" in name else 0.21, 0.135, mats["fur"], coll, 12, name))
        parts.append(add_cylinder_between("Zephyra_" + name + "_Lower", (x, knee_y, z+0.04), (x*1.03, foot_y+0.08, z+0.12),
                                          0.13, 0.105, mats["fur_warm"], coll, 12, name))
        parts.append(add_ico("Zephyra_" + name + "_Paw", (x*1.03, foot_y, z+0.20), (0.22, 0.13, 0.28), mats["fur_cream"], coll, 2, name))
        for claw in (-1, 0, 1):
            parts.append(add_cylinder_between("Zephyra_Claw", (x*1.03 + claw*0.10, 0.11, z+0.39),
                                              (x*1.03 + claw*0.10, 0.045, z+0.48),
                                              0.045, 0.008, mats["claw"], coll, 7, name))

    # Three separate, readable wind tails.
    parts.append(add_curve("Zephyra_Tail_Center", [
        (0, 1.00, -1.05), (0, 1.12, -1.48), (0, 1.46, -1.92), (0, 1.66, -2.34)
    ], 0.19, mats["tail_teal"], coll, "tail_center", 16))
    parts.append(add_curve("Zephyra_Tail_Left", [
        (-0.28, 0.98, -1.04), (-0.56, 1.10, -1.42), (-0.92, 1.30, -1.80), (-1.12, 1.52, -2.10)
    ], 0.16, mats["tail_cyan"], coll, "tail_left", 16))
    parts.append(add_curve("Zephyra_Tail_Right", [
        (0.28, 0.98, -1.04), (0.56, 1.10, -1.42), (0.92, 1.30, -1.80), (1.12, 1.52, -2.10)
    ], 0.16, mats["tail_teal"], coll, "tail_right", 16))
    parts.append(add_ico("Zephyra_Tail_Gold_Tip", (0, 1.66, -2.34), (0.12, 0.12, 0.17), mats["gold"], coll, 2, "tail_center"))
    for side in (-1, 1):
        parts.append(add_ico("Zephyra_Tail_Tip", (side*1.12, 1.52, -2.10), (0.10, 0.12, 0.15), mats["gold"], coll, 2,
                              "tail_left" if side < 0 else "tail_right"))

    # Shoulder glider fins, plus fine wind-rib accents.
    parts.append(add_leaf("Zephyra_Glider_Left", (-0.43, 1.37, 0.30), (-1.25, 1.22, -0.24), 0.34, mats["tail_teal"], coll, "glider_left", 0.14))
    parts.append(add_leaf("Zephyra_Glider_Right", (0.43, 1.37, 0.30), (1.25, 1.22, -0.24), 0.34, mats["tail_cyan"], coll, "glider_right", 0.14))
    for side in (-1, 1):
        parts.append(add_curve("Zephyra_Glider_Rib", [
            (side*0.48, 1.38, 0.28), (side*0.82, 1.32, 0.02), (side*1.18, 1.23, -0.20)
        ], 0.025, mats["ice"], coll, "glider_left" if side < 0 else "glider_right", 8))

    # Neck/haunch tufts give the silhouette a more creature-like edge.
    for side in (-1, 1):
        parts.append(add_leaf("Zephyra_Neck_Tuft", (side*0.30, 1.13, 0.35), (side*0.54, 1.22, 0.12), 0.13, mats["fur_warm"], coll, "neck"))
        parts.append(add_leaf("Zephyra_Haunch_Tuft", (side*0.43, 1.0, -0.82), (side*0.64, 1.12, -1.08), 0.12, mats["fur_warm"], coll, "spine"))

    add_zephyra_art_details(parts, mats, coll)

    # Join components by their intended deform bone. One explicit weight group per
    # resulting mesh gives the glTF exporter an unambiguous mesh->skin binding and
    # avoids the empty/inconsistent group mapping seen after one giant object join.
    parts_by_bone = {}
    for part in parts:
        bone_name = part.get("wildhaven_bone")
        if not bone_name or arm.data.bones.get(bone_name) is None:
            raise RuntimeError("Zephyra component has no valid deform bone: " + part.name)
        parts_by_bone.setdefault(bone_name, []).append(part)

    char_meshes = []
    for bone_name, components in sorted(parts_by_bone.items()):
        skinned_piece = join_meshes(components, "Zephyra_" + bone_name + "_Mesh")
        if skinned_piece is None:
            continue
        for group in list(skinned_piece.vertex_groups):
            skinned_piece.vertex_groups.remove(group)
        weight_group = skinned_piece.vertex_groups.new(name=bone_name)
        weight_group.add(list(range(len(skinned_piece.data.vertices))), 1.0, "REPLACE")
        skinned_piece.parent = arm
        arm_mod = skinned_piece.modifiers.new("Zephyra_" + bone_name + "_Deform_Rig", "ARMATURE")
        arm_mod.object = arm
        arm_mod.use_vertex_groups = True
        arm_mod.use_bone_envelopes = False
        char_meshes.append(skinned_piece)

    if not char_meshes:
        raise RuntimeError("Zephyra mesh creation produced no skinned mesh pieces")
    arm.show_in_front = True

    # Validate that every component is weighted to one of the rig's deform bones.
    # This is checked before export rather than trusting a skin object count.
    for skinned_piece in char_meshes:
        assigned = {
            group.name
            for group in skinned_piece.vertex_groups
            if group.name in arm.data.bones
        }
        if len(assigned) != 1:
            raise RuntimeError(
                "Expected one explicit bone weight group on " + skinned_piece.name
            )

    # Build five short, named test clips. These are first-pass performance poses, not final locomotion.
    arm.animation_data_create()
    clip_specs = [
        ("Idle", 1, [
            (1, {"spine": (0, 0, 0), "head": (0, 0, 0), "tail_center": (0, 0, 0), "tail_left": (0, 0, 0), "tail_right": (0, 0, 0)}),
            (12, {"spine": (0.025, 0, 0), "head": (-0.02, 0.015, 0), "tail_center": (0, 0.05, 0), "tail_left": (0, -0.05, 0), "tail_right": (0, 0.05, 0)}),
            (24, {"spine": (0, 0, 0), "head": (0, 0, 0), "tail_center": (0, 0, 0), "tail_left": (0, 0, 0), "tail_right": (0, 0, 0)}),
        ]),
        ("Walk", 25, [
            (1, {"front_left": (0.28, 0, 0), "front_right": (-0.28, 0, 0), "hind_left": (-0.25, 0, 0), "hind_right": (0.25, 0, 0), "tail_center": (0.0, 0.08, 0)}),
            (7, {"front_left": (0, 0, 0), "front_right": (0, 0, 0), "hind_left": (0, 0, 0), "hind_right": (0, 0, 0), "tail_center": (0.0, -0.08, 0)}),
            (13, {"front_left": (-0.28, 0, 0), "front_right": (0.28, 0, 0), "hind_left": (0.25, 0, 0), "hind_right": (-0.25, 0, 0), "tail_center": (0.0, 0.08, 0)}),
            (19, {"front_left": (0, 0, 0), "front_right": (0, 0, 0), "hind_left": (0, 0, 0), "hind_right": (0, 0, 0), "tail_center": (0.0, -0.08, 0)}),
            (25, {"front_left": (0.28, 0, 0), "front_right": (-0.28, 0, 0), "hind_left": (-0.25, 0, 0), "hind_right": (0.25, 0, 0), "tail_center": (0.0, 0.08, 0)}),
        ]),
        ("Sprint", 49, [
            (1, {"front_left": (0.48, 0, 0), "front_right": (-0.48, 0, 0), "hind_left": (-0.42, 0, 0), "hind_right": (0.42, 0, 0), "spine": (0.08, 0, 0)}),
            (7, {"front_left": (-0.42, 0, 0), "front_right": (0.42, 0, 0), "hind_left": (0.48, 0, 0), "hind_right": (-0.48, 0, 0), "spine": (-0.05, 0, 0)}),
            (13, {"front_left": (0.48, 0, 0), "front_right": (-0.48, 0, 0), "hind_left": (-0.42, 0, 0), "hind_right": (0.42, 0, 0), "spine": (0.08, 0, 0)}),
            (19, {"front_left": (-0.42, 0, 0), "front_right": (0.42, 0, 0), "hind_left": (0.48, 0, 0), "hind_right": (-0.48, 0, 0), "spine": (-0.05, 0, 0)}),
            (25, {"front_left": (0.48, 0, 0), "front_right": (-0.48, 0, 0), "hind_left": (-0.42, 0, 0), "hind_right": (0.42, 0, 0), "spine": (0.08, 0, 0)}),
        ]),
        ("Glide", 73, [
            (1, {"glider_left": (0, 0, 0), "glider_right": (0, 0, 0), "front_left": (0.25, 0, 0), "front_right": (0.25, 0, 0), "hind_left": (-0.25, 0, 0), "hind_right": (-0.25, 0, 0), "tail_center": (0, 0, 0)}),
            (12, {"glider_left": (0, -0.22, 0.12), "glider_right": (0, 0.22, -0.12), "front_left": (-0.1, 0, 0), "front_right": (-0.1, 0, 0), "hind_left": (0.1, 0, 0), "hind_right": (0.1, 0, 0), "tail_center": (0, 0.12, 0)}),
            (24, {"glider_left": (0, 0, 0), "glider_right": (0, 0, 0), "front_left": (0.25, 0, 0), "front_right": (0.25, 0, 0), "hind_left": (-0.25, 0, 0), "hind_right": (-0.25, 0, 0), "tail_center": (0, 0, 0)}),
        ]),
        ("Bond", 97, [
            (1, {"head": (0, 0, 0), "spine": (0, 0, 0), "tail_left": (0, 0, 0), "tail_right": (0, 0, 0)}),
            (12, {"head": (0.14, 0, 0), "spine": (0.08, 0, 0), "tail_left": (0, -0.20, 0), "tail_right": (0, 0.20, 0)}),
            (24, {"head": (0, 0, 0), "spine": (0, 0, 0), "tail_left": (0, 0, 0), "tail_right": (0, 0, 0)}),
        ]),
    ]
    for name, start, keys in clip_specs:
        action = bpy.data.actions.new("Zephyra_" + name)
        arm.animation_data.action = action
        for frame, values in keys:
            bpy.context.scene.frame_set(frame)
            for bone_name, rotation in values.items():
                pose_bone = arm.pose.bones.get(bone_name)
                if pose_bone is None:
                    raise RuntimeError("Missing Zephyra bone: " + bone_name)
                pose_bone.rotation_mode = "XYZ"
                pose_bone.rotation_euler = rotation
                pose_bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)
        track = arm.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, start, action)
        strip.action_frame_start = 1
        strip.action_frame_end = 24
        strip.frame_start = start
        strip.frame_end = start + 23
        strip.blend_type = "REPLACE"
    arm.animation_data.action = None
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 120
    bpy.context.scene.frame_set(1)
    return arm, char_meshes, parts


def create_vfx(coll, mats):
    objects = []
    # Three airy ribbons around a central wind path.
    objects.append(add_curve("VFX_Wind_Glide_Ribbon_A", [
        (-1.35, 0.25, -0.6), (-0.7, 0.75, 0.15), (0.45, 1.0, 0.55), (1.35, 0.55, 0.15)
    ], 0.045, mats["wind_emissive"], coll))
    objects.append(add_curve("VFX_Wind_Glide_Ribbon_B", [
        (-1.1, 0.85, -0.3), (-0.35, 1.25, 0.4), (0.65, 1.2, 0.72), (1.25, 0.72, 0.55)
    ], 0.028, mats["ice_emissive"], coll))
    objects.append(add_curve("VFX_Wind_Glide_Ribbon_C", [
        (-0.8, 0.1, 0.2), (-0.2, 0.48, -0.55), (0.7, 0.75, -0.85), (1.35, 0.25, -0.45)
    ], 0.022, mats["gold_emissive"], coll))
    objects.append(add_torus("VFX_Bond_Sigil_Ring", (0, 0.08, 0), 0.88, 0.035, mats["gold_emissive"], coll, (math.pi / 2, 0, 0)))
    objects.append(add_torus("VFX_Bond_Inner_Ring", (0, 0.10, 0), 0.58, 0.018, mats["ice_emissive"], coll, (math.pi / 2, math.radians(12), 0)))
    for i in range(12):
        angle = i * math.tau / 12
        x, z = math.cos(angle)*0.9, math.sin(angle)*0.9
        objects.append(add_ico("VFX_Bond_Light_Mote", (x, 0.18 + 0.06*math.sin(angle*3), z),
                               (0.055, 0.055, 0.055), mats["gold_emissive"], coll, 1))
    # A small gliding leaf/feather scatter mesh.
    for i in range(7):
        t = i / 6
        x = -1.2 + t * 2.4
        z = 0.3 * math.sin(t * math.pi * 2)
        objects.append(add_leaf("VFX_Wind_Leaf", (x, 0.38 + 0.12*math.sin(i), z),
                                (x + 0.18, 0.62 + 0.1*math.cos(i), z + 0.16),
                                0.08, mats["leaf_light"], coll, None, 0.1))
    add_vfx_art_details(objects, mats, coll)
    return objects


def aim_camera(camera, target):
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def setup_lighting(scene, lighting_coll):
    world = bpy.data.worlds.new("Wildhaven_Warm_Morning_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.36, 0.49, 0.53, 1)
    bg.inputs["Strength"].default_value = 0.44

    # Aim every light at the playable slice instead of relying on guessed Euler angles.
    bpy.ops.object.light_add(type="SUN", location=(-38, 58, -42))
    sun = bpy.context.object
    sun.name = "Wildhaven_Sun"
    aim_camera(sun, (0, 0, 0))
    sun.data.energy = 2.2
    sun.data.angle = math.radians(22)
    move_to_collection(sun, lighting_coll)

    bpy.ops.object.light_add(type="AREA", location=(-24, 34, -28))
    key = bpy.context.object
    key.name = "Meadow_Soft_Fill"
    key.data.energy = 1450
    key.data.shape = "DISK"
    key.data.size = 30
    aim_camera(key, (0, 0, 0))
    move_to_collection(key, lighting_coll)

    bpy.ops.object.light_add(type="AREA", location=(28, 29, 34))
    rim = bpy.context.object
    rim.name = "River_Rim_Light"
    rim.data.energy = 850
    rim.data.size = 22
    aim_camera(rim, (0, 0, 0))
    move_to_collection(rim, lighting_coll)


def setup_render(scene, output_dir, render_scale):
    engine_ids = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engine_ids else "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 32
        if hasattr(scene.eevee, "use_gtao"):
            scene.eevee.use_gtao = True
            scene.eevee.gtao_distance = 3.0
            scene.eevee.gtao_factor = 1.18
    scene.render.resolution_x = int(1440 * render_scale)
    scene.render.resolution_y = int(900 * render_scale)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.10
    scene.render.image_settings.color_depth = "8"
    scene.render.filepath = str(output_dir / "emerald_meadows_overview_v2.png")
    scene.render.use_compositing = True
    scene.use_nodes = True
    nodes = scene.node_tree.nodes
    nodes.clear()
    render_layers = nodes.new("CompositorNodeRLayers")
    glare = nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.threshold = 1.6
    glare.quality = "MEDIUM"
    composite = nodes.new("CompositorNodeComposite")
    scene.node_tree.links.new(render_layers.outputs["Image"], glare.inputs["Image"])
    scene.node_tree.links.new(glare.outputs["Image"], composite.inputs["Image"])


def export_selection(filepath, objects, animations=False):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        if obj and obj.name in bpy.data.objects:
            obj.hide_set(False)
            obj.select_set(True)
    active = next((obj for obj in objects if obj and obj.type == "MESH"), None)
    if active is None and objects:
        active = objects[0]
    if active:
        bpy.context.view_layer.objects.active = active
    kwargs = dict(
        filepath=str(filepath),
        export_format="GLB",
        use_selection=True,
        # Applying the Armature modifier bakes the pose and removes the glTF mesh->skin link.
        export_apply=not animations,
        export_animations=animations,
        export_skins=animations,
        export_nla_strips=animations,
        export_yup=False,
    )
    try:
        bpy.ops.export_scene.gltf(**kwargs)
    except TypeError:
        # Keep a robust fallback for Blender distributions whose bundled exporter exposes fewer options.
        kwargs.pop("export_yup", None)
        bpy.ops.export_scene.gltf(**kwargs)
    bpy.ops.object.select_all(action="DESELECT")


def read_glb_json(path):
    data = Path(path).read_bytes()
    if len(data) < 20:
        raise RuntimeError("GLB too small: " + str(path))
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or total != len(data):
        raise RuntimeError("Invalid GLB header: " + str(path))
    json_len, chunk_type = struct.unpack_from("<I4s", data, 12)
    if chunk_type != b"JSON":
        raise RuntimeError("First GLB chunk is not JSON: " + str(path))
    return json.loads(data[20:20+json_len].decode("utf-8").rstrip(" \t\r\n\0"))


def collection_meshes(coll):
    return [obj for obj in coll.objects if obj.type == "MESH"]


def main():
    args = parse_args()
    out = Path(args.output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)

    # Start with a clean, named production scene. Only generated objects are removed.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for coll in list(bpy.data.collections):
        if coll.name != "Collection":
            bpy.data.collections.remove(coll)
    root_coll = bpy.data.collections.get("Collection")
    if root_coll:
        for obj in list(root_coll.objects):
            root_coll.objects.unlink(obj)

    env_coll = new_collection("WILDHAVEN | Emerald Meadows Environment")
    char_coll = new_collection("WILDHAVEN | Zephyra Art V2")
    vfx_coll = new_collection("WILDHAVEN | Wind and Bond VFX")
    lighting_coll = new_collection("WILDHAVEN | Preview Lighting")

    mats = {
        "grass_ground": make_material("MAT_Meadow_Ground", (0.31, 0.48, 0.24), 0.93),
        "path": make_material("MAT_Warm_Earth_Path", (0.40, 0.28, 0.17), 0.96),
        "water": make_material("MAT_River_Teal", (0.035, 0.30, 0.31), 0.18, 0.18),
        "water_glint": make_material("MAT_River_Glint", (0.18, 0.73, 0.70), 0.15, 0.08, (0.05, 0.24, 0.22), 0.25),
        "bark": make_material("MAT_Warm_Bark", (0.23, 0.14, 0.085), 0.94),
        "leaf_mid": make_material("MAT_Leaf_Meadow", (0.18, 0.38, 0.17), 0.87),
        "leaf_light": make_material("MAT_Leaf_Sunlit", (0.42, 0.58, 0.22), 0.82),
        "leaf_dark": make_material("MAT_Leaf_Shadow", (0.09, 0.25, 0.16), 0.90),
        "grass_a": make_material("MAT_Grass_A", (0.30, 0.48, 0.18), 0.94),
        "grass_b": make_material("MAT_Grass_B", (0.52, 0.63, 0.26), 0.94),
        "grass_c": make_material("MAT_Grass_C", (0.20, 0.37, 0.19), 0.94),
        "flower_gold": make_material("MAT_Flower_Gold", (0.96, 0.65, 0.19), 0.65),
        "flower_cream": make_material("MAT_Flower_Cream", (0.94, 0.83, 0.60), 0.65),
        "flower_lilac": make_material("MAT_Flower_Lilac", (0.68, 0.53, 0.75), 0.65),
        "flower_core": make_material("MAT_Flower_Core", (0.25, 0.17, 0.08), 0.8),
        "stone": make_material("MAT_Old_Stone", (0.36, 0.39, 0.35), 0.92),
        "stone_warm": make_material("MAT_Warm_Stone", (0.47, 0.39, 0.29), 0.88),
        "stone_moss": make_material("MAT_Mossy_Stone", (0.25, 0.34, 0.24), 0.94),
        "bronze": make_material("MAT_Aged_Bronze", (0.34, 0.24, 0.12), 0.44, 0.62),
        "crystal": make_material("MAT_River_Crystal", (0.10, 0.62, 0.63), 0.23, 0.24, (0.035, 0.23, 0.24), 0.7),
        "gold_emissive": make_material("MAT_Gold_Glint", (0.9, 0.48, 0.09), 0.3, 0.1, (0.65, 0.2, 0.025), 1.3),
        "fur": make_material("MAT_Zephyra_Sand_Fur", (0.63, 0.48, 0.29), 0.84),
        "fur_warm": make_material("MAT_Zephyra_Cinnamon", (0.46, 0.24, 0.10), 0.86),
        "fur_cream": make_material("MAT_Zephyra_Cream", (0.82, 0.70, 0.50), 0.88),
        "indigo": make_material("MAT_Zephyra_Indigo_Mask", (0.055, 0.075, 0.13), 0.54),
        "tail_teal": make_material("MAT_Zephyra_Wind_Teal", (0.045, 0.39, 0.40), 0.53, 0.08),
        "tail_cyan": make_material("MAT_Zephyra_Wind_Cyan", (0.18, 0.69, 0.68), 0.48, 0.05),
        "ear_inner": make_material("MAT_Zephyra_Ear_Inner", (0.68, 0.32, 0.23), 0.75),
        "ice": make_material("MAT_Zephyra_Ice_Cyan", (0.44, 0.82, 0.77), 0.38, 0.08, (0.08, 0.3, 0.27), 0.22),
        "crystal_char": make_material("MAT_Zephyra_Forehead_Crystal", (0.12, 0.67, 0.68), 0.18, 0.24, (0.035, 0.3, 0.32), 1.0),
        "eye_teal": make_material("MAT_Zephyra_Eye", (0.09, 0.68, 0.68), 0.22, 0.04, (0.02, 0.16, 0.17), 0.45),
        "white_glint": make_material("MAT_Eye_Glint", (0.96, 0.99, 0.91), 0.12, 0.0, (0.35, 0.35, 0.3), 0.7),
        "gold": make_material("MAT_Zephyra_Gold", (0.91, 0.55, 0.20), 0.48, 0.22),
        "claw": make_material("MAT_Zephyra_Claw", (0.10, 0.11, 0.13), 0.44, 0.12),
        "wind_emissive": make_material("MAT_VFX_Wind_Teal", (0.05, 0.63, 0.63), 0.28, 0.0, (0.03, 0.52, 0.54), 1.8),
        "ice_emissive": make_material("MAT_VFX_Ice_Cyan", (0.35, 0.90, 0.88), 0.22, 0.0, (0.12, 0.65, 0.62), 1.5),
    }

    # Use the terrain's authored vertex colors (subtle elevation/slope variation) in the actual shader.
    ground_bsdf = mats["grass_ground"].node_tree.nodes.get("Principled BSDF")
    terrain_color = mats["grass_ground"].node_tree.nodes.new("ShaderNodeVertexColor")
    terrain_color.layer_name = "MeadowTint"
    mats["grass_ground"].node_tree.links.new(terrain_color.outputs["Color"], ground_bsdf.inputs["Base Color"])

    env_objects = create_environment(env_coll, mats)
    env_objects.extend(add_visual_upgrade(env_coll, mats))
    arm, zephyra_meshes, zephyra_parts = create_zephyra(char_coll, mats)
    vfx_objects = create_vfx(vfx_coll, mats)

    # Join static environment groups by material-friendly layer; keep the terrain and water separate.
    # A modest number of meshes keeps the first mobile prototype manageable.
    env_named = []
    for prefix, name in [
        ("Meadow_Tree_", "Meadow_Tree_Clusters"),
        ("Meadow_Shrub_", "Meadow_Shrub_Clusters"),
    ]:
        group = [obj for obj in list(env_coll.objects) if obj.name.startswith(prefix)]
        joined = join_meshes(group, name)
        if joined:
            env_named.append(joined)
    # Most generated single-purpose objects stay separated by layer/name for future LOD/visibility control.
    env_named.extend([obj for obj in list(env_coll.objects) if obj.type == "MESH" and obj not in env_named])
    env_named = list(dict.fromkeys(env_named))

    # Add an invisible locator for map scale, excluded from GLB exports.
    locator = bpy.data.objects.new("WILDHAVEN_WORLD_ORIGIN", None)
    env_coll.objects.link(locator)
    locator.empty_display_type = "PLAIN_AXES"
    locator.empty_display_size = 1.0
    locator.hide_render = True

    # Export wind and bond effects independently so gameplay can show only the active ability.
    wind_vfx_export = join_meshes(
        [obj for obj in list(vfx_coll.objects) if obj.type == "MESH" and obj.name.startswith("VFX_Wind_")],
        "Wind_Glide_VFX_Kit",
    )
    bond_vfx_export = join_meshes(
        [obj for obj in list(vfx_coll.objects) if obj.type == "MESH" and obj.name.startswith("VFX_Bond_")],
        "Bond_VFX_Kit",
    )
    vfx_objects = [obj for obj in (wind_vfx_export, bond_vfx_export) if obj]

    # Set up lighting and two preview cameras.
    scene = bpy.context.scene
    setup_lighting(scene, lighting_coll)
    overview_camera_data = bpy.data.cameras.new("Emerald_Meadows_Overview_Camera")
    overview_camera = bpy.data.objects.new("Emerald_Meadows_Overview_Camera", overview_camera_data)
    lighting_coll.objects.link(overview_camera)
    # Oblique aerial view preserves depth and makes trunks, canopy and terrain relief readable.
    overview_camera.location = (78, 70, -92)
    aim_camera(overview_camera, (-2, 0.5, 0))
    overview_camera.data.lens = 46

    hero_camera_data = bpy.data.cameras.new("Zephyra_Hero_Camera")
    hero_camera = bpy.data.objects.new("Zephyra_Hero_Camera", hero_camera_data)
    lighting_coll.objects.link(hero_camera)
    # Zephyra faces +Z; place the hero camera on that side to show her face and eyes.
    # Side-biased three-quarter view exposes the quadruped silhouette, leg placement and three tails.
    hero_camera.location = (5.8, 3.0, 8.2)
    aim_camera(hero_camera, (0, 1.12, 0.10))
    hero_camera.data.lens = 52

    setup_render(scene, out, max(0.45, min(1.0, args.render_scale)))
    scene.camera = overview_camera
    scene.render.filepath = str(out / "emerald_meadows_overview_v2.png")
    bpy.ops.render.render(write_still=True)

    # For the creature preview, temporarily hide the large environment from the camera render.
    for obj in env_coll.objects:
        obj.hide_render = True
    for obj in vfx_coll.objects:
        obj.hide_render = True
    scene.camera = hero_camera
    scene.render.resolution_x = int(960 * max(0.5, min(1.0, args.render_scale)))
    scene.render.resolution_y = int(960 * max(0.5, min(1.0, args.render_scale)))
    scene.render.filepath = str(out / "zephyra_art_v2_preview.png")
    bpy.ops.render.render(write_still=True)
    for obj in env_coll.objects:
        obj.hide_render = False
    for obj in vfx_coll.objects:
        obj.hide_render = False

    # Save the native scene before exporting; the .blend remains the editable source.
    scene.camera = overview_camera
    scene.render.resolution_x = int(1440 * max(0.45, min(1.0, args.render_scale)))
    scene.render.resolution_y = int(900 * max(0.45, min(1.0, args.render_scale)))
    scene.render.filepath = str(out / "emerald_meadows_overview_v2.png")
    blend_path = out / "WILDHAVEN_Emerald_Meadows_Zephyra_Art_V2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # Export only mesh geometry from the environment; the scale locator/lights/cameras are excluded.
    env_export_objects = [obj for obj in env_coll.objects if obj.type == "MESH"]
    export_selection(out / "emerald_meadows_environment_v2.glb", env_export_objects, animations=False)
    export_selection(out / "zephyra_art_v2.glb", [arm, *zephyra_meshes], animations=True)
    export_selection(out / "wind_glide_vfx_v2.glb", [wind_vfx_export], animations=False)
    export_selection(out / "bond_vfx_v2.glb", [bond_vfx_export], animations=False)

    deliverables = {}
    for filename in [
        "emerald_meadows_environment_v2.glb",
        "zephyra_art_v2.glb",
        "wind_glide_vfx_v2.glb",
        "bond_vfx_v2.glb",
    ]:
        path = out / filename
        gltf = read_glb_json(path)
        deliverables[filename] = {
            "size_bytes": path.stat().st_size,
            "nodes": len(gltf.get("nodes", [])),
            "node_names": [n.get("name", "") for n in gltf.get("nodes", [])],
            "meshes": len(gltf.get("meshes", [])),
            "materials": len(gltf.get("materials", [])),
            "skins": len(gltf.get("skins", [])),
            "skinned_mesh_nodes": sum(1 for node in gltf.get("nodes", []) if node.get("skin") is not None),
            "animations": [a.get("name") for a in gltf.get("animations", [])],
        }

    manifest = {
        "project": "CREATURE CLASH: WILDHAVEN",
        "art_pass": "v2.0",
        "blender_version": bpy.app.version_string,
        "status": "created",
        "design_reference": "docs/ART_DIRECTION_V2_TR.md",
        "editable_source": blend_path.name,
        "deliverables": deliverables,
        "collision_circles": WORLD_COLLISION_CIRCLES,
        "character_contract": {
            "root": "Zephyra_Rig",
            "forward_axis": "+Z",
            "up_axis": "+Y",
            "target_animations": ["Idle", "Walk", "Sprint", "Glide", "Bond"],
            "skin_required": True,
        },
        "notes": [
            "This is an original procedural Blender art pass and a production foundation, not final sculpted/hand-painted art.",
            "The environment is a first 80x80m Emerald Meadows art slice with a river entry and observatory foreshadowing.",
            "VFX geometry is a reusable mesh kit; real-time timing and particles must be driven by Babylon.js.",
            "No browser or physical Android runtime test is implied by Blender export success.",
        ],
    }
    # Fail closed: the environment contract is not satisfied if essential play-space meshes
    # are silently omitted by the GLB exporter.
    env_info = deliverables["emerald_meadows_environment_v2.glb"]
    env_nodes = set(env_info["node_names"])
    required_environment_nodes = {
        "EmeraldMeadows_Terrain",
        "Meadow_Main_Path",
        "Whispering_River_Entry",
        "Meadow_Grass_Clusters",
    }
    missing_environment_nodes = sorted(required_environment_nodes - env_nodes)

    zephyra_info = deliverables["zephyra_art_v2.glb"]
    required = set(manifest["character_contract"]["target_animations"])
    actual = set(zephyra_info["animations"])
    validation_warnings = {}
    if missing_environment_nodes:
        validation_warnings["missing_environment_nodes"] = missing_environment_nodes
    if (
        zephyra_info["skins"] < 1
        or zephyra_info["skinned_mesh_nodes"] < 1
        or not required.issubset(actual)
    ):
        validation_warnings["character"] = {
            "skin_count": zephyra_info["skins"],
            "skinned_mesh_nodes": zephyra_info["skinned_mesh_nodes"],
            "expected_animations": sorted(required),
            "actual_animations": sorted(actual),
        }
    if validation_warnings:
        manifest["status"] = "partial"
        manifest["validation_warning"] = validation_warnings
    (out / "wildhaven_art_v2_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("WILDHAVEN_ART_V2_MANIFEST")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    print("ART_OUTPUT_DIR=" + str(out))


if __name__ == "__main__":
    main()
