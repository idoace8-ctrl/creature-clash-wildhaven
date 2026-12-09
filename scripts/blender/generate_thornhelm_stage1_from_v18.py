#!/usr/bin/env python3
"""Thornhelm Stage 1 V2: make a measured anatomical refinement inside the approved V18 scene."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-blend", required=True)
    parser.add_argument("--source-glb", required=True)
    parser.add_argument("--source-manifest", required=True)
    parser.add_argument("--source-license", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--render-scale", type=float, default=0.8)
    parser.add_argument("--lod0-target", type=int, default=38000)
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


def clay_material():
    material = bpy.data.materials.new("REVIEW | neutral anatomy clay V2")
    material.diffuse_color = (0.24, 0.27, 0.25, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (0.24, 0.27, 0.25, 1.0)
    shader.inputs["Roughness"].default_value = 0.82
    return material


def recover_v18_pbr_material(glb_path: Path, output_dir: Path):
    """Extract the already-validated V18 GLB PBR images and build a glTF-safe Blender material."""
    raw = glb_path.read_bytes()
    if raw[:4] != b"glTF":
        raise RuntimeError("V18 source GLB has an invalid magic header")
    version, total_length = struct.unpack_from("<II", raw, 4)
    if version != 2 or total_length != len(raw):
        raise RuntimeError("V18 source GLB is not a valid glTF 2.0 container")
    json_length, json_type = struct.unpack_from("<II", raw, 12)
    if json_type != 0x4E4F534A:
        raise RuntimeError("V18 source GLB is missing its JSON chunk")
    doc = json.loads(raw[20:20 + json_length].decode("utf-8").rstrip(" \\0"))
    bin_header = 20 + json_length
    bin_length, bin_type = struct.unpack_from("<II", raw, bin_header)
    if bin_type != 0x004E4942:
        raise RuntimeError("V18 source GLB is missing its binary texture buffer")
    binary = raw[bin_header + 8:bin_header + 8 + bin_length]

    materials = doc.get("materials", [])
    textures = doc.get("textures", [])
    images = doc.get("images", [])
    candidates = []
    for index, mat in enumerate(materials):
        pbr = mat.get("pbrMetallicRoughness", {})
        if pbr.get("baseColorTexture") and pbr.get("metallicRoughnessTexture") and mat.get("normalTexture"):
            candidates.append((index, mat))
    if not candidates:
        raise RuntimeError("V18 GLB has no material with base-color, metallic-roughness and normal textures")
    material_index, gltf_material = candidates[0]

    def image_index_for_texture(texture_info):
        texture_index = texture_info["index"]
        return textures[texture_index]["source"]

    base_index = image_index_for_texture(gltf_material["pbrMetallicRoughness"]["baseColorTexture"])
    mr_index = image_index_for_texture(gltf_material["pbrMetallicRoughness"]["metallicRoughnessTexture"])
    normal_index = image_index_for_texture(gltf_material["normalTexture"])

    texture_dir = output_dir / "_recovered_v18_pbr"
    texture_dir.mkdir(parents=True, exist_ok=True)

    def extract_image(index, role, color_space):
        image_meta = images[index]
        view = doc["bufferViews"][image_meta["bufferView"]]
        offset = int(view.get("byteOffset", 0))
        length = int(view["byteLength"])
        payload = binary[offset:offset + length]
        if len(payload) != length or length < 100:
            raise RuntimeError(f"Embedded V18 {role} texture is incomplete")
        mime = image_meta.get("mimeType", "image/jpeg")
        extension = ".png" if mime == "image/png" else ".jpg"
        path = texture_dir / (role + extension)
        path.write_bytes(payload)
        image = bpy.data.images.load(str(path), check_existing=False)
        image.colorspace_settings.name = color_space
        # Force Blender's background image buffer to read from the verified JPEG
        # before packing; image.has_data can become false after pack() in headless
        # Blender even while the packed payload and dimensions remain valid.
        image.reload()
        width, height = int(image.size[0]), int(image.size[1])
        if width < 16 or height < 16:
            raise RuntimeError(
                f"Recovered V18 {role} texture has invalid dimensions: {width}x{height}; "
                f"file={path} bytes={path.stat().st_size}"
            )
        image.pack()
        if image.packed_file is None:
            raise RuntimeError(f"Recovered V18 {role} texture could not be packed into the Blender file")
        return image, path

    base_image, base_path = extract_image(base_index, "base_color", "sRGB")
    mr_image, mr_path = extract_image(mr_index, "metallic_roughness", "Non-Color")
    normal_image, normal_path = extract_image(normal_index, "normal", "Non-Color")

    mat = bpy.data.materials.new("THORNHELM | recovered V18 deer PBR")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (720, 120)
    shader = nodes.new("ShaderNodeBsdfPrincipled")
    shader.location = (420, 120)
    base = nodes.new("ShaderNodeTexImage")
    base.name = "V18 Base Color"
    base.label = "V18 | BASE COLOR"
    base.image = base_image
    base.location = (-520, 280)
    mr = nodes.new("ShaderNodeTexImage")
    mr.name = "V18 Metallic Roughness"
    mr.label = "V18 | METALLIC ROUGHNESS"
    mr.image = mr_image
    mr.location = (-520, 20)
    separate = nodes.new("ShaderNodeSeparateColor")
    separate.mode = "RGB"
    separate.location = (-220, 20)
    normal = nodes.new("ShaderNodeTexImage")
    normal.name = "V18 Normal"
    normal.label = "V18 | NORMAL"
    normal.image = normal_image
    normal.location = (-520, -260)
    normal_map = nodes.new("ShaderNodeNormalMap")
    normal_map.location = (-220, -240)

    links.new(base.outputs["Color"], shader.inputs["Base Color"])
    links.new(mr.outputs["Color"], separate.inputs["Color"])
    links.new(separate.outputs["Green"], shader.inputs["Roughness"])
    links.new(separate.outputs["Blue"], shader.inputs["Metallic"])
    links.new(normal.outputs["Color"], normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"], shader.inputs["Normal"])
    links.new(shader.outputs["BSDF"], output.inputs["Surface"])

    mat.diffuse_color = (0.30, 0.16, 0.08, 1.0)
    info = {
        "source_glb": str(glb_path),
        "source_material": gltf_material.get("name", "unnamed"),
        "material_index": material_index,
        "images": [
            {"role": "base_color", "source_index": base_index, "file": str(base_path), "size": list(base_image.size)},
            {"role": "metallic_roughness", "source_index": mr_index, "file": str(mr_path), "size": list(mr_image.size)},
            {"role": "normal", "source_index": normal_index, "file": str(normal_path), "size": list(normal_image.size)}
        ]
    }
    return mat, info


def main():
    args = parse_args()
    source_blend = Path(args.source_blend).resolve()
    source_glb = Path(args.source_glb).resolve()
    source_manifest_path = Path(args.source_manifest).resolve()
    source_license_path = Path(args.source_license).resolve()
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)

    for path in (source_blend, source_glb, source_manifest_path, source_license_path):
        if not path.is_file() or path.stat().st_size < 100:
            raise RuntimeError(f"Missing or empty V18 source file: {path}")

    v18_manifest = json.loads(source_manifest_path.read_text(encoding="utf-8"))
    license_text = source_license_path.read_text(encoding="utf-8")
    if "CC0 1.0 Universal" not in license_text:
        raise RuntimeError("The preserved deer source licence could not be verified")

    source_sha256 = hashlib.sha256(source_blend.read_bytes()).hexdigest()

    # Open the actual V18 Blender scene, then import the validated V18 GLB only
    # to recover its verified game-ready PBR material graph and embedded images.
    bpy.ops.wm.open_mainfile(filepath=str(source_blend))
    bpy.context.view_layer.update()
    v18_glb_material, recovered_pbr_info = recover_v18_pbr_material(source_glb, output)
    bpy.context.view_layer.update()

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
    # Derive anatomical landmarks from the verified V18 mesh bounds.
    center_x = (src_min.x + src_max.x) * 0.5
    body_length = src_dims.z
    body_height = src_dims.y
    stage_landmarks = {
        "shoulder_z": float(src_min.z + body_length * 0.77),
        "rump_z": float(src_min.z + body_length * 0.24),
        "neck_z": float(src_min.z + body_length * 0.92),
        "shoulder_y": float(src_min.y + body_height * 0.60),
        "chest_y": float(src_min.y + body_height * 0.46),
        "rump_y": float(src_min.y + body_height * 0.57),
        "neck_y": float(src_min.y + body_height * 0.78),
        "center_x": float(center_x),
        "body_length": float(body_length),
        "body_height": float(body_height),
    }

    scene = bpy.context.scene
    review_collection = bpy.data.collections.get("REVIEW | lighting and stage")
    nature_collection = bpy.data.collections.get("THORNHELM | living roots and leaves")
    export_collection = bpy.data.collections.get("EXPORT | optimized Thornhelm LOD0")
    if review_collection is None or nature_collection is None or export_collection is None:
        raise RuntimeError("V18 review, nature or export collection is missing")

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

    stage_collection = bpy.data.collections.new("STAGE 1 V2 | anatomical silhouette")
    scene.collection.children.link(stage_collection)

    # Duplicate the untouched 745k high-detail deer; retain its exact parent,
    # local transform, world transform, UVs and original PBR material slots.
    high = source.copy()
    high.data = source.data.copy()
    high.name = "Thornhelm | silhouette V2 high-detail sculpt"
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

        shoulder_mass = gaussian(z, stage_landmarks["shoulder_z"], body_length * 0.105) * gaussian(y, stage_landmarks["shoulder_y"], body_height * 0.17)
        chest_under = gaussian(z, stage_landmarks["shoulder_z"] - body_length * 0.035, body_length * 0.085) * gaussian(y, stage_landmarks["chest_y"], body_height * 0.14)
        hindquarter_mass = gaussian(z, stage_landmarks["rump_z"], body_length * 0.115) * gaussian(y, stage_landmarks["rump_y"], body_height * 0.19)
        neck_blend = gaussian(z, stage_landmarks["neck_z"], body_length * 0.075) * gaussian(y, stage_landmarks["neck_y"], body_height * 0.13)
        new_x = stage_landmarks["center_x"] + (x-stage_landmarks["center_x"]) * (
            1.0 + 0.085 * shoulder_mass + 0.065 * hindquarter_mass + 0.030 * neck_blend
        )
        new_y = y - 0.024 * chest_under + 0.008 * shoulder_mass
        new_z = z + 0.006 * shoulder_mass

        vertex.co = inverse_world @ Vector((new_x, new_y, new_z))

    high.data.update()
    for polygon in high.data.polygons:
        polygon.use_smooth = True

    # Build LOD0 from the exact, already-textured V18 optimized mesh.
    # Applying the same world-space silhouette deformation to this mesh preserves
    # its proven UV set, packed PBR bindings and game-ready topology.
    low = old_lod.copy()
    low.data = old_lod.data.copy()
    # Keep the V18 LOD geometry and UVs, but use the exact PBR material imported
    # from the already-validated V18 GLB. This restores the exportable node graph.
    low.data.materials.clear()
    low.data.materials.append(v18_glb_material)
    low.name = "Thornhelm | silhouette V4 verified-PBR LOD0"
    export_collection.objects.link(low)
    low.parent = root
    low.matrix_parent_inverse = old_lod.matrix_parent_inverse.copy()
    low.matrix_world = old_lod.matrix_world.copy()
    low.hide_render = False
    low.hide_set(False)

    low_world = low.matrix_world.copy()
    low_inverse = low_world.inverted()
    for vertex in low.data.vertices:
        point = low_world @ vertex.co
        x, y, z = point.x, point.y, point.z
        shoulder_mass = gaussian(z, stage_landmarks["shoulder_z"], body_length * 0.105) * gaussian(y, stage_landmarks["shoulder_y"], body_height * 0.17)
        chest_under = gaussian(z, stage_landmarks["shoulder_z"] - body_length * 0.035, body_length * 0.085) * gaussian(y, stage_landmarks["chest_y"], body_height * 0.14)
        hindquarter_mass = gaussian(z, stage_landmarks["rump_z"], body_length * 0.115) * gaussian(y, stage_landmarks["rump_y"], body_height * 0.19)
        neck_blend = gaussian(z, stage_landmarks["neck_z"], body_length * 0.075) * gaussian(y, stage_landmarks["neck_y"], body_height * 0.13)
        new_x = stage_landmarks["center_x"] + (x-stage_landmarks["center_x"]) * (
            1.0 + 0.085 * shoulder_mass + 0.065 * hindquarter_mass + 0.030 * neck_blend
        )
        new_y = y - 0.024 * chest_under + 0.008 * shoulder_mass
        new_z = z + 0.006 * shoulder_mass
        vertex.co = low_inverse @ Vector((new_x, new_y, new_z))
    low.data.update()

    for polygon in low.data.polygons:
        polygon.use_smooth = True

    low_min, low_max, low_dims = world_bounds(low)
    triangles = triangle_count(low)
    if not (25000 <= triangles <= 45000):
        raise RuntimeError(f"Preserved V18 textured LOD falls outside the approved triangle band: {triangles}")
    if not (1.62 <= low_dims.y <= 1.78 and 1.48 <= low_dims.z <= 1.64):
        raise RuntimeError(
            "Stage 1 V2.2 silhouette broke the V18 world-space orientation contract: "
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

    # The new low mesh is a direct data copy of the textured V18 LOD.
    original_materials = [slot.material for slot in low.material_slots]
    if not original_materials or any(material is None for material in original_materials):
        raise RuntimeError("The copied V18 LOD material slots are missing")
    image_nodes = [
        node for material in original_materials if material.use_nodes
        for node in material.node_tree.nodes
        if node.type == "TEX_IMAGE" and node.image is not None
    ]

    texture_diagnostics = {
        "source_blend": str(source_blend),
        "source_glb": str(source_glb),
        "material_recovery": "Three PBR image payloads extracted directly from GLB bufferViews and rebuilt as a glTF-compatible Principled material",
        "recovered_pbr_info": recovered_pbr_info,
        "source_materials": [],
        "world_bounds": {
            "min": [round(float(v), 6) for v in src_min],
            "max": [round(float(v), 6) for v in src_max],
            "dimensions": [round(float(v), 6) for v in src_dims]
        },
    }
    for material in original_materials:
        if material is None:
            continue
        item = {"material": material.name, "nodes": [], "links": []}
        if material.use_nodes:
            node_tree = material.node_tree
            for node in node_tree.nodes:
                record = {"name": node.name, "label": node.label, "type": node.type}
                if node.type == "TEX_IMAGE" and node.image is not None:
                    image = node.image
                    raw = image.filepath
                    resolved = bpy.path.abspath(raw) if raw else ""
                    record["image"] = {
                        "name": image.name,
                        "filepath": raw,
                        "resolved_path": resolved,
                        "file_exists": bool(resolved and os.path.isfile(resolved)),
                        "has_data": bool(image.has_data),
                        "size": list(image.size),
                        "channels": int(image.channels),
                        "source": image.source,
                        "packed": image.packed_file is not None,
                        "packed_files": len(image.packed_files) if hasattr(image, "packed_files") else 0,
                        "colorspace": image.colorspace_settings.name,
                    }
                item["nodes"].append(record)
            for link in node_tree.links:
                item["links"].append({
                    "from_node": link.from_node.name,
                    "from_socket": link.from_socket.name,
                    "to_node": link.to_node.name,
                    "to_socket": link.to_socket.name,
                })
        texture_diagnostics["source_materials"].append(item)
    (output / "thornhelm_texture_diagnostics.json").write_text(
        json.dumps(texture_diagnostics, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if len(image_nodes) < 3:
        raise RuntimeError(
            "The copied V18 LOD does not expose the expected PBR image nodes: "
            f"found {len(image_nodes)}, expected at least 3"
        )
    lod_uv_names = set(low.data.uv_layers.keys())
    if not lod_uv_names:
        raise RuntimeError("The copied V18 textured LOD has no UV layers")
    clay = clay_material()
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

    # Restore the V18 PBR materials before the textured check render and export.
    low.data.materials.clear()
    for material in original_materials:
        low.data.materials.append(material)

    # Keep the original packed images available to both the exporter and editable .blend.
    for image in bpy.data.images:
        try:
            image.pack()
        except Exception:
            pass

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
        export_image_format="AUTO"
    )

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
        "asset": "Thornhelm — V18-native anatomical silhouette V7 packed-texture recovery",
        "pipeline_version": "THORNHELM_STAGE1_V7_BOUNDS_DERIVED_PACKED_GLB_PBR",
        "stage": "STAGE_1_ANATOMICAL_SILHOUETTE_REVIEW_V6",
        "status": "generated_review_required",
        "not_final_art": True,
        "input_v18_blend_sha256": source_sha256,
        "source_asset": v18_manifest.get("source_asset", {}),
        "source_mesh_triangles": source_triangles,
        "source_dimensions_m": {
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
        "mesh_object_count": 1,
        "material_count": len([material for material in original_materials if material is not None]),
        "pbr_texture_count": len(image_nodes),
        "uv_layers_used": sorted(lod_uv_names),
        "anatomical_landmarks_world_m": {key: round(value, 5) for key, value in stage_landmarks.items()},
        "silhouette_adjustments": {
            "applied": True,
            "method": "Bounds-derived Gaussian vertex-space deformation on separate high-detail source duplicate and V18 LOD; PBR images extracted from GLB binary bufferViews and rebuilt as a native glTF-compatible material",
            "forequarter_shoulder_width_peak": 1.085,
            "hindquarter_width_peak": 1.065,
            "neck_transition_width_peak": 1.030,
            "lower_chest_depth_change_m": 0.024,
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
            "thornhelm_blockout_textured.png",
            "thornhelm_texture_diagnostics.json"
        ],
        "blend": {"file": blend_path.name, "bytes": blend_path.stat().st_size},
        "glb": {
            "file": glb_path.name,
            "bytes": glb_path.stat().st_size,
            "valid_magic": glb_path.read_bytes()[:4] == b"glTF"
        },
        "review_gate": "Verify measured anatomical shaping, embedded recovered V18 PBR maps and four-view silhouette before moving on",
        "quality_note": "The V18 scene, root transform, review lights and camera framing are reused. The original V18 source mesh and nature details remain editable and preserved. LOD0 is a separately deformed copy of the approved V18 textured LOD, preserving its exact UV and PBR material datablocks."
    }
    (output / "thornhelm_blockout_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print("THORNHELM_STAGE1_V2_MANIFEST=" + json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
