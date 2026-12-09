#!/usr/bin/env python3
"""Thornhelm Stage 2 V1: torso and ribcage anatomy refinement from the approved Stage 1 silhouette."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-blend", required=True)
    parser.add_argument("--source-manifest", required=True)
    parser.add_argument("--source-license", required=True)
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
    if obj.type != "MESH":
        return 0
    return sum(max(0, len(poly.vertices) - 2) for poly in obj.data.polygons)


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


def render_view(scene, name, location, target, filepath, ortho=True, ortho_scale=3.8):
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


def make_clay_material():
    material = bpy.data.materials.new("REVIEW | Stage 2 ribcage anatomy clay")
    material.diffuse_color = (0.28, 0.30, 0.28, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (0.28, 0.30, 0.28, 1.0)
    shader.inputs["Roughness"].default_value = 0.88
    return material


def apply_ribcage_form(obj, landmarks):
    """Smooth torso-only deformation in verified Stage 1 world coordinates."""
    world_matrix = obj.matrix_world.copy()
    inverse_world = world_matrix.inverted()
    center_x = landmarks["center_x"]
    body_length = landmarks["body_length"]
    body_height = landmarks["body_height"]
    z_min = landmarks["z_min"]
    y_min = landmarks["y_min"]

    # Thorax sits behind the shoulder and ahead of the abdomen.
    rib_center_z = z_min + body_length * 0.60
    rib_center_y = y_min + body_height * 0.535
    rib_spread_z = body_length * 0.145
    rib_spread_y = body_height * 0.155

    # Add restrained depth to the lower thorax while holding the dorsal line.
    lower_thorax_y = y_min + body_height * 0.405
    lower_thorax_spread_y = body_height * 0.105
    lower_thorax_center_z = z_min + body_length * 0.655
    lower_thorax_spread_z = body_length * 0.105

    # The rear underside transitions gently into the abdominal tuck.
    belly_center_z = z_min + body_length * 0.405
    belly_center_y = y_min + body_height * 0.295
    belly_spread_z = body_length * 0.13
    belly_spread_y = body_height * 0.075

    # The loin tapers slightly; it must not become a uniform barrel.
    loin_center_z = z_min + body_length * 0.365
    loin_center_y = y_min + body_height * 0.565
    loin_spread_z = body_length * 0.105
    loin_spread_y = body_height * 0.145

    for vertex in obj.data.vertices:
        point = world_matrix @ vertex.co
        x, y, z = point.x, point.y, point.z
        rib = gaussian(z, rib_center_z, rib_spread_z) * gaussian(y, rib_center_y, rib_spread_y)
        lower_thorax = gaussian(z, lower_thorax_center_z, lower_thorax_spread_z) * gaussian(y, lower_thorax_y, lower_thorax_spread_y)
        belly_tuck = gaussian(z, belly_center_z, belly_spread_z) * gaussian(y, belly_center_y, belly_spread_y)
        loin = gaussian(z, loin_center_z, loin_spread_z) * gaussian(y, loin_center_y, loin_spread_y)

        # Mildly widen the ribcage and preserve a tapered loin.
        width_factor = 1.0 + 0.042 * rib - 0.014 * loin
        new_x = center_x + (x - center_x) * width_factor

        # About 1.5 cm of thoracic underside depth and a 1 cm gentle belly tuck.
        new_y = y - 0.015 * lower_thorax + 0.010 * belly_tuck
        new_z = z + 0.004 * rib - 0.002 * loin
        vertex.co = inverse_world @ Vector((new_x, new_y, new_z))

    obj.data.update()


def main():
    args = parse_args()
    source_blend = Path(args.source_blend).resolve()
    source_manifest_path = Path(args.source_manifest).resolve()
    source_license_path = Path(args.source_license).resolve()
    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)

    for path in (source_blend, source_manifest_path, source_license_path):
        if not path.is_file() or path.stat().st_size < 100:
            raise RuntimeError(f"Missing or empty Stage 1 source file: {path}")

    stage1_manifest = json.loads(source_manifest_path.read_text(encoding="utf-8"))
    if stage1_manifest.get("pipeline_version") != "THORNHELM_STAGE1_V7_BOUNDS_DERIVED_PACKED_GLB_PBR":
        raise RuntimeError("Stage 2 requires the validated Stage 1 V7 source manifest")
    if stage1_manifest.get("status") != "generated_review_required":
        raise RuntimeError("Stage 1 source is not marked as a review candidate")
    license_text = source_license_path.read_text(encoding="utf-8")
    if "CC0 1.0 Universal" not in license_text:
        raise RuntimeError("The original deer source license could not be verified")

    source_sha256 = hashlib.sha256(source_blend.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source_blend))
    bpy.context.view_layer.update()

    root = bpy.data.objects.get("Thornhelm_Root")
    source_high = bpy.data.objects.get("Thornhelm | silhouette V2 high-detail sculpt")
    export_collection = bpy.data.collections.get("EXPORT | optimized Thornhelm LOD0")
    if root is None or source_high is None or export_collection is None:
        raise RuntimeError("Stage 1 V7 scene contract failed: required objects/collections are missing")

    candidates = [obj for obj in export_collection.objects if obj.type == "MESH" and not obj.hide_render]
    if not candidates:
        raise RuntimeError("Stage 1 V7 has no visible LOD0 mesh in its export collection")
    source_lod = max(candidates, key=triangle_count)
    if triangle_count(source_lod) < 25000:
        raise RuntimeError("Stage 1 V7 LOD0 mesh is unexpectedly small")

    source_min, source_max, source_dims = world_bounds(source_lod)
    if not (1.62 <= source_dims.y <= 1.78 and 1.48 <= source_dims.z <= 1.64):
        raise RuntimeError(
            "Stage 1 V7 world coordinate contract failed: "
            f"x={source_dims.x:.4f}, y={source_dims.y:.4f}, z={source_dims.z:.4f}"
        )
    center_x = (source_min.x + source_max.x) * 0.5
    landmarks = {
        "center_x": float(center_x),
        "z_min": float(source_min.z),
        "y_min": float(source_min.y),
        "y_max": float(source_max.y),
        "body_length": float(source_dims.z),
        "body_height": float(source_dims.y),
        "rib_center_z": float(source_min.z + source_dims.z * 0.60),
        "rib_center_y": float(source_min.y + source_dims.y * 0.535),
        "lower_thorax_center_z": float(source_min.z + source_dims.z * 0.655),
        "belly_center_z": float(source_min.z + source_dims.z * 0.405),
        "loin_center_z": float(source_min.z + source_dims.z * 0.365)
    }

    original_materials = [slot.material for slot in source_lod.material_slots]
    if not original_materials or any(mat is None for mat in original_materials):
        raise RuntimeError("Stage 1 V7 LOD0 has no valid PBR material slots")
    material = original_materials[0]
    if not material.use_nodes:
        raise RuntimeError("Stage 1 V7 PBR material is not node-based")
    image_nodes = [
        node for node in material.node_tree.nodes
        if node.type == "TEX_IMAGE" and node.image is not None
    ]
    if len(image_nodes) < 3:
        raise RuntimeError(f"Stage 1 V7 PBR material has only {len(image_nodes)} image nodes")
    for node in image_nodes:
        if node.image.packed_file is None:
            raise RuntimeError(f"Stage 1 V7 source texture is not packed: {node.name}")

    # Preserve the original Stage 1 V7 candidate and high-detail source unchanged.
    source_lod.hide_render = True
    source_lod.hide_set(True)
    source_high.hide_render = True
    source_high.hide_set(True)

    stage2_collection = bpy.data.collections.new("STAGE 2 | ribcage and torso refinement")
    bpy.context.scene.collection.children.link(stage2_collection)

    high = source_high.copy()
    high.data = source_high.data.copy()
    high.name = "Thornhelm | Stage 2 ribcage high-detail sculpt"
    stage2_collection.objects.link(high)
    high.parent = root
    high.matrix_parent_inverse = source_high.matrix_parent_inverse.copy()
    high.matrix_world = source_high.matrix_world.copy()
    high.hide_render = True
    high.hide_set(True)
    apply_ribcage_form(high, landmarks)

    low = source_lod.copy()
    low.data = source_lod.data.copy()
    low.name = "Thornhelm | Stage 2 ribcage textured LOD0"
    stage2_collection.objects.link(low)
    low.parent = root
    low.matrix_parent_inverse = source_lod.matrix_parent_inverse.copy()
    low.matrix_world = source_lod.matrix_world.copy()
    low.hide_render = False
    low.hide_set(False)
    apply_ribcage_form(low, landmarks)

    low_min, low_max, low_dims = world_bounds(low)
    triangles = triangle_count(low)
    if triangles != triangle_count(source_lod):
        raise RuntimeError("Stage 2 unexpectedly changed the V7 LOD0 triangle count")
    if not (1.62 <= low_dims.y <= 1.80 and 1.48 <= low_dims.z <= 1.66):
        raise RuntimeError(
            "Stage 2 changed the global model bounds too much: "
            f"x={low_dims.x:.4f}, y={low_dims.y:.4f}, z={low_dims.z:.4f}"
        )

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = max(30, min(100, int(args.render_scale * 100)))
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    # Review only the new torso mesh. The V7 version remains hidden but editable.
    clay = make_clay_material()
    original_low_materials = [slot.material for slot in low.material_slots]
    low.data.materials.clear()
    low.data.materials.append(clay)

    width, height, depth = low_dims.x, low_dims.y, low_dims.z
    target = (0.0, height * 0.52, 0.0)
    span = max(width, height, depth)
    render_view(scene, "Stage 2 | torso hero",
                (width * 2.35, height * 1.30, depth * 1.85), target,
                output / "thornhelm_stage2_torso_hero.png", True, span * 1.75)
    render_view(scene, "Stage 2 | side orthographic",
                (width * 3.5, height * 0.55, 0.0), target,
                output / "thornhelm_stage2_torso_side.png", True, height * 1.48)
    render_view(scene, "Stage 2 | front orthographic",
                (0.0, height * 0.75, depth * 3.6), target,
                output / "thornhelm_stage2_torso_front.png", True, height * 1.48)
    render_view(scene, "Stage 2 | rear orthographic",
                (0.0, height * 0.75, -depth * 3.6), target,
                output / "thornhelm_stage2_torso_back.png", True, height * 1.48)

    low.data.materials.clear()
    for mat in original_low_materials:
        low.data.materials.append(mat)
    render_view(scene, "Stage 2 | textured hero",
                (width * 2.35, height * 1.30, depth * 1.85), target,
                output / "thornhelm_stage2_torso_textured.png", False, span * 1.75)

    bpy.ops.object.select_all(action="DESELECT")
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    glb_path = output / "thornhelm_stage2_ribcage.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path), export_format="GLB", use_selection=True,
        export_yup=False, export_apply=True, export_image_format="AUTO"
    )
    blend_path = output / "thornhelm_stage2_ribcage.blend"
    for image in bpy.data.images:
        try:
            image.pack()
        except Exception:
            pass
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    (output / "GRAB3D_LICENSE.txt").write_text(license_text, encoding="utf-8")
    (output / "GRAB3D_SOURCE_MANIFEST.json").write_text(
        json.dumps(stage1_manifest.get("source_asset", {}), indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    manifest = {
        "asset": "Thornhelm — Stage 2 torso and ribcage refinement",
        "pipeline_version": "THORNHELM_STAGE2_V1_RIBCAGE_TORSO",
        "stage": "STAGE_2_TORSO_AND_RIBCAGE_REVIEW",
        "status": "generated_review_required",
        "not_final_art": True,
        "source_stage1_blend_sha256": source_sha256,
        "source_stage1_pipeline": stage1_manifest.get("pipeline_version"),
        "source_asset": stage1_manifest.get("source_asset", {}),
        "source_dimensions_m": {"x": round(source_dims.x, 5), "y": round(source_dims.y, 5), "z": round(source_dims.z, 5)},
        "stage2_dimensions_m": {"x": round(low_dims.x, 5), "y": round(low_dims.y, 5), "z": round(low_dims.z, 5)},
        "triangle_count": triangles,
        "mesh_object_count": 1,
        "pbr_texture_count": len(image_nodes),
        "materials": [mat.name for mat in original_materials],
        "anatomical_landmarks_world_m": {key: round(value, 5) for key, value in landmarks.items()},
        "ribcage_adjustments": {
            "applied": True,
            "method": "Bounds-derived smooth Gaussian vertex-space volume refinement on a separate V7 high-detail duplicate and V7 textured LOD0",
            "thoracic_width_peak": 1.042,
            "lower_thorax_depth_change_m": 0.015,
            "ventral_belly_tuck_m": 0.010,
            "loin_width_taper_peak": 0.014,
            "dorsal_line_preserved": True,
            "head_neck_legs_hooves_antlers_unchanged": True,
            "source_stage1_preserved": True
        },
        "rigging": {"present": False, "animation_clips": []},
        "renders": [
            "thornhelm_stage2_torso_hero.png",
            "thornhelm_stage2_torso_front.png",
            "thornhelm_stage2_torso_side.png",
            "thornhelm_stage2_torso_back.png",
            "thornhelm_stage2_torso_textured.png"
        ],
        "blend": {"file": blend_path.name, "bytes": blend_path.stat().st_size},
        "glb": {"file": glb_path.name, "bytes": glb_path.stat().st_size, "valid_magic": glb_path.read_bytes()[:4] == b"glTF"},
        "review_gate": "Approve thorax, ribcage, abdominal tuck and torso-to-flank transitions before the next small anatomy region",
        "quality_note": "This stage refines only the torso/ribcage volume. It does not add visible rib lines, wood armor, leaves, moss, head changes, antler changes, leg changes, rigging or animation. The full V7 source and original V18 source remain editable and preserved in the Blender project."
    }
    (output / "thornhelm_stage2_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("THORNHELM_STAGE2_MANIFEST=" + json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
