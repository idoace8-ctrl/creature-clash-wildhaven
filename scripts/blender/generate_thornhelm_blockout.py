#!/usr/bin/env python3
"""Thornhelm original cervid blockout generator.

Run with Blender 4.x:
  blender --background --factory-startup --python-exit-code 1 \
    --python scripts/blender/generate_thornhelm_blockout.py -- \
    --output-dir cloud_output/thornhelm-blockout

This generates an editable Blender scene, a review GLB, four review renders and a
machine-readable manifest. It is an anatomy/silhouette blockout, not final sculpt,
texture, rig, animation or game integration.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

random.seed(8122026)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--render-scale", type=float, default=1.0)
    return parser.parse_args(argv)


def collection(name):
    result = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(result)
    return result


def material(name, color, roughness=0.75, metallic=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    if emission:
        socket = "Emission Color" if "Emission Color" in shader.inputs else "Emission"
        shader.inputs[socket].default_value = (*emission, 1.0)
        shader.inputs["Emission Strength"].default_value = emission_strength
    return mat



def configure_natural_surface(mat, dark_color, light_color, noise_scale=28.0,
                              detail=4.0, bump_strength=0.12, bump_distance=0.018,
                              mapping_scale=(1.0, 1.0, 1.0), roughness=None,
                              sheen=0.0, subsurface=0.0):
    """Layer restrained procedural colour, roughness variation and fine surface relief."""
    mat.use_nodes = True
    tree = mat.node_tree
    nodes = tree.nodes
    links = tree.links
    shader = nodes.get("Principled BSDF")
    if shader is None:
        shader = nodes.new("ShaderNodeBsdfPrincipled")
    texcoord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = mapping_scale
    links.new(texcoord.outputs["Generated"], mapping.inputs["Vector"])

    broad_noise = nodes.new("ShaderNodeTexNoise")
    broad_noise.inputs["Scale"].default_value = noise_scale
    broad_noise.inputs["Detail"].default_value = detail
    broad_noise.inputs["Roughness"].default_value = 0.72
    broad_noise.inputs["Distortion"].default_value = 0.18
    links.new(mapping.outputs["Vector"], broad_noise.inputs["Vector"])

    color_ramp = nodes.new("ShaderNodeValToRGB")
    color_ramp.color_ramp.elements[0].position = 0.20
    color_ramp.color_ramp.elements[0].color = (*dark_color, 1.0)
    color_ramp.color_ramp.elements[1].position = 0.82
    color_ramp.color_ramp.elements[1].color = (*light_color, 1.0)
    color_ramp.color_ramp.interpolation = "EASE"
    links.new(broad_noise.outputs["Fac"], color_ramp.inputs["Fac"])
    links.new(color_ramp.outputs["Color"], shader.inputs["Base Color"])

    fine_noise = nodes.new("ShaderNodeTexNoise")
    fine_noise.inputs["Scale"].default_value = noise_scale * 2.5
    fine_noise.inputs["Detail"].default_value = max(2.0, detail - 1.0)
    fine_noise.inputs["Roughness"].default_value = 0.78
    links.new(mapping.outputs["Vector"], fine_noise.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = bump_distance
    links.new(fine_noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])

    if roughness is not None:
        shader.inputs["Roughness"].default_value = roughness
    if "Sheen Weight" in shader.inputs:
        shader.inputs["Sheen Weight"].default_value = sheen
    if "Sheen Roughness" in shader.inputs:
        shader.inputs["Sheen Roughness"].default_value = 0.72
    if "Subsurface Weight" in shader.inputs:
        shader.inputs["Subsurface Weight"].default_value = subsurface
    return mat


def assign(obj, mat):
    obj.data.materials.append(mat)
    return obj


def smooth(obj):
    if obj.type == "MESH":
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def ellipsoid(name, loc, scale, mat, coll, segments=40, rings=28, rotation=None):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=rings, radius=1.0, location=loc
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if rotation:
        obj.rotation_euler = rotation
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    assign(smooth(obj), mat)
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def ico(name, loc, scale, mat, coll, subdivisions=2):
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=subdivisions, radius=1.0, location=loc
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj, mat)
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def rounded_hoof(name, loc, scale, mat, coll):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new("Hoof worn edge", "BEVEL")
    bevel.width = 0.044
    bevel.segments = 5
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    assign(smooth(obj), mat)
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def tube_mesh(name, points, radii, mat, coll, sides=12, steps_per_segment=5):
    """Create an organic tapered tube along a polyline using interpolated rings."""
    pts = [Vector(p) for p in points]
    if len(pts) < 2:
        raise ValueError(f"{name}: tube needs at least two points")
    if len(radii) != len(pts):
        raise ValueError(f"{name}: radii count must match point count")

    samples = []
    for seg in range(len(pts) - 1):
        p0 = pts[max(0, seg - 1)]
        p1 = pts[seg]
        p2 = pts[seg + 1]
        p3 = pts[min(len(pts) - 1, seg + 2)]
        for step in range(steps_per_segment):
            t = step / steps_per_segment
            t2, t3 = t * t, t * t * t
            p = 0.5 * (
                (2 * p1) + (-p0 + p2) * t
                + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                + (-p0 + 3 * p1 - 3 * p2 + p3) * t3
            )
            r = radii[seg] * (1.0 - t) + radii[seg + 1] * t
            samples.append((p, max(0.002, r)))
    samples.append((pts[-1], max(0.002, radii[-1])))

    verts, faces = [], []
    previous_side = None
    for index, (center, radius) in enumerate(samples):
        if index == 0:
            tangent = samples[1][0] - center
        elif index == len(samples) - 1:
            tangent = center - samples[index - 1][0]
        else:
            tangent = samples[index + 1][0] - samples[index - 1][0]
        tangent.normalize()
        helper = Vector((0, 0, 1))
        if abs(tangent.dot(helper)) > 0.92:
            helper = Vector((0, 1, 0))
        side = tangent.cross(helper).normalized()
        if previous_side is not None and side.dot(previous_side) < 0:
            side.negate()
        up = tangent.cross(side).normalized()
        previous_side = side
        for ring in range(sides):
            angle = math.tau * ring / sides
            point = center + side * (math.cos(angle) * radius) + up * (math.sin(angle) * radius)
            verts.append(tuple(point))

    for row in range(len(samples) - 1):
        for col in range(sides):
            a = row * sides + col
            b = row * sides + (col + 1) % sides
            c = (row + 1) * sides + (col + 1) % sides
            d = (row + 1) * sides + col
            faces.append((a, b, c, d))
    faces.append(tuple(range(sides - 1, -1, -1)))
    last = (len(samples) - 1) * sides
    faces.append(tuple(last + i for i in range(sides)))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return smooth(obj)


def leaf_mesh(name, base, tip, width, mat, coll):
    start, end = Vector(base), Vector(tip)
    axis = (end - start).normalized()
    helper = Vector((0, 1, 0))
    if abs(axis.dot(helper)) > 0.9:
        helper = Vector((1, 0, 0))
    side = axis.cross(helper).normalized()
    normal = axis.cross(side).normalized()
    verts, faces = [], []
    rows = 9
    for row in range(rows):
        t = row / (rows - 1)
        center = start.lerp(end, t) + normal * (math.sin(math.pi * t) * width * 0.12)
        half = max(0.006, width * (math.sin(math.pi * t) ** 0.8))
        verts.extend([
            tuple(center - side * half),
            tuple(center + side * half),
            tuple(center + normal * (half * 0.14)),
        ])
    for row in range(rows - 1):
        a = row * 3
        b = a + 3
        faces.append((a, b, b + 2, a + 2))
        faces.append((a + 2, b + 2, b + 1, a + 1))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return obj


def loft_organic_body(name, stations, mat, coll, ring_sides=48, steps_per_segment=7):
    """Create a single sculptable ribcage-to-croup surface from elliptical cross-sections."""
    samples = []
    for index in range(len(stations) - 1):
        p0 = stations[max(0, index - 1)]
        p1 = stations[index]
        p2 = stations[index + 1]
        p3 = stations[min(len(stations) - 1, index + 2)]
        for step in range(steps_per_segment):
            t = step / steps_per_segment
            t2, t3 = t * t, t * t * t
            values = []
            for axis in range(4):
                value = 0.5 * (
                    2 * p1[axis] + (-p0[axis] + p2[axis]) * t
                    + (2*p0[axis] - 5*p1[axis] + 4*p2[axis] - p3[axis]) * t2
                    + (-p0[axis] + 3*p1[axis] - 3*p2[axis] + p3[axis]) * t3
                )
                values.append(value)
            samples.append(values)
    samples.append(list(stations[-1]))
    verts, faces = [], []
    for z, center_y, radius_x, radius_y in samples:
        for side in range(ring_sides):
            angle = math.tau * side / ring_sides
            verts.append((
                radius_x * math.cos(angle),
                center_y + radius_y * math.sin(angle),
                z,
            ))
    for row in range(len(samples) - 1):
        for side in range(ring_sides):
            a = row * ring_sides + side
            b = row * ring_sides + (side + 1) % ring_sides
            c = (row + 1) * ring_sides + (side + 1) % ring_sides
            d = (row + 1) * ring_sides + side
            faces.append((a, b, c, d))
    faces.append(tuple(range(ring_sides - 1, -1, -1)))
    last = (len(samples) - 1) * ring_sides
    faces.append(tuple(last + side for side in range(ring_sides)))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    return smooth(obj)



def hoof_wedge(name, location, dimensions, mat, coll, forward=1):
    """Create a gently tapered, rounded cloven-hoof half with a broad ground contact."""
    cx, cy, cz = location
    width, height, length = dimensions
    outline = [
        (-0.30, -0.50), (-0.46, -0.27), (-0.48, 0.24),
        (-0.30, 0.46), (0.0, 0.52), (0.30, 0.46),
        (0.48, 0.24), (0.46, -0.27), (0.30, -0.50),
    ]
    verts, faces = [], []
    for y_level, shrink in ((0.015, 1.0), (height, 0.78)):
        for x_unit, z_unit in outline:
            verts.append((
                cx + x_unit * width * shrink,
                cy + y_level,
                cz + z_unit * length * shrink * forward,
            ))
    count = len(outline)
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, count + j, count + i))
    faces.append(tuple(range(count - 1, -1, -1)))
    faces.append(tuple(count + i for i in range(count)))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    bevel = obj.modifiers.new("Soft keratin edge", "BEVEL")
    bevel.width = min(width, height, length) * 0.28
    bevel.segments = 5
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    bpy.ops.object.select_all(action="DESELECT")
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def make_core(mats, coll):
    """Build a shaped cervid torso and blend its neck, skull and long muzzle."""
    parts = []
    torso_stations = [
        (-1.12, 1.22, 0.055, 0.085),
        (-1.00, 1.27, 0.24, 0.23),
        (-0.80, 1.31, 0.37, 0.36),
        (-0.58, 1.33, 0.405, 0.385),
        (-0.34, 1.33, 0.372, 0.355),
        (-0.10, 1.32, 0.345, 0.350),
        ( 0.15, 1.35, 0.375, 0.425),
        ( 0.40, 1.40, 0.425, 0.490),
        ( 0.60, 1.43, 0.405, 0.465),
        ( 0.77, 1.43, 0.300, 0.355),
        ( 0.91, 1.40, 0.155, 0.190),
        ( 0.98, 1.38, 0.035, 0.065),
    ]
    body = loft_organic_body("Core | continuous cervid torso", torso_stations, mats["coat"], coll)
    parts.append(body)
    # Shoulder, chest keel and pelvic masses are blended into the torso before sculpt cleanup.
    parts.append(ellipsoid("Core | shoulder girdle", (0, 1.45, 0.30), (0.390, 0.285, 0.355), mats["coat"], coll))
    parts.append(ellipsoid("Core | breast keel", (0, 1.16, 0.48), (0.245, 0.235, 0.305), mats["coat"], coll))
    parts.append(ellipsoid("Core | left scapula", (-0.235, 1.45, 0.30), (0.155, 0.255, 0.285), mats["coat"], coll, rotation=(math.radians(-8), 0, 0)))
    parts.append(ellipsoid("Core | right scapula", (0.235, 1.45, 0.30), (0.155, 0.255, 0.285), mats["coat"], coll, rotation=(math.radians(-8), 0, 0)))
    parts.append(ellipsoid("Core | pelvic muscle", (0, 1.31, -0.66), (0.365, 0.355, 0.345), mats["coat"], coll))
    # The neck slopes forward out of the withers; the throat plane stays shallow.
    parts.append(ellipsoid("Core | neck base", (0, 1.68, 0.68), (0.275, 0.435, 0.300), mats["coat"], coll, rotation=(math.radians(32), 0, 0)))
    parts.append(ellipsoid("Core | neck crest", (0, 1.91, 0.98), (0.215, 0.345, 0.245), mats["coat"], coll, rotation=(math.radians(33), 0, 0)))
    parts.append(ellipsoid("Core | throat plane", (0, 1.65, 0.91), (0.185, 0.275, 0.185), mats["coat_light"], coll, rotation=(math.radians(29), 0, 0)))
    # Compact cervid skull with a short, widened muzzle bridge and natural jaw line.
    parts.append(ellipsoid("Core | skull", (0, 2.095, 1.145), (0.215, 0.245, 0.220), mats["coat"], coll))
    parts.append(ellipsoid("Core | left cheek", (-0.112, 2.020, 1.195), (0.105, 0.120, 0.135), mats["coat"], coll))
    parts.append(ellipsoid("Core | right cheek", (0.112, 2.020, 1.195), (0.105, 0.120, 0.135), mats["coat"], coll))
    parts.append(ellipsoid("Core | tapered muzzle bridge", (0, 1.995, 1.385), (0.120, 0.100, 0.245), mats["coat_light"], coll, rotation=(math.radians(10), 0, 0)))
    parts.append(ellipsoid("Core | lower jaw", (0, 1.925, 1.345), (0.112, 0.075, 0.185), mats["coat"], coll))

    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    core = bpy.context.object
    core.name = "Thornhelm | unified organic body blockout"
    core.data.name = "Thornhelm_Core_Body_Mesh"

    remesh = core.modifiers.new("Unified organic anatomy", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = 0.014
    bpy.context.view_layer.objects.active = core
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    polish = core.modifiers.new("Anatomical surface relaxation", "SMOOTH")
    polish.factor = 0.62
    polish.iterations = 6
    bpy.ops.object.modifier_apply(modifier=polish.name)
    subdiv = core.modifiers.new("Silhouette refinement", "SUBSURF")
    subdiv.levels = 1
    subdiv.render_levels = 1
    bpy.ops.object.modifier_apply(modifier=subdiv.name)
    for poly in core.data.polygons:
        poly.use_smooth = True
    return core


def make_leg(name, side, hind, mats, coll):
    x = side * (0.315 if hind else 0.325)
    if hind:
        points = [
            (x * 0.82, 1.52, -0.61),
            (x * 1.00, 1.22, -0.58),
            (x * 1.10, 0.91, -0.43),
            (x * 1.04, 0.62, -0.64),
            (x, 0.15, -0.67),
        ]
        radii = [0.245, 0.205, 0.128, 0.068, 0.046]
        hoof_z = -0.60
    else:
        points = [
            (x * 0.88, 1.57, 0.40),
            (x, 1.22, 0.48),
            (x * 0.98, 0.89, 0.61),
            (x * 1.02, 0.59, 0.76),
            (x, 0.14, 0.84),
        ]
        radii = [0.215, 0.170, 0.108, 0.064, 0.046]
        hoof_z = 0.87

    leg = tube_mesh(
        "Thornhelm | " + name + " shaped limb",
        points, radii, mats["coat"], coll, sides=20, steps_per_segment=9
    )
    leg["anatomy_role"] = "hind limb with hock" if hind else "fore limb with knee"
    # A slight fetlock flare blends the cannon into the hoof instead of leaving a floating gap.
    fetlock = ellipsoid(
        "Thornhelm | " + name + " fetlock",
        (x, 0.235, hoof_z - 0.005), (0.064, 0.090, 0.070),
        mats["coat"], coll, 28, 18
    )
    bpy.ops.object.select_all(action="DESELECT")
    leg.select_set(True)
    fetlock.select_set(True)
    bpy.context.view_layer.objects.active = leg
    bpy.ops.object.join()
    leg = bpy.context.object
    remesh = leg.modifiers.new("Continuous limb anatomy", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = 0.010
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    smooth_mod = leg.modifiers.new("Limb surface relax", "SMOOTH")
    smooth_mod.factor = 0.55
    smooth_mod.iterations = 3
    bpy.ops.object.modifier_apply(modifier=smooth_mod.name)
    for poly in leg.data.polygons:
        poly.use_smooth = True

    # Deep keratin cloven halves meet the fetlock with a visible, clean split.
    for toe_side in (-1, 1):
        hoof_wedge(
            "Thornhelm | " + name + " cloven hoof " + str(toe_side),
            (x + toe_side * 0.052, 0.0, hoof_z + 0.025),
            (0.095, 0.145, 0.175),
            mats["hoof"], coll,
            forward=1 if not hind else -1
        )
    return leg



def unify_body_limbs(core, legs):
    """Fuse the ribcage, shoulders, pelvis and all four limbs into one organic surface."""
    bpy.ops.object.select_all(action="DESELECT")
    core.select_set(True)
    for leg in legs:
        leg.select_set(True)
    bpy.context.view_layer.objects.active = core
    bpy.ops.object.join()
    core = bpy.context.object
    core.name = "Thornhelm | unified torso neck and four limbs"

    # Use the coat material across the remeshed silhouette; surface colour variation is baked later.
    coat_index = next(
        (i for i, mat in enumerate(core.data.materials) if mat and mat.name == "THORNHELM | deep chestnut fur"),
        0
    )
    for polygon in core.data.polygons:
        polygon.material_index = coat_index

    remesh = core.modifiers.new("Continuous cervid body and limb fusion", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = 0.014
    bpy.context.view_layer.objects.active = core
    bpy.ops.object.modifier_apply(modifier=remesh.name)

    relax = core.modifiers.new("Organic shoulder and joint transitions", "SMOOTH")
    relax.factor = 0.68
    relax.iterations = 8
    bpy.ops.object.modifier_apply(modifier=relax.name)

    for polygon in core.data.polygons:
        polygon.use_smooth = True
        polygon.material_index = 0
    return core


def add_antler_burr(name, center, axis, radius, material, coll):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=36, minor_segments=10,
        major_radius=radius, minor_radius=radius * 0.18,
        location=center
    )
    ring = bpy.context.object
    ring.name = name
    direction = Vector(axis).normalized()
    ring.rotation_mode = "QUATERNION"
    ring.rotation_quaternion = direction.to_track_quat("Z", "Y")
    assign(smooth(ring), material)
    for old in list(ring.users_collection):
        old.objects.unlink(ring)
    coll.objects.link(ring)
    return ring


def build_antlers(mats, coll):
    """Create an irregular crown of living rootwood with staggered secondary forks."""
    for side in (-1, 1):
        sign = side
        prefix = "Left" if side < 0 else "Right"
        asym = -0.025 if side < 0 else 0.055

        beam = [
            (sign * 0.145, 2.31, 1.115),
            (sign * 0.255, 2.43, 1.135),
            (sign * 0.435, 2.56, 1.145),
            (sign * 0.635, 2.70, 1.125),
            (sign * 0.805, 2.87 + asym, 1.090),
            (sign * 0.875, 3.055 + asym, 1.035),
            (sign * 0.790, 3.205 + asym, 0.985),
        ]
        tube_mesh(
            "Thornhelm | " + prefix + " living antler main beam",
            beam, [0.078, 0.073, 0.063, 0.051, 0.037, 0.021, 0.0045],
            mats["antler"], coll, sides=20, steps_per_segment=9
        )

        tines = [
            (
                [(sign*0.265,2.435,1.145),(sign*0.235,2.585,1.185),(sign*0.205,2.765,1.225)],
                [0.036,0.023,0.0035],
            ),
            (
                [(sign*0.425,2.555,1.145),(sign*0.425,2.735,1.205),(sign*0.465,2.925,1.245)],
                [0.034,0.022,0.0032],
            ),
            (
                [(sign*0.605,2.685,1.125),(sign*0.685,2.835,1.170),(sign*0.770,3.015,1.190)],
                [0.030,0.019,0.0030],
            ),
            (
                [(sign*0.770,2.835+asym,1.095),(sign*0.930,2.925+asym,1.065),(sign*1.055,3.105+asym,1.025)],
                [0.026,0.016,0.0028],
            ),
        ]
        if side < 0:
            tines.append((
                [(sign*0.635,2.705,1.125),(sign*0.560,2.865,1.205),(sign*0.515,3.035,1.255)],
                [0.024,0.015,0.0028],
            ))
        else:
            tines[1] = (
                [(sign*0.420,2.565,1.145),(sign*0.485,2.735,1.190),(sign*0.535,2.915,1.215)],
                [0.033,0.020,0.0030],
            )
        for index,(points,radii) in enumerate(tines):
            tube_mesh(
                "Thornhelm | " + prefix + " crown tine " + str(index+1),
                points,radii,mats["antler"],coll,sides=14,steps_per_segment=8
            )

        branchlets = [
            (
                [(sign*0.515,2.615,1.137),(sign*0.600,2.695,1.205),(sign*0.665,2.805,1.255)],
                [0.018,0.011,0.0022],
            ),
            (
                [(sign*0.745,2.785+asym,1.095),(sign*0.815,2.865+asym,1.155),(sign*0.855,2.985+asym,1.205)],
                [0.015,0.009,0.0018],
            ),
        ]
        if side > 0:
            branchlets[0] = (
                [(sign*0.545,2.635,1.145),(sign*0.485,2.745,1.215),(sign*0.455,2.875,1.270)],
                [0.016,0.010,0.0020],
            )
        for index,(points,radii) in enumerate(branchlets):
            tube_mesh(
                "Thornhelm | " + prefix + " fine crown branch " + str(index+1),
                points,radii,mats["antler"],coll,sides=10,steps_per_segment=7
            )

        base_axis=Vector(beam[1])-Vector(beam[0])
        add_antler_burr(
            "Thornhelm | " + prefix + " root collar",
            (sign*0.205,2.365,1.125),base_axis,0.066,mats["antler_burr"],coll
        )
        if side < 0:
            leaf_mesh(
                "Thornhelm | " + prefix + " antler leaf",
                (sign*0.575,2.715,1.245),(sign*0.690,2.790,1.300),
                0.025,mats["moss"],coll
            )
        else:
            leaf_mesh(
                "Thornhelm | " + prefix + " antler leaf",
                (sign*0.730,2.850,1.205),(sign*0.835,2.930,1.260),
                0.022,mats["moss"],coll
            )



def add_face(mats, coll):
    # Deep-set eyes follow the side planes of the skull instead of projecting as globes.
    for side in (-1, 1):
        ellipsoid(
            "Thornhelm | " + str(side) + " orbital shadow",
            (side*0.190,2.125,1.205),(0.020,0.043,0.041),
            mats["face_shadow"],coll,32,20
        )
        ellipsoid(
            "Thornhelm | " + str(side) + " inset eye",
            (side*0.201,2.125,1.205),(0.008,0.025,0.023),
            mats["eye_white"],coll,32,20
        )
        ellipsoid(
            "Thornhelm | " + str(side) + " amber iris",
            (side*0.207,2.125,1.208),(0.0045,0.015,0.015),
            mats["eye"],coll,24,16
        )
        ellipsoid(
            "Thornhelm | " + str(side) + " pupil",
            (side*0.210,2.125,1.208),(0.0025,0.009,0.007),
            mats["pupil"],coll,16,10
        )
        tube_mesh(
            "Thornhelm | " + str(side) + " upper orbital ridge",
            [(side*0.155,2.177,1.175),(side*0.198,2.192,1.205),(side*0.226,2.172,1.228)],
            [0.008,0.010,0.004],mats["coat"],coll,sides=8,steps_per_segment=5
        )
        ear_points=[
            (side*0.155,2.275,1.025),
            (side*0.285,2.355,1.005),
            (side*0.415,2.440,0.965),
            (side*0.485,2.505,0.935),
        ]
        tube_mesh(
            "Thornhelm | " + str(side) + " swept cervid ear",
            ear_points,[0.034,0.039,0.022,0.002],
            mats["coat"],coll,sides=14,steps_per_segment=7
        )
        leaf_mesh(
            "Thornhelm | " + str(side) + " inner ear",
            (side*0.225,2.315,1.025),(side*0.455,2.475,0.950),
            0.016,mats["ear_inner"],coll
        )

    ellipsoid(
        "Thornhelm | nose leather",(0,1.995,1.615),(0.078,0.045,0.028),
        mats["nose"],coll,40,24
    )
    for side in (-1,1):
        ellipsoid(
            "Thornhelm | nostril " + str(side),
            (side*0.047,2.008,1.636),(0.007,0.006,0.004),
            mats["face_shadow"],coll,16,10
        )
    tube_mesh(
        "Thornhelm | natural mouth line",
        [(-0.078,1.935,1.470),(0,1.930,1.492),(0.078,1.935,1.470)],
        [0.0035,0.004,0.0035],mats["face_shadow"],coll,sides=6,steps_per_segment=5
    )



def add_bark_and_moss(mats, coll):
    for side in (-1,1):
        tube_mesh(
            "Thornhelm | " + str(side) + " shoulder root mantle",
            [
                (side*0.245,1.70,0.38),
                (side*0.345,1.66,0.49),
                (side*0.405,1.55,0.62),
                (side*0.392,1.41,0.72),
                (side*0.310,1.30,0.72),
            ],
            [0.040,0.070,0.060,0.034,0.004],
            mats["bark"],coll,sides=14,steps_per_segment=8
        )
        tube_mesh(
            "Thornhelm | " + str(side) + " upper root fork",
            [(side*0.345,1.65,0.49),(side*0.430,1.68,0.42),(side*0.455,1.73,0.31)],
            [0.026,0.018,0.0025],mats["bark_light"],coll,sides=10,steps_per_segment=7
        )
        tube_mesh(
            "Thornhelm | " + str(side) + " lower root fork",
            [(side*0.405,1.54,0.62),(side*0.455,1.48,0.53),(side*0.425,1.39,0.44)],
            [0.021,0.013,0.002],mats["bark_light"],coll,sides=9,steps_per_segment=7
        )
        ellipsoid(
            "Thornhelm | sheltered shoulder moss " + str(side),
            (side*0.390,1.625,0.505),(0.034,0.018,0.046),
            mats["moss"],coll,24,16
        )
    for index,z in enumerate((-0.48,-0.12,0.24)):
        ellipsoid(
            "Thornhelm | dorsal moss island " + str(index),
            (0,1.77 if z>0 else 1.69,z),(0.032,0.016,0.050),
            mats["moss"],coll,24,16
        )
    bib=ellipsoid(
        "Thornhelm | throat bib",
        (0,1.475,0.805),(0.155,0.205,0.095),
        mats["coat_light"],coll,36,24,rotation=(math.radians(22),0,0)
    )
    bib["anatomy_role"]="shallow throat fur transition"



def add_tail(mats, coll):
    tube_mesh(
        "Thornhelm | short deer tail",
        [(0, 1.34, -0.94), (0, 1.27, -1.08), (0, 1.20, -1.17)],
        [0.050, 0.034, 0.010], mats["coat"], coll, sides=12
    )


def make_presentation(mats, presentation):
    # Neutral forest-studio stage for honest silhouette review, not a game environment.
    floor = bpy.data.materials.new("Review | matte forest slate")
    floor.diffuse_color = (0.15, 0.19, 0.16, 1)
    floor.use_nodes = True
    floor.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.15, 0.19, 0.16, 1)
    floor_shader = floor.node_tree.nodes.get("Principled BSDF")
    floor_shader.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in floor_shader.inputs:
        floor_shader.inputs["Specular IOR Level"].default_value = 0.0
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, -0.025, 0))
    ground = bpy.context.object
    ground.rotation_euler[0] = math.radians(-90)
    ground.name = "Presentation | matte floor"
    assign(ground, floor)
    for old in list(ground.users_collection):
        old.objects.unlink(ground)
    presentation.objects.link(ground)

    world = bpy.data.worlds.new("Thornhelm | forest studio world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.045, 0.075, 0.055, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32
    bpy.context.scene.world = world

    def area_light(name, loc, power, color, size, target):
        data = bpy.data.lights.new(name, type="AREA")
        data.energy = power
        data.color = color
        data.shape = "DISK"
        data.size = size
        obj = bpy.data.objects.new(name, data)
        presentation.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
        return obj

    area_light("Key | broad warm canopy", (4.5, 6.5, 4.0), 900, (1.0, 0.84, 0.68), 6.5, (0, 1.4, 0.3))
    area_light("Fill | cool forest bounce", (-4.0, 3.6, 2.0), 520, (0.62, 0.78, 0.70), 5.5, (0, 1.4, 0.2))
    area_light("Rim | filtered leaf edge", (0.0, 5.0, -4.5), 900, (0.72, 0.84, 0.66), 4.5, (0, 1.6, 0.0))
    area_light("Face | low soft catch", (0.0, 2.8, 5.5), 95, (1.0, 0.90, 0.78), 3.0, (0, 2.0, 1.2))


def aim_camera(camera, target):
    """Aim a Blender camera using the project's Y-up world convention."""
    direction = (Vector(target) - camera.location).normalized()
    world_up = Vector((0, 1, 0))
    right = direction.cross(world_up)
    if right.length < 1e-6:
        world_up = Vector((0, 0, 1))
        right = direction.cross(world_up)
    right.normalize()
    up = right.cross(direction).normalized()
    # Camera local X=right, local Y=world up, local -Z=look direction.
    camera.rotation_euler = Matrix((right, up, -direction)).transposed().to_quaternion().to_euler()


def render_view(name, loc, target, out_path, ortho=False):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    aim_camera(cam, target)
    data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        data.ortho_scale = 4.25
    else:
        data.lens = 55
    bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)


def evaluated_triangle_count(objects):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    total = 0
    for obj in objects:
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        total += sum(len(poly.vertices) - 2 for poly in mesh.polygons)
        evaluated.to_mesh_clear()
    return total



def build_atlas_export_mesh(model, output):
    """Duplicate the assembled source, UV unwrap it and bake procedural albedo into one PNG atlas."""
    export_collection = collection("EXPORT | UV ATLAS READY")
    source_meshes = [obj for obj in model.objects if obj.type == "MESH"]
    if not source_meshes:
        raise RuntimeError("Thornhelm export contains no mesh objects")

    duplicates = []
    for source in source_meshes:
        duplicate = source.copy()
        duplicate.data = source.data.copy()
        duplicate.parent = None
        export_collection.objects.link(duplicate)
        duplicate.matrix_world = source.matrix_world.copy()
        duplicates.append(duplicate)

    bpy.ops.object.select_all(action="DESELECT")
    for obj in duplicates:
        obj.select_set(True)
    active = duplicates[0]
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    export_mesh = bpy.context.object
    export_mesh.name = "Thornhelm | unified atlas-ready game mesh"
    export_mesh.data.name = "Thornhelm_LOD0_Atlas_Mesh"

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    export_mesh.select_set(True)
    bpy.context.view_layer.objects.active = export_mesh
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=66.0,
        island_margin=0.012,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=False
    )
    bpy.ops.object.mode_set(mode="OBJECT")

    # Copy material datablocks so the editable source keeps its original procedural shaders.
    for index, source_material in enumerate(list(export_mesh.data.materials)):
        if source_material is None:
            continue
        atlas_material = source_material.copy()
        atlas_material.name = source_material.name + " | Baked Atlas"
        export_mesh.data.materials[index] = atlas_material

    atlas_size = 2048
    atlas = bpy.data.images.new(
        "Thornhelm_BaseColor_Atlas_2K",
        width=atlas_size,
        height=atlas_size,
        alpha=False,
        float_buffer=False
    )
    atlas.colorspace_settings.name = "sRGB"

    for material_slot in export_mesh.data.materials:
        if material_slot is None or not material_slot.use_nodes:
            continue
        nodes = material_slot.node_tree.nodes
        image_node = nodes.new("ShaderNodeTexImage")
        image_node.name = "THORNHELM_BAKED_BASECOLOR_ATLAS"
        image_node.label = "Baked Base Color Atlas (2K)"
        image_node.image = atlas
        for node in nodes:
            node.select = False
        image_node.select = True
        nodes.active = image_node

    scene = bpy.context.scene
    previous_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    if hasattr(scene.cycles, "use_denoising"):
        scene.cycles.use_denoising = False
    scene.render.bake.margin = 8
    scene.render.bake.use_clear = True
    scene.render.bake.use_pass_color = True
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False

    bpy.ops.object.select_all(action="DESELECT")
    export_mesh.select_set(True)
    bpy.context.view_layer.objects.active = export_mesh
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"})

    atlas_path = output / "thornhelm_basecolor_atlas.png"
    atlas.filepath_raw = str(atlas_path)
    atlas.file_format = "PNG"
    atlas.save()
    atlas.pack()

    textured_material_count = 0
    for material_slot in export_mesh.data.materials:
        if material_slot is None or not material_slot.use_nodes:
            continue
        nodes = material_slot.node_tree.nodes
        shader = next((node for node in nodes if node.type == "BSDF_PRINCIPLED"), None)
        image_node = nodes.get("THORNHELM_BAKED_BASECOLOR_ATLAS")
        if shader is None or image_node is None:
            continue
        nodes.active = image_node
        nodes.get("THORNHELM_BAKED_BASECOLOR_ATLAS").select = True
        material_slot.node_tree.links.new(image_node.outputs["Color"], shader.inputs["Base Color"])
        textured_material_count += 1

    decimate = export_mesh.modifiers.new("LOD0 budget reduction", "DECIMATE")
    decimate.decimate_type = "COLLAPSE"
    decimate.ratio = 0.24
    decimate.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = export_mesh
    bpy.ops.object.modifier_apply(modifier=decimate.name)

    scene.render.engine = previous_engine
    export_mesh.hide_render = True
    export_mesh.hide_set(True)
    return export_mesh, export_collection, {
        "file": atlas_path.name,
        "size": atlas_size,
        "material_texture_count": textured_material_count
    }


def main():
    args = parse_args()
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.collections,):
        for item in list(block):
            if item.name != "Collection":
                block.remove(item)

    model = collection("THORNHELM | MODEL BLOCKOUT")
    presentation = collection("REVIEW | STUDIO")

    mats = {
        "coat": material("THORNHELM | deep chestnut fur", (0.105, 0.038, 0.014), 0.88),
        "coat_light": material("THORNHELM | warm tawny coat", (0.30, 0.165, 0.075), 0.86),
        "bark": material("THORNHELM | aged root bark", (0.14, 0.075, 0.035), 0.92),
        "bark_light": material("THORNHELM | bark ridges", (0.26, 0.15, 0.075), 0.90),
        "moss": material("THORNHELM | deep moss", (0.10, 0.19, 0.065), 0.86),
        "moss_light": material("THORNHELM | sunlit moss", (0.24, 0.34, 0.11), 0.82),
        "leaf": material("THORNHELM | young leaves", (0.30, 0.46, 0.15), 0.74),
        "antler": material("THORNHELM | weathered living antler", (0.23, 0.14, 0.075), 0.82),
        "antler_burr": material("THORNHELM | darker antler burr", (0.105, 0.055, 0.022), 0.88),
        "hoof": material("THORNHELM | worn keratin hoof", (0.055, 0.034, 0.020), 0.78),
        "face_shadow": material("THORNHELM | deep facial shadow", (0.028, 0.018, 0.012), 0.62),
        "eye_white": material("THORNHELM | dark eye surface", (0.12, 0.065, 0.025), 0.42),
        "eye": material("THORNHELM | amber iris", (0.72, 0.34, 0.055), 0.24),
        "pupil": material("THORNHELM | dark pupil", (0.010, 0.006, 0.004), 0.19),
        "eye_glint": material("THORNHELM | eye catchlight", (0.95, 0.82, 0.60), 0.10),
        "nose": material("THORNHELM | dark nose leather", (0.055, 0.034, 0.025), 0.56),
        "ear_inner": material("THORNHELM | warm inner ear", (0.28, 0.12, 0.085), 0.84),
    }

    configure_natural_surface(
        mats["coat"], (0.035, 0.010, 0.004), (0.185, 0.070, 0.024),
        noise_scale=16.0, detail=4.0, bump_strength=0.075,
        bump_distance=0.006, mapping_scale=(1.1, 1.0, 1.8),
        roughness=0.88, sheen=0.30, subsurface=0.018
    )
    configure_natural_surface(
        mats["coat_light"], (0.12, 0.045, 0.015), (0.34, 0.19, 0.080),
        noise_scale=20.0, detail=4.0, bump_strength=0.065,
        bump_distance=0.005, mapping_scale=(1.2, 1.0, 1.8),
        roughness=0.87, sheen=0.24, subsurface=0.015
    )
    configure_natural_surface(
        mats["bark"], (0.055, 0.022, 0.009), (0.22, 0.105, 0.038),
        noise_scale=17.0, detail=6.0, bump_strength=0.30,
        bump_distance=0.028, mapping_scale=(4.0, 2.0, 1.0), roughness=0.92
    )
    configure_natural_surface(
        mats["bark_light"], (0.13, 0.060, 0.018), (0.34, 0.20, 0.075),
        noise_scale=21.0, detail=5.0, bump_strength=0.24,
        bump_distance=0.020, mapping_scale=(3.0, 1.5, 1.0), roughness=0.90
    )
    configure_natural_surface(
        mats["moss"], (0.035, 0.085, 0.020), (0.16, 0.27, 0.075),
        noise_scale=32.0, detail=5.0, bump_strength=0.25,
        bump_distance=0.012, roughness=0.88
    )
    configure_natural_surface(
        mats["antler"], (0.045, 0.020, 0.006), (0.23, 0.12, 0.045),
        noise_scale=18.0, detail=5.0, bump_strength=0.19,
        bump_distance=0.012, roughness=0.86
    )
    configure_natural_surface(
        mats["hoof"], (0.018, 0.010, 0.005), (0.10, 0.065, 0.034),
        noise_scale=36.0, detail=3.5, bump_strength=0.18,
        bump_distance=0.008, roughness=0.78
    )
    configure_natural_surface(
        mats["antler_burr"], (0.045, 0.020, 0.006), (0.17, 0.085, 0.025),
        noise_scale=42.0, detail=3.0, bump_strength=0.14,
        bump_distance=0.010, roughness=0.88
    )

    core = make_core(mats, model)
    legs = []
    for hind, region in ((False, "front"), (True, "rear")):
        for side in (-1, 1):
            legs.append(make_leg(region + (" L" if side < 0 else " R"), side, hind, mats, model))
    core = unify_body_limbs(core, legs)

    add_face(mats, model)
    add_bark_and_moss(mats, model)
    build_antlers(mats, model)
    add_tail(mats, model)

    root = bpy.data.objects.new("Thornhelm_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.25
    model.objects.link(root)
    for obj in list(model.objects):
        if obj != root and obj.parent is None:
            obj.parent = root
    root["wildhaven_creature"] = "Thornhelm"
    root["wildhaven_stage"] = "unified_body_texture_atlas_review"
    root["wildhaven_forward_axis"] = "+Z"
    root["wildhaven_up_axis"] = "+Y"
    root["wildhaven_scale_unit"] = "1 Blender unit = 1 metre"

    make_presentation(mats, presentation)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = max(30, min(100, int(args.render_scale * 100)))
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    if hasattr(scene, "eevee"):
        scene.eevee.use_gtao = True
        scene.eevee.gtao_distance = 3.0
        scene.eevee.gtao_factor = 1.28
        scene.eevee.taa_render_samples = 48
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    # Build a separate joined export mesh. The source model remains editable by component.
    export_mesh, export_collection, atlas_info = build_atlas_export_mesh(model, output)

    render_view(
        "Review | hero three quarter",
        (4.6, 3.35, 5.1), (0, 1.55, 0.25),
        output / "thornhelm_blockout_hero.png",
    )
    render_view(
        "Review | front orthographic",
        (0, 2.0, 7.0), (0, 1.5, 0.20),
        output / "thornhelm_blockout_front.png", ortho=True,
    )
    render_view(
        "Review | side orthographic",
        (7.0, 2.0, 0.0), (0, 1.5, 0.20),
        output / "thornhelm_blockout_side.png", ortho=True,
    )
    render_view(
        "Review | rear orthographic",
        (0, 2.0, -7.0), (0, 1.5, 0.20),
        output / "thornhelm_blockout_back.png", ortho=True,
    )

    # Keep a reusable hero camera in the editable source scene.
    scene.camera = None
    hero_data = bpy.data.cameras.new("Thornhelm | hero review camera")
    hero_camera = bpy.data.objects.new("Thornhelm | hero review camera", hero_data)
    presentation.objects.link(hero_camera)
    hero_camera.location = (4.6, 3.35, 5.1)
    aim_camera(hero_camera, (0, 1.55, 0.25))
    hero_data.lens = 55
    scene.camera = hero_camera

    # Export the atlas-ready duplicate only; hide it again in the editable source scene.
    export_collection.hide_viewport = False
    export_mesh.hide_set(False)
    export_mesh.hide_render = False
    bpy.ops.object.select_all(action="DESELECT")
    export_mesh.select_set(True)
    bpy.context.view_layer.objects.active = export_mesh
    glb_path = output / "thornhelm_blockout.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_yup=False,
        export_apply=True,
        export_image_format="AUTO",
    )
    export_mesh.hide_render = True
    export_mesh.hide_set(True)
    export_collection.hide_viewport = True

    blend_path = output / "thornhelm_blockout.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    mesh_objects = [export_mesh]
    triangles = evaluated_triangle_count(mesh_objects)
    manifest = {
        "asset": "Thornhelm original anatomy blockout",
        "pipeline_version": "V7_ANATOMY_CROWN_LOD0",
        "stage": "PART_2_ANATOMY_CROWN_AND_LOD0_REFINEMENT",
        "status": "generated_review_required",
        "not_final_art": True,
        "source_model": "original_procedural_cervid_blockout_no_external_base_mesh",
        "coordinate_contract": {"up": "+Y", "forward": "+Z", "unit": "metre"},
        "expected_proportions_m": {
            "shoulder_height": 1.55,
            "skull_top": 2.05,
            "antler_tip_height": 3.05,
            "body_length": 2.35,
            "antler_span": 1.85,
        },
        "mesh_object_count": len(mesh_objects),
        "material_count": len({m.name for obj in mesh_objects for m in obj.data.materials if m}),
        "triangle_count": triangles,
        "glb": {
            "file": glb_path.name,
            "bytes": glb_path.stat().st_size,
            "valid_magic": glb_path.read_bytes()[:4] == b"glTF",
        },
        "texture_atlas": atlas_info,
        "lod0_triangle_target": {"min": 25000, "max": 45000, "reduction_ratio": 0.24},
        "blend": {"file": blend_path.name, "bytes": blend_path.stat().st_size},
        "renders": [
            "thornhelm_blockout_hero.png",
            "thornhelm_blockout_front.png",
            "thornhelm_blockout_side.png",
            "thornhelm_blockout_back.png",
        ],
        "included_features": [
            "unified torso/chest/withers/croup/neck/skull/muzzle body mass",
            "one voxel-fused torso, shoulder, pelvis, neck and four-limb silhouette",
            "four cloven hooves",
            "UV-unwrapped export duplicate with 2K baked base-colour atlas",
            "amber eyes, orbital surrounds, eyelids-ready placement, muzzle and nostrils",
            "asymmetric branching living-wood antler crown with secondary branchlets",
            "contour-following shoulder root mantle",
            "localised shoulder bark plates, root veins and moss islands",
            "short deer tail and throat fur forms",
        ],
        "excluded_features": [
            "final sculpt and hand-painted textures",
            "baked tangent-space normal and roughness atlases",
            "deformation rig and animation clips",
            "gameplay abilities and final VFX",
            "final PC/mobile LOD export and runtime integration",
        ],
        "quality_note": "Anatomy, antler and LOD0 refinement candidate with baked 2K base colour. It is not final sculpt, hand-authored topology, normal/roughness bake, rig or gameplay-ready art; inspect front/side/back/hero views before acceptance.",
        "blender_version": bpy.app.version_string,
    }
    manifest_path = output / "thornhelm_blockout_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    print("THORNHELM_BLOCKOUT_MANIFEST=" + str(manifest_path))
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
