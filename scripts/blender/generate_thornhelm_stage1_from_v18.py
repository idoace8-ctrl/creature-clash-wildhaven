#!/usr/bin/env python3
"""Thornhelm Stage 2 V2.7: body proportion calibration from the preserved V18 base."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from thornhelm_forequarter_fields import (
    THORNHELM_V27_SCALE,
    THORNHELM_TARGET_WITHERS_HEIGHT_M,
    THORNHELM_TARGET_BODY_LENGTH_M,
    THORNHELM_TARGET_SHOULDER_WIDTH_M,
    THORNHELM_TARGET_SHOULDER_WIDTH_TOLERANCE_M,
    THORNHELM_TARGET_ANTLER_TIP_HEIGHT_M,
    deformation_weights, deform_v25, deform_v26, deform_v27_shape, deform_v27,
)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-blend", required=True)
    parser.add_argument("--source-manifest", required=True)
    parser.add_argument("--source-license", required=True)
    parser.add_argument("--source-glb", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--render-scale", type=float, default=0.8)
    return parser.parse_args(argv)


def world_bounds(obj):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(depsgraph)
    points = [evaluated.matrix_world @ Vector(corner) for corner in evaluated.bound_box]
    mins = Vector(tuple(min(point[i] for point in points) for i in range(3)))
    maxs = Vector(tuple(max(point[i] for point in points) for i in range(3)))
    return mins, maxs, maxs - mins


def triangle_count(obj):
    return sum(max(0, len(poly.vertices) - 2) for poly in obj.data.polygons)


def set_active(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def mesh_topology_stats(mesh):
    """Count disconnected vertex islands, boundary edges and non-manifold edges."""
    vertex_count = len(mesh.vertices)
    parent = list(range(vertex_count))
    rank = [0] * vertex_count

    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def union(left, right):
        root_left = find(left)
        root_right = find(right)
        if root_left == root_right:
            return
        if rank[root_left] < rank[root_right]:
            root_left, root_right = root_right, root_left
        parent[root_right] = root_left
        if rank[root_left] == rank[root_right]:
            rank[root_left] += 1

    edge_lookup = {}
    for edge in mesh.edges:
        a, b = edge.vertices
        key = (a, b) if a < b else (b, a)
        edge_lookup[key] = edge.index
        union(a, b)

    face_counts = [0] * len(mesh.edges)
    for polygon in mesh.polygons:
        vertices = polygon.vertices
        for index in range(len(vertices)):
            a = vertices[index]
            b = vertices[(index + 1) % len(vertices)]
            key = (a, b) if a < b else (b, a)
            edge_index = edge_lookup.get(key)
            if edge_index is None:
                raise RuntimeError(f"Mesh topology is inconsistent: missing edge {key}")
            face_counts[edge_index] += 1

    components = len({find(index) for index in range(vertex_count)})
    boundary_edges = sum(count == 1 for count in face_counts)
    nonmanifold_edges = sum(count > 2 for count in face_counts)
    wire_edges = sum(count == 0 for count in face_counts)
    return {
        "vertices": vertex_count,
        "edges": len(mesh.edges),
        "faces": len(mesh.polygons),
        "connected_components": components,
        "boundary_edges": boundary_edges,
        "nonmanifold_edges": nonmanifold_edges,
        "wire_edges": wire_edges,
        "is_single_closed_shell": (
            components == 1 and boundary_edges == 0
            and nonmanifold_edges == 0 and wire_edges == 0
        ),
    }


def gaussian(value, center, spread):
    return math.exp(-0.5 * ((value - center) / spread) ** 2)


def aim_camera(camera, target):
    direction = (Vector(target) - camera.location).normalized()
    up = Vector((0.0, 1.0, 0.0))
    right = direction.cross(up)
    if right.length < 1e-6:
        up = Vector((0.0, 0.0, 1.0))
        right = direction.cross(up)
    right.normalize()
    real_up = right.cross(direction).normalized()
    camera.rotation_euler = Matrix((right, real_up, -direction)).transposed().to_quaternion().to_euler()


def render_view(scene, name, location, target, filepath, ortho=False, ortho_scale=3.8):
    camera_data = bpy.data.cameras.new(name)
    camera = bpy.data.objects.new(name, camera_data)
    scene.collection.objects.link(camera)
    camera.location = location
    aim_camera(camera, target)
    camera_data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        camera_data.ortho_scale = ortho_scale
    else:
        camera_data.lens = 52
    scene.camera = camera
    scene.render.filepath = str(filepath)
    bpy.ops.render.render(write_still=True)
    scene.camera = None
    bpy.data.objects.remove(camera, do_unlink=True)



def restore_source_glb_textures(source_glb_path, output_dir):
    """Restore V18's embedded PBR images and relink the matching Blender image nodes."""
    source_path = Path(source_glb_path).resolve()
    if not source_path.is_file():
        raise RuntimeError(f"Missing original V18 GLB: {source_path}")
    raw = source_path.read_bytes()
    if raw[:4] != b"glTF":
        raise RuntimeError("Original V18 GLB has an invalid header")
    version, total_length = struct.unpack_from("<II", raw, 4)
    if version != 2 or total_length != len(raw):
        raise RuntimeError("Original V18 GLB container is invalid")
    json_length, json_type = struct.unpack_from("<II", raw, 12)
    if json_type != 0x4E4F534A:
        raise RuntimeError("Original V18 GLB JSON chunk is missing")
    document = json.loads(raw[20:20 + json_length].decode("utf-8").rstrip(" \0"))
    binary_header = 20 + json_length
    binary_length, binary_type = struct.unpack_from("<II", raw, binary_header)
    if binary_type != 0x004E4942:
        raise RuntimeError("Original V18 GLB binary chunk is missing")
    binary = raw[binary_header + 8:binary_header + 8 + binary_length]

    expected_names = ("Image_0", "Image_1", "Image_2")
    texture_dir = output_dir / "source_textures"
    texture_dir.mkdir(parents=True, exist_ok=True)
    restored = {}
    restored_datablocks = {}

    # V2.6 may start from the archived V2.5 working scene. In that case the
    # original V18 maps are already packed in the .blend. Reuse them when all
    # three verified 4096px maps exist; this avoids duplicate .001 datablocks.
    existing_packed = {
        name: bpy.data.images.get("V18_PACKED_" + name)
        for name in expected_names
    }
    reuse_packed = all(
        image is not None
        and tuple(image.size) == (4096, 4096)
        and image.packed_file is not None
        for image in existing_packed.values()
    )

    if not reuse_packed:
        for name, image in existing_packed.items():
            if image is not None:
                image.name = "V18_PREVIOUS_PACKED_" + name
        placeholders = {
            name: bpy.data.images.get(name)
            for name in expected_names
            if bpy.data.images.get(name) is not None
        }
        for name, placeholder in placeholders.items():
            placeholder.name = "V18_EMPTY_" + name

    for entry in document.get("images", []):
        name = entry.get("name")
        mime = entry.get("mimeType", "")
        view_index = entry.get("bufferView")
        if name not in expected_names or view_index is None:
            continue
        view = document["bufferViews"][view_index]
        offset = int(view.get("byteOffset", 0))
        length = int(view["byteLength"])
        payload = binary[offset:offset + length]
        if len(payload) != length or not payload:
            raise RuntimeError(f"Embedded GLB texture is incomplete: {name}")
        extension = ".jpg" if mime == "image/jpeg" else ".png" if mime == "image/png" else None
        if extension is None:
            raise RuntimeError(f"Unsupported embedded V18 texture type: {mime}")
        texture_path = texture_dir / (name + extension)
        texture_path.write_bytes(payload)

        if reuse_packed:
            loaded = existing_packed[name]
            loaded.filepath = str(texture_path)
            loaded.colorspace_settings.name = "sRGB" if name == "Image_0" else "Non-Color"
        else:
            loaded = bpy.data.images.load(str(texture_path), check_existing=False)
            loaded.name = "V18_PACKED_" + name
            loaded.filepath = str(texture_path)
            loaded.colorspace_settings.name = "sRGB" if name == "Image_0" else "Non-Color"
            loaded.pack()

        restored_datablocks[name] = loaded
        restored[name] = {
            "blender_image_name": loaded.name,
            "filepath": str(texture_path),
            "mimeType": mime,
            "bytes": len(payload),
            "width": int(loaded.size[0]),
            "height": int(loaded.size[1]),
            "reused_packed_blend_image": bool(reuse_packed)
        }

    if len(restored_datablocks) < 3:
        raise RuntimeError(f"Expected three embedded V18 PBR images, restored {len(restored_datablocks)}")

    # The preserved V18 shader graph uses stable node names for the three source maps.
    # Do not infer the semantic role from Blender image datablock names: the .blend
    # contains zero-byte placeholders whose names can collide with loaded images.
    node_to_image = {
        "Image Texture": "Image_0",       # Base Color (sRGB)
        "Image Texture.001": "Image_1",   # Metallic-Roughness (Non-Color)
        "Image Texture.002": "Image_2",   # Normal (Non-Color)
    }
    relinked = []
    for material in bpy.data.materials:
        if not material.use_nodes or not material.node_tree:
            continue
        for node in material.node_tree.nodes:
            if node.type != "TEX_IMAGE":
                continue
            source_name = node_to_image.get(node.name)
            if source_name is None:
                continue
            replacement = restored_datablocks.get(source_name)
            if replacement is None:
                raise RuntimeError(f"Missing restored image {source_name} for node {node.name}")
            node.image = replacement
            if node.image.size[0] <= 0 or node.image.size[1] <= 0:
                raise RuntimeError(f"Relinked texture has zero dimensions: {material.name}/{node.name}")
            relinked.append({
                "material": material.name,
                "node": node.name,
                "source_image": source_name,
                "blender_image": node.image.name
            })

    required_node_map = {
        "Image Texture": "Image_0",
        "Image Texture.001": "Image_1",
        "Image Texture.002": "Image_2",
    }
    for node_name, image_name in required_node_map.items():
        if not any(item["node"] == node_name and item["source_image"] == image_name for item in relinked):
            raise RuntimeError(f"V18 PBR texture node was not relinked: {node_name} -> {image_name}")
    # Validate that the base-color image node is connected directly to Principled BSDF,
    # while the other two texture nodes are retained in the original roughness/normal graph.
    material = next((m for m in bpy.data.materials if m.name == "Material_0"), None)
    if material is None or not material.use_nodes:
        raise RuntimeError("V18 source PBR material Material_0 is missing")
    links = material.node_tree.links
    def has_link(from_node_name, to_node_name, to_socket_name):
        return any(
            link.from_node.name == from_node_name
            and link.to_node.name == to_node_name
            and link.to_socket.name == to_socket_name
            for link in links
        )
    if not has_link("Image Texture", "Principled BSDF", "Base Color"):
        raise RuntimeError("V18 Base Color texture is not connected to Principled BSDF")
    if not has_link("Image Texture.001", "Separate Color", "Color"):
        raise RuntimeError("V18 Metallic-Roughness texture is not connected to Separate Color")
    if not has_link("Image Texture.002", "Normal Map", "Color"):
        raise RuntimeError("V18 Normal texture is not connected to Normal Map")
    return {"source_glb": str(source_path), "restored_images": restored, "relinked_nodes": relinked}


def clay_material():
    material = bpy.data.materials.new("REVIEW | neutral anatomy clay V2")
    material.diffuse_color = (0.16, 0.18, 0.16, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (0.16, 0.18, 0.16, 1.0)
    shader.inputs["Roughness"].default_value = 0.82
    return material


def main():
    args = parse_args()
    source_blend = Path(args.source_blend).resolve()
    source_manifest_path = Path(args.source_manifest).resolve()
    source_license_path = Path(args.source_license).resolve()
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)

    for path in (source_blend, source_manifest_path, source_license_path):
        if not path.is_file() or path.stat().st_size < 100:
            raise RuntimeError(f"Missing or empty V18 source file: {path}")

    v18_manifest = json.loads(source_manifest_path.read_text(encoding="utf-8"))
    license_text = source_license_path.read_text(encoding="utf-8")
    if "CC0 1.0 Universal" not in license_text:
        raise RuntimeError("The preserved deer source licence could not be verified")

    source_sha256 = hashlib.sha256(source_blend.read_bytes()).hexdigest()

    # Open the preserved V18 scene lineage. V2.7 reconstructs V2.5/V2.6 anatomy
    # mathematically from untouched V18 vertices, then applies the measured
    # proportion scale and local upper-shoulder width correction.
    bpy.ops.wm.open_mainfile(filepath=str(source_blend))
    bpy.context.view_layer.update()
    texture_restore = restore_source_glb_textures(args.source_glb, output)

    root = bpy.data.objects.get("Thornhelm_Root")
    source = bpy.data.objects.get("deer")
    old_lod = bpy.data.objects.get("deer.001")
    if root is None or source is None or old_lod is None:
        raise RuntimeError("V18 scene contract failed: Thornhelm_Root, deer or deer.001 is missing")
    if source.type != "MESH" or source.parent != root:
        raise RuntimeError("V18 high-detail deer is not parented to Thornhelm_Root")
    if abs(root.rotation_euler.x + math.pi / 2.0) > 0.02:
        raise RuntimeError("V18 root transform changed; refusing to guess coordinate axes")

    source_world = source.matrix_world.copy()
    src_min, src_max, src_dims = world_bounds(source)
    if not (
        0.55 <= src_dims.x <= 0.63
        and 1.65 <= src_dims.y <= 1.75
        and 1.50 <= src_dims.z <= 1.63
    ):
        raise RuntimeError(
            "V18 native world dimensions do not match the inspected scene: "
            f"x={src_dims.x:.4f}, y={src_dims.y:.4f}, z={src_dims.z:.4f}"
        )
    source_triangles = triangle_count(source)
    lod_source_min, lod_source_max, lod_source_dims = world_bounds(old_lod)

    # Estimate withers height from a fixed anatomical mask on the untouched
    # optimized V18 LOD, excluding the head and provisional crown.
    source_lod_world = old_lod.matrix_world.copy()
    withers_height_samples = []
    for vertex in old_lod.data.vertices:
        point = source_lod_world @ vertex.co
        if abs(point.x) <= 0.20 and -0.25 <= point.z <= 0.10 and 0.70 <= point.y <= 1.30:
            withers_height_samples.append(float(point.y))
    if len(withers_height_samples) < 100:
        raise RuntimeError(
            "The V18 withers-height measurement mask contains too few vertices: "
            f"{len(withers_height_samples)}"
        )
    withers_height_samples.sort()
    withers_index = min(
        len(withers_height_samples) - 1,
        int(round((len(withers_height_samples) - 1) * 0.95))
    )
    withers_height_before_m = withers_height_samples[withers_index]
    withers_height_after_m = withers_height_before_m * THORNHELM_V27_SCALE
    body_length_after_m = lod_source_dims.z * THORNHELM_V27_SCALE

    if abs(withers_height_after_m - THORNHELM_TARGET_WITHERS_HEIGHT_M) > 0.03:
        raise RuntimeError(
            "V2.7 uniform scale does not bring the withers close to the provisional target: "
            f"{withers_height_after_m:.4f} m"
        )
    if abs(body_length_after_m - THORNHELM_TARGET_BODY_LENGTH_M) > 0.02:
        raise RuntimeError(
            "V2.7 uniform scale does not bring the body length close to the provisional target: "
            f"{body_length_after_m:.4f} m"
        )

    scene = bpy.context.scene
    review_collection = bpy.data.collections.get("REVIEW | lighting and stage")
    nature_collection = bpy.data.collections.get("THORNHELM | living roots and leaves")
    export_collection = bpy.data.collections.get("EXPORT | optimized Thornhelm LOD0")
    if review_collection is None or nature_collection is None or export_collection is None:
        raise RuntimeError("V18 review, nature or export collection is missing")

    # Preserve earlier candidate meshes in the .blend for version comparison,
    # but hide the visible V2.5 LOD so it cannot z-fight or contaminate V2.6 renders.
    for previous_name in (
        "Thornhelm | chest shoulder V2.5 high-detail sculpt",
        "Thornhelm | chest shoulder V2.5 textured LOD0",
        "Thornhelm | forequarter V2.6 high-detail sculpt",
        "Thornhelm | forequarter V2.6 textured LOD0",
    ):
        previous = bpy.data.objects.get(previous_name)
        if previous is not None:
            previous.hide_render = True
            previous.hide_set(True)

    # Keep all original V18 content in the editable file, but hide it from this
    # anatomy-only review. Nothing is deleted from the source scene.
    source.hide_render = True
    source.hide_set(True)
    old_lod.hide_render = True
    old_lod.hide_set(True)
    nature_collection.hide_render = True
    nature_collection.hide_viewport = True
    for obj in nature_collection.objects:
        obj.hide_render = True
        obj.hide_set(True)

    stage_collection = bpy.data.collections.new("STAGE 2 V2.7 | body proportion calibration")
    scene.collection.children.link(stage_collection)

    # Duplicate the untouched 745k high-detail deer; retain its exact parent,
    # local transform, world transform, UVs and original PBR material slots.
    high = source.copy()
    high.data = source.data.copy()
    high.name = "Thornhelm | proportions V2.7 high-detail sculpt"
    stage_collection.objects.link(high)
    high.parent = root
    high.matrix_parent_inverse = source.matrix_parent_inverse.copy()
    high.matrix_world = source_world.copy()
    high.hide_render = True
    high.hide_set(True)

    # Work in the verified V18 WORLD space: X = width, Y = height, Z = body length.
    # The high-level deer shape is strengthened subtly without inflating the lower limbs.
    world_matrix = high.matrix_world.copy()
    inverse_world = world_matrix.inverted()
    for vertex in high.data.vertices:
        point = world_matrix @ vertex.co
        x, y, z = point.x, point.y, point.z

        # Reconstruct V2.5/V2.6 from the untouched V18 point, then apply
        # V2.7 proportion calibration. No prior deformed mesh is re-deformed.
        new_point = Vector(deform_v27(x, y, z))
        vertex.co = inverse_world @ new_point

    high.data.update()
    for polygon in high.data.polygons:
        polygon.use_smooth = True

    # Build LOD0 from the exact, already-textured V18 optimized mesh.
    # Applying the same world-space silhouette deformation to this mesh preserves
    # its proven UV set, packed PBR bindings and game-ready topology.
    low = old_lod.copy()
    low.data = old_lod.data.copy()
    low.name = "Thornhelm | proportions V2.7 textured LOD0"
    export_collection.objects.link(low)
    low.parent = root
    low.matrix_parent_inverse = old_lod.matrix_parent_inverse.copy()
    low.matrix_world = old_lod.matrix_world.copy()
    low.hide_render = False
    low.hide_set(False)

    low_world = low.matrix_world.copy()
    low_inverse = low_world.inverted()
    displacement_samples = []
    affected_regions = {
        name: {"before": [], "after": [], "displacement": []}
        for name in (
            "forequarter_shoulder",
            "hindquarter",
            "lower_chest",
            "thoracic_barrel",
            "brisket_projection",
            "neck_transition",
            "scapular_dome",
            "scapular_crest",
            "foreleg_transition",
            "proportion_shoulder_width",
        )
    }
    refinement_samples = {
        name: {"lateral": [], "vertical": [], "longitudinal": [], "displacement": []}
        for name in ("scapular_dome", "scapular_crest", "foreleg_transition")
    }
    incremental_displacement_samples = []
    proportion_samples = {"lateral": [], "vertical": [], "longitudinal": [], "displacement": []}
    for vertex in low.data.vertices:
        point = low_world @ vertex.co
        x, y, z = point.x, point.y, point.z
        weights = deformation_weights(x, y, z)

        # Keep the V2.6 forequarter refinement separately measurable after
        # the V2.7 uniform scale has been applied.
        v25_point = Vector(tuple(value * THORNHELM_V27_SCALE for value in deform_v25(x, y, z)))
        v26_point = Vector(tuple(value * THORNHELM_V27_SCALE for value in deform_v26(x, y, z)))
        incremental = v26_point - v25_point
        incremental_displacement_samples.append(incremental.length)

        # The shape-only sample excludes global scale; this reports anatomy
        # and local shoulder sculpt changes in the original source metre units.
        shape_point = Vector(deform_v27_shape(x, y, z))
        new_point = Vector(deform_v27(x, y, z))
        shoulder_delta = new_point - v26_point
        side = 1.0 if x >= 0.0 else -1.0
        if weights["proportion_shoulder"] >= 0.15:
            proportion_samples["lateral"].append(side * shoulder_delta.x)
            proportion_samples["vertical"].append(shoulder_delta.y)
            proportion_samples["longitudinal"].append(shoulder_delta.z)
            proportion_samples["displacement"].append(shoulder_delta.length)

        for name in ("scapular_dome", "scapular_crest", "foreleg_transition"):
            weight = weights[name]
            if weight >= 0.15:
                samples = refinement_samples[name]
                samples["lateral"].append(side * incremental.x)
                samples["vertical"].append(incremental.y)
                samples["longitudinal"].append(incremental.z)
                samples["displacement"].append(incremental.length)

        displacement = (shape_point - point).length
        displacement_samples.append(displacement)
        for name, weight, threshold in (
            ("forequarter_shoulder", weights["shoulder_mass"], 0.15),
            ("hindquarter", weights["hindquarter_mass"], 0.15),
            ("lower_chest", weights["chest_under"], 0.15),
            ("thoracic_barrel", weights["thoracic_barrel"], 0.15),
            ("brisket_projection", weights["brisket_projection"], 0.15),
            ("neck_transition", weights["neck_blend"], 0.15),
            ("scapular_dome", weights["scapular_dome"], 0.15),
            ("scapular_crest", weights["scapular_crest"], 0.15),
            ("foreleg_transition", weights["foreleg_transition"], 0.15),
            ("proportion_shoulder_width", weights["proportion_shoulder"], 0.15),
        ):
            if weight >= threshold:
                affected_regions[name]["before"].append(tuple(point))
                affected_regions[name]["after"].append(tuple(shape_point))
                affected_regions[name]["displacement"].append(displacement)
        vertex.co = low_inverse @ new_point
    low.data.update()

    if not displacement_samples:
        raise RuntimeError("The LOD0 mesh contains no vertices for silhouette QA")
    displacement_sorted = sorted(displacement_samples)
    def percentile(sorted_values, fraction):
        index = min(len(sorted_values) - 1, max(0, int(round((len(sorted_values) - 1) * fraction))))
        return sorted_values[index]
    def region_width_delta(region_name):
        region = affected_regions[region_name]
        if len(region["before"]) < 2 or len(region["after"]) < 2:
            raise RuntimeError(f"Not enough vertices to measure anatomy region: {region_name}")
        before = region["before"]
        after = region["after"]
        displacement = region["displacement"]
        before_width = max(point[0] for point in before) - min(point[0] for point in before)
        after_width = max(point[0] for point in after) - min(point[0] for point in after)
        return {
            "vertices": len(before),
            "before_width_m": round(before_width, 6),
            "after_width_m": round(after_width, 6),
            "delta_m": round(after_width - before_width, 6),
            "mean_vertex_displacement_m": round(sum(displacement) / len(displacement), 6),
            "max_vertex_displacement_m": round(max(displacement), 6),
            "mean_vertical_shift_m": round(sum(after[i][1] - before[i][1] for i in range(len(before))) / len(before), 6),
            "mean_longitudinal_shift_m": round(sum(after[i][2] - before[i][2] for i in range(len(before))) / len(before), 6),
        }
    def refinement_summary(name):
        samples = refinement_samples[name]
        if not samples["lateral"]:
            raise RuntimeError(f"No vertices sampled for V2.6 refinement region: {name}")
        count = len(samples["lateral"])
        return {
            "sample_count": count,
            "mean_lateral_offset_m": round(sum(samples["lateral"]) / count, 6),
            "mean_vertical_offset_m": round(sum(samples["vertical"]) / count, 6),
            "mean_longitudinal_offset_m": round(sum(samples["longitudinal"]) / count, 6),
            "mean_displacement_m": round(sum(samples["displacement"]) / count, 6),
            "max_displacement_m": round(max(samples["displacement"]), 6),
        }

    forequarter_refinement = {
        name: refinement_summary(name)
        for name in ("scapular_dome", "scapular_crest", "foreleg_transition")
    }
    if not proportion_samples["lateral"]:
        raise RuntimeError("No V2.7 upper-shoulder vertices were sampled")
    proportion_count = len(proportion_samples["lateral"])
    proportion_shoulder_summary = {
        "sample_count": proportion_count,
        "mean_lateral_offset_m": round(sum(proportion_samples["lateral"]) / proportion_count, 6),
        "mean_vertical_offset_m": round(sum(proportion_samples["vertical"]) / proportion_count, 6),
        "mean_longitudinal_offset_m": round(sum(proportion_samples["longitudinal"]) / proportion_count, 6),
        "mean_displacement_m": round(sum(proportion_samples["displacement"]) / proportion_count, 6),
        "max_displacement_m": round(max(proportion_samples["displacement"]), 6),
    }
    if proportion_count < 100:
        raise RuntimeError("V2.7 shoulder proportion field has too few LOD0 samples")
    if proportion_shoulder_summary["mean_lateral_offset_m"] < 0.008:
        raise RuntimeError("V2.7 shoulder width correction is below the 8 mm mean-offset target")
    if proportion_shoulder_summary["max_displacement_m"] > 0.050:
        raise RuntimeError("V2.7 shoulder width correction exceeds the 50 mm local limit")

    max_incremental_displacement = max(incremental_displacement_samples)
    if max_incremental_displacement > 0.010:
        raise RuntimeError(
            "V2.6 incremental forequarter deformation exceeded the 10 mm refinement budget: "
            f"{max_incremental_displacement:.6f} m"
        )
    if forequarter_refinement["scapular_dome"]["mean_lateral_offset_m"] < 0.0015:
        raise RuntimeError("Scapular dome refinement is below the 1.5 mm outward-offset threshold")
    if forequarter_refinement["scapular_crest"]["mean_vertical_offset_m"] < 0.0010:
        raise RuntimeError("Scapular crest lift is below the 1.0 mm vertical-offset threshold")
    if forequarter_refinement["foreleg_transition"]["mean_lateral_offset_m"] > -0.0008:
        raise RuntimeError("Foreleg-root taper is below the 0.8 mm inward-offset threshold")

    silhouette_deformation = {
        "vertex_count": len(displacement_samples),
        "mean_displacement_m": round(sum(displacement_samples) / len(displacement_samples), 6),
        "p95_displacement_m": round(percentile(displacement_sorted, 0.95), 6),
        "max_displacement_m": round(max(displacement_samples), 6),
        "vertices_over_1mm": sum(value > 0.001 for value in displacement_samples),
        "vertices_over_10mm": sum(value > 0.010 for value in displacement_samples),
        "regions": {
            name: region_width_delta(name)
            for name in affected_regions
        },
    }
    if silhouette_deformation["mean_displacement_m"] < 0.001:
        raise RuntimeError("Silhouette deformation is too small to be measurable at mesh scale")
    if silhouette_deformation["p95_displacement_m"] < 0.005:
        raise RuntimeError("Silhouette deformation did not reach the minimum review threshold")
    if silhouette_deformation["max_displacement_m"] > 0.075:
        raise RuntimeError("Silhouette deformation exceeded the 50 mm safety limit")
    if silhouette_deformation["regions"]["forequarter_shoulder"]["mean_vertex_displacement_m"] < 0.012:
        raise RuntimeError("Forequarter shoulder anatomy change is below the 12 mm review threshold")
    if silhouette_deformation["regions"]["thoracic_barrel"]["mean_vertex_displacement_m"] < 0.010:
        raise RuntimeError("Thoracic barrel anatomy change is below the 10 mm review threshold")
    if silhouette_deformation["regions"]["brisket_projection"]["mean_vertical_shift_m"] > -0.010:
        raise RuntimeError("Brisket lower-chest drop is below the 10 mm review threshold")
    if silhouette_deformation["regions"]["brisket_projection"]["mean_longitudinal_shift_m"] < 0.005:
        raise RuntimeError("Brisket forward projection is below the 5 mm review threshold")
    if silhouette_deformation["regions"]["hindquarter"]["delta_m"] < 0.005:
        raise RuntimeError("Hindquarter width change is below the 5 mm review threshold")

    for polygon in low.data.polygons:
        polygon.use_smooth = True

    source_lod_topology = mesh_topology_stats(old_lod.data)
    output_lod_topology = mesh_topology_stats(low.data)
    topology_preserved = source_lod_topology == output_lod_topology
    if not topology_preserved:
        raise RuntimeError("Silhouette deformation unexpectedly changed V18 LOD topology")
    low_min, low_max, low_dims = world_bounds(low)
    triangles = triangle_count(low)
    if not (25000 <= triangles <= 45000):
        raise RuntimeError(f"Preserved V18 textured LOD falls outside the approved triangle band: {triangles}")
    if not (2.45 <= low_dims.y <= 2.65 and 2.25 <= low_dims.z <= 2.45):
        raise RuntimeError(
            "V2.7 proportion calibration broke the provisional metre-scale target gate: "
            f"x={low_dims.x:.4f}, y={low_dims.y:.4f}, z={low_dims.z:.4f}"
        )

    # Use V18's existing world, lights, floor, resolution and the exact review
    # camera framing used for the accepted V18 renders.
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = max(30, min(100, int(args.render_scale * 100)))
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    original_exposure = scene.view_settings.exposure
    scene.view_settings.exposure = -0.35

    # The new low mesh is a direct data copy of the textured V18 LOD.
    original_materials = [slot.material for slot in low.material_slots]
    if not original_materials or any(material is None for material in original_materials):
        raise RuntimeError("The copied V18 LOD material slots are missing")
    image_nodes = [
        node for material in original_materials if material.use_nodes
        for node in material.node_tree.nodes
        if node.type == "TEX_IMAGE" and node.image is not None
        and node.image.size[0] > 0 and node.image.size[1] > 0
    ]
    if len(image_nodes) < 3:
        raise RuntimeError(
            "The copied V18 LOD does not expose three valid, restored PBR image nodes: "
            f"found {len(image_nodes)}, expected at least 3"
        )
    lod_uv_names = set(low.data.uv_layers.keys())
    if not lod_uv_names:
        raise RuntimeError("The copied V18 textured LOD has no UV layers")
    clay = clay_material()
    # Temporarily assign clay to the duplicated review mesh only. This is more
    # reliable than a view-layer override in headless Eevee; original V18 PBR
    # material datablocks remain untouched and are restored before GLB export.
    view_layer = bpy.context.view_layer
    low.data.materials.clear()
    low.data.materials.append(clay)

    width, height, depth = low_dims.x, low_dims.y, low_dims.z
    target = (0.0, height * 0.52, 0.0)
    span = max(width, height, depth)
    render_view(
        scene, "Review | V2 hero three-quarter",
        (width * 2.35, height * 1.30, depth * 1.85),
        target, output / "thornhelm_blockout_hero.png", False, span * 1.75
    )
    render_view(
        scene, "Review | V2 side orthographic",
        (width * 3.5, height * 0.55, 0.0),
        target, output / "thornhelm_blockout_side.png", True, height * 1.48
    )
    render_view(
        scene, "Review | V2 front orthographic",
        (0.0, height * 0.75, depth * 3.6),
        target, output / "thornhelm_blockout_front.png", True, height * 1.48
    )
    render_view(
        scene, "Review | V2 rear orthographic",
        (0.0, height * 0.75, -depth * 3.6),
        target, output / "thornhelm_blockout_back.png", True, height * 1.48
    )

    # Restore the original V18 PBR material slots before textured rendering and GLB export.
    low.data.materials.clear()
    for original_material in original_materials:
        low.data.materials.append(original_material)

    # Pack source images and emit node/link diagnostics so missing source paths
    # or disconnected texture nodes are visible in the CI log.
    image_diagnostics = []
    for image in bpy.data.images:
        entry = {
            "name": image.name,
            "filepath": image.filepath,
            "size": list(image.size),
            "packed_before": image.packed_file is not None
        }
        try:
            if image.size[0] > 0 and image.size[1] > 0 and image.packed_file is None:
                image.pack()
        except Exception as exc:
            entry["pack_error"] = str(exc)
        entry["packed_after"] = image.packed_file is not None
        image_diagnostics.append(entry)

    material_diagnostics = []
    for material in original_materials:
        links = []
        if material.use_nodes and material.node_tree:
            for link in material.node_tree.links:
                links.append({
                    "from": link.from_node.name,
                    "from_type": link.from_node.type,
                    "from_socket": link.from_socket.name,
                    "to": link.to_node.name,
                    "to_type": link.to_node.type,
                    "to_socket": link.to_socket.name
                })
        material_diagnostics.append({
            "name": material.name,
            "use_nodes": material.use_nodes,
            "nodes": [
                {
                    "name": node.name,
                    "type": node.type,
                    "image": node.image.name if node.type == "TEX_IMAGE" and node.image else None
                }
                for node in (material.node_tree.nodes if material.use_nodes and material.node_tree else [])
            ],
            "links": links
        })
    print("THORNHELM_PBR_IMAGE_DIAGNOSTICS=" + json.dumps(image_diagnostics, ensure_ascii=False))
    print("THORNHELM_PBR_MATERIAL_DIAGNOSTICS=" + json.dumps(material_diagnostics, ensure_ascii=False))

    scene.view_settings.exposure = original_exposure
    render_view(
        scene, "Review | V2.1 textured hero",
        (width * 2.35, height * 1.30, depth * 1.85),
        target, output / "thornhelm_blockout_textured.png", False, span * 1.75
    )

    bpy.ops.object.select_all(action="DESELECT")
    low.hide_render = False
    low.hide_set(False)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low

    glb_path = output / "thornhelm_blockout.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_yup=False,
        export_apply=True,
        export_image_format="AUTO",
        export_draco_mesh_compression_enable=False
    )
    exported_glb_bytes = glb_path.read_bytes()
    if exported_glb_bytes[:4] != b"glTF":
        raise RuntimeError("The exported GLB has an invalid header")
    exported_json_length, exported_json_type = struct.unpack_from("<II", exported_glb_bytes, 12)
    if exported_json_type != 0x4E4F534A:
        raise RuntimeError("The exported GLB has no JSON chunk")
    exported_glb_json = json.loads(
        exported_glb_bytes[20:20 + exported_json_length].decode("utf-8").rstrip(" \0")
    )
    exported_primitive = exported_glb_json["meshes"][0]["primitives"][0]
    exported_vertex_count = exported_glb_json["accessors"][
        exported_primitive["attributes"]["POSITION"]
    ]["count"]
    exported_index_count = exported_glb_json["accessors"][exported_primitive["indices"]]["count"]
    if exported_index_count // 3 != triangles:
        raise RuntimeError("The GLB exporter changed the LOD0 triangle count")

    # Preserve all textures inside the editable Blender project.
    for image in bpy.data.images:
        try:
            image.pack()
        except Exception:
            pass

    blend_path = output / "thornhelm_blockout.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    shutil.copy2(source_manifest_path, output / "GRAB3D_SOURCE_MANIFEST.json")
    shutil.copy2(source_license_path, output / "GRAB3D_LICENSE.txt")

    triangles = triangle_count(low)
    manifest = {
        "asset": "Thornhelm — V18-native body proportion calibration V2.7",
        "pipeline_version": "THORNHELM_STAGE2_PROPORTION_CALIBRATION_V2P7",
        "source_glb_sha256": hashlib.sha256(Path(args.source_glb).read_bytes()).hexdigest(),
        "source_texture_restore": texture_restore,
        "stage": "STAGE_2_BODY_PROPORTION_CALIBRATION",
        "anatomy_focus": {
            "baseline": "V2.6 forequarter anatomy blockout accepted for its review gate. V2.7 calibrates the too-small V18-derived body against the provisional metre-scale design targets before head detailing.",
            "incremental_regions": ["uniform 1.50x hoof-ground proportion scale", "upper-shoulder width correction", "withers-height and body-length calibration"],
            "carried_forward_regions": ["V2.5 thoracic barrel and brisket", "V2.6 scapular dome", "V2.6 scapular crest", "V2.6 foreleg-root transition"],
            "preserved_regions": ["head and provisional crown receive only uniform global scaling", "hindquarter shape", "lower-leg shape", "nature accessory collection"],
            "sculpt_intent": "approach the provisional 1.55 m withers, 2.35 m body length and 0.75 m shoulder span; defer the larger final crown to its dedicated antler stage",
        },
        "status": "generated_review_required",
        "not_final_art": True,
        "input_working_scene_sha256": source_sha256,
        "source_scene_lineage": "Preserved V18 scene lineage; untouched V18 high-detail source and original textured V18 LOD are the geometry inputs. V2.5 and V2.6 anatomy are reconstructed from untouched V18 coordinates, followed by the V2.7 local upper-shoulder correction and uniform 1.50x hoof-ground scale. No previously deformed candidate mesh is used as the geometry base.",
        "source_asset": v18_manifest.get("source_asset", {}),
        "source_mesh_triangles": source_triangles,
        "source_dimensions_m": {
            "x": round(lod_source_dims.x, 4),
            "y": round(lod_source_dims.y, 4),
            "z": round(lod_source_dims.z, 4)
        },
        "high_detail_source_dimensions_m": {
            "x": round(src_dims.x, 4),
            "y": round(src_dims.y, 4),
            "z": round(src_dims.z, 4)
        },
        "silhouette_dimensions_m": {
            "x": round(low_dims.x, 4),
            "y": round(low_dims.y, 4),
            "z": round(low_dims.z, 4)
        },
        "triangle_count": triangles,
        "silhouette_deformation": silhouette_deformation,
        "forequarter_refinement": {
            **forequarter_refinement,
            "max_incremental_displacement_m": round(max_incremental_displacement, 6),
            "design_limits": {
                "scapular_dome_peak_outward_m": 0.006 * THORNHELM_V27_SCALE,
                "scapular_crest_peak_upward_m": 0.004 * THORNHELM_V27_SCALE,
                "foreleg_transition_peak_inward_m": 0.006 * THORNHELM_V27_SCALE,
                "foreleg_transition_peak_longitudinal_m": -0.003 * THORNHELM_V27_SCALE,
                "max_incremental_displacement_m": 0.010
            }
        },
        "proportion_calibration": {
            "scale_factor": THORNHELM_V27_SCALE,
            "measurement_tolerances_m": {
                "withers_height": 0.03,
                "nose_to_rump_body_length": 0.02,
                "sampled_forequarter_width": THORNHELM_TARGET_SHOULDER_WIDTH_TOLERANCE_M
            },
            "scale_origin_world_m": [0.0, 0.0, 0.0],
            "hoof_ground_origin_preserved": True,
            "additional_upper_shoulder_width_multiplier": 1.10,
            "additional_upper_shoulder_width_field": proportion_shoulder_summary,
            "measurements": {
                "withers_height": {
                    "before_m": round(withers_height_before_m, 6),
                    "after_m": round(withers_height_after_m, 6),
                    "target_m": THORNHELM_TARGET_WITHERS_HEIGHT_M,
                    "sample_count": len(withers_height_samples),
                    "percentile": 0.95,
                    "sampling_region": "untouched V18 LOD: |X|<=0.20 m, -0.25<=Z<=0.10 m, 0.70<=Y<=1.30 m"
                },
                "nose_to_rump_body_length": {
                    "before_m": round(lod_source_dims.z, 6),
                    "after_m": round(low_dims.z, 6),
                    "target_m": THORNHELM_TARGET_BODY_LENGTH_M
                },
                "sampled_forequarter_width": {
                    "before_m": round(silhouette_deformation["regions"]["forequarter_shoulder"]["before_width_m"] * THORNHELM_V27_SCALE, 6),
                    "after_m": round(silhouette_deformation["regions"]["forequarter_shoulder"]["after_width_m"] * THORNHELM_V27_SCALE, 6),
                    "target_m": THORNHELM_TARGET_SHOULDER_WIDTH_M,
                    "tolerance_m": THORNHELM_TARGET_SHOULDER_WIDTH_TOLERANCE_M,
                    "within_provisional_tolerance": abs(
                        silhouette_deformation["regions"]["forequarter_shoulder"]["after_width_m"] * THORNHELM_V27_SCALE
                        - THORNHELM_TARGET_SHOULDER_WIDTH_M
                    ) <= THORNHELM_TARGET_SHOULDER_WIDTH_TOLERANCE_M,
                    "measurement_note": "Same forequarter shoulder vertex mask as V2.6; a masked anatomy sample, not the complete character bounding-box width. A 0.04 m blockout tolerance is used because this provisional regional mask is not a full-body bounding-box measurement and player/Zephyra scale comparison has not yet been completed."
                },
                "current_source_crown_height": {
                    "before_m": round(lod_source_dims.y, 6),
                    "after_m": round(low_dims.y, 6),
                    "target_m": THORNHELM_TARGET_ANTLER_TIP_HEIGHT_M,
                    "remaining_vertical_extension_m": round(max(0.0, THORNHELM_TARGET_ANTLER_TIP_HEIGHT_M - low_dims.y), 6),
                    "measurement_note": "The source crown is provisional. Final antler height and span are redesigned in the dedicated living-wood antler stage."
                }
            }
        },
        "mesh_object_count": 1,
        "material_count": len([material for material in original_materials if material is not None]),
        "pbr_texture_count": len(image_nodes),
        "uv_layers_used": sorted(lod_uv_names),
        "silhouette_adjustments": {
            "applied": True,
            "method": "V2.5/V2.6 anatomy reconstructed from untouched V18 world coordinates; V2.7 adds local upper-shoulder width correction and uniform 1.50x hoof-ground scaling on independent V18-derived copies",
            "proportion_scale_factor": THORNHELM_V27_SCALE,
            "additional_upper_shoulder_width_multiplier": 1.10,
            "forequarter_shoulder_width_peak": 1.100,
            "thoracic_barrel_width_peak": 1.030,
            "hindquarter_baseline_width_peak": 1.048,
            "neck_transition_baseline_width_peak": 1.025,
            "lower_chest_vertical_change_m": -0.027,
            "brisket_additional_vertical_change_m": -0.012,
            "brisket_forward_projection_m": 0.015,
            "scapular_dome_peak_outward_m": 0.006,
            "scapular_crest_peak_upward_m": 0.004,
            "foreleg_transition_peak_inward_m": 0.006,
            "foreleg_transition_peak_longitudinal_m": -0.003,
            "proportion_scale_applied": True,
            "hoof_ground_origin_preserved": True,
            "upper_shoulder_proportion_correction_applied": True,
            "untouched_v18_source_preserved": True,
            "v18_accessory_collection_preserved_and_hidden_for_anatomy_review": True,
            "new_lod0_derived_from_original_textured_v18_lod": True
        },
        "coordinate_contract": {
            "up": "+Y",
            "forward": "+Z",
            "unit": "metre",
            "root_transform": "Preserved from the approved V18 Blender scene; no automatic axis rotation"
        },
        "rigging": {"present": False, "animation_clips": []},
        "renders": [
            "thornhelm_blockout_hero.png",
            "thornhelm_blockout_front.png",
            "thornhelm_blockout_side.png",
            "thornhelm_blockout_back.png",
            "thornhelm_blockout_textured.png"
        ],
        "blend": {"file": blend_path.name, "bytes": blend_path.stat().st_size},
        "topology_integrity": {
            "source_v18_lod": source_lod_topology,
            "export_lod": output_lod_topology,
            "topology_preserved": topology_preserved,
            "quality_status": (
                "inherited_open_surface_requires_retopology_before_rigging"
                if not output_lod_topology["is_single_closed_shell"]
                else "single_closed_shell"
            ),
        },
        "glb": {
            "file": glb_path.name,
            "bytes": glb_path.stat().st_size,
            "valid_magic": exported_glb_bytes[:4] == b"glTF",
            "vertex_count": exported_vertex_count,
            "index_count": exported_index_count,
            "triangle_count": exported_index_count // 3,
            "exporter_vertex_deduplication": (
                int(silhouette_deformation["vertex_count"]) - int(exported_vertex_count)
            ),
        },
        "review_gate": "Review the calibrated withers, body length and sampled shoulder width in front, side, rear and three-quarter views before head identity sculpt. The current source crown remains provisional; final 3.05 m crown height and 1.85 m antler span belong to the dedicated living-wood antler stage.",
        "qa_status": "pending_final_technical_validation",
        "quality_note": "V2.7 is a proportion-calibration candidate, not final art. V2.6 forequarter anatomy is carried forward. The untouched V18 source objects, UVs and PBR data remain preserved; V2.5/V2.6 shaping is reconstructed mathematically from V18 coordinates, then the local upper-shoulder width correction and uniform 1.50x scale are applied. The 0.75 m shoulder width is still a provisional target and must be checked beside the player and Zephyra. The current source crown remains short of its provisional 3.05 m target; the living-wood antler stage must redesign both height and span. Retopology remains required before rigging; no rig, animation or runtime integration is created in this pass."
    }
    (output / "thornhelm_blockout_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print("THORNHELM_STAGE2_V2P7_QA_MANIFEST=" + json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
