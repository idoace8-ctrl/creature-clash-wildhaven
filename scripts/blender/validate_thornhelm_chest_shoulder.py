#!/usr/bin/env python3
"""Reopen and validate the saved Thornhelm Stage 2 V2.7 proportion-calibrated Blender project."""
from __future__ import annotations
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    return parser.parse_args(argv)


def require(condition, message):
    if not condition:
        raise RuntimeError("THORNHELM_BLEND_REOPEN_VALIDATION_FAILED: " + message)


def triangles(mesh):
    return sum(max(0, len(poly.vertices) - 2) for poly in mesh.polygons)


def main():
    args = arguments()
    manifest_path = Path(args.manifest).resolve()
    require(manifest_path.is_file(), f"Manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    root = bpy.data.objects.get("Thornhelm_Root")
    source = bpy.data.objects.get("deer")
    original_lod = bpy.data.objects.get("deer.001")
    high = bpy.data.objects.get("Thornhelm | proportions V2.7 high-detail sculpt")
    low = bpy.data.objects.get("Thornhelm | proportions V2.7 textured LOD0")

    require(root is not None, "V18 root object is missing")
    require(source is not None and source.type == "MESH", "Untouched high-detail V18 source mesh is missing")
    require(original_lod is not None and original_lod.type == "MESH", "Untouched original V18 LOD is missing")
    previous_candidates = (
        "Thornhelm | chest shoulder V2.5 high-detail sculpt",
        "Thornhelm | chest shoulder V2.5 textured LOD0",
        "Thornhelm | forequarter V2.6 high-detail sculpt",
        "Thornhelm | forequarter V2.6 textured LOD0",
    )
    for candidate_name in previous_candidates:
        previous = bpy.data.objects.get(candidate_name)
        if previous is not None:
            require(previous.hide_render, f"Previous candidate must remain hidden: {candidate_name}")
    require(high is not None and high.type == "MESH", "Deformed high-detail review mesh is missing")
    require(low is not None and low.type == "MESH", "Export LOD0 mesh is missing")
    require(low.parent == root, "Export LOD0 lost its V18 root parent")
    require(high.parent == root, "High-detail review mesh lost its V18 root parent")
    require(low.data is not original_lod.data, "Export LOD0 is not an independent mesh copy")
    require(high.data is not source.data, "High-detail sculpt is not an independent mesh copy")
    require(not low.hide_render, "Export LOD0 is hidden from rendering")
    require(low.data.uv_layers and len(low.data.uv_layers) > 0, "Export LOD0 has no UV map")

    bbox_world = [low.matrix_world @ Vector(corner) for corner in low.bound_box]
    bbox_min = [min(float(point[axis]) for point in bbox_world) for axis in range(3)]
    bbox_max = [max(float(point[axis]) for point in bbox_world) for axis in range(3)]
    world_dimensions = [bbox_max[axis] - bbox_min[axis] for axis in range(3)]
    require(abs(bbox_min[1]) <= 0.002,
            f"V2.7 moved the hoof-ground origin away from Y=0: {bbox_min[1]:.6f} m")
    require(2.45 <= world_dimensions[1] <= 2.65,
            f"V2.7 total current source/crown height is outside the proportion gate: {world_dimensions[1]:.4f} m")
    require(2.25 <= world_dimensions[2] <= 2.45,
            f"V2.7 body length is outside the provisional proportion gate: {world_dimensions[2]:.4f} m")

    actual_triangles = triangles(low.data)
    require(actual_triangles == int(manifest["triangle_count"]),
            f"Saved Blender mesh triangle count mismatch: {actual_triangles} vs {manifest['triangle_count']}")
    require(25000 <= actual_triangles <= 45000, f"LOD0 triangle count outside budget: {actual_triangles}")

    for vertex in low.data.vertices:
        require(all(math.isfinite(float(c)) for c in vertex.co),
                f"Non-finite vertex coordinate found in vertex {vertex.index}")

    material = bpy.data.materials.get("Material_0")
    require(material is not None and material.use_nodes and material.node_tree is not None,
            "Original V18 PBR material is missing after reopening")
    require(material in list(low.data.materials), "Export LOD0 is not assigned the V18 PBR material")

    expected = {
        "Image Texture": "V18_PACKED_Image_0",
        "Image Texture.001": "V18_PACKED_Image_1",
        "Image Texture.002": "V18_PACKED_Image_2",
    }
    nodes = {node.name: node for node in material.node_tree.nodes}
    for node_name, image_name in expected.items():
        node = nodes.get(node_name)
        require(node is not None and node.type == "TEX_IMAGE",
                f"Texture node missing after reopen: {node_name}")
        require(node.image is not None and node.image.name == image_name,
                f"Texture node {node_name} points to the wrong image")
        require(tuple(node.image.size) == (4096, 4096),
                f"Texture {image_name} has an invalid image size: {tuple(node.image.size)}")
        require(node.image.packed_file is not None,
                f"Texture {image_name} is not packed inside the .blend file")

    def linked(from_node, to_node, socket_name):
        return any(
            link.from_node.name == from_node
            and link.to_node.name == to_node
            and link.to_socket.name == socket_name
            for link in material.node_tree.links
        )

    require(linked("Image Texture", "Principled BSDF", "Base Color"),
            "Base Color texture link was not preserved")
    require(linked("Image Texture.001", "Separate Color", "Color"),
            "Metallic-Roughness texture link was not preserved")
    require(linked("Image Texture.002", "Normal Map", "Color"),
            "Normal texture link was not preserved")

    require(manifest.get("pipeline_version") == "THORNHELM_STAGE2_PROPORTION_CALIBRATION_V2P7",
            "Manifest does not describe the V2.7 proportion calibration stage")
    require(bool(manifest.get("input_working_scene_sha256")),
            "Manifest does not record the working-scene source hash")
    require("untouched V18 high-detail source" in manifest.get("source_scene_lineage", ""),
            "Manifest does not prove the V2.6 baseline lineage")
    require(manifest.get("stage") == "STAGE_2_BODY_PROPORTION_CALIBRATION",
            "Manifest stage label is incorrect")
    focus = manifest.get("anatomy_focus", {})
    require("uniform 1.50x hoof-ground proportion scale" in focus.get("incremental_regions", []),
            "The V2.7 1.50x body proportion scale is missing from the manifest")
    require("upper-shoulder width correction" in focus.get("incremental_regions", []),
            "The V2.7 upper-shoulder width correction is missing from the manifest")
    require("head and provisional crown receive only uniform global scaling" in focus.get("preserved_regions", []),
            "V2.7 head/crown preservation is not documented")
    regions = manifest["silhouette_deformation"]["regions"]
    require(regions["forequarter_shoulder"]["mean_vertex_displacement_m"] >= 0.012,
            "Shoulder anatomy displacement is below the review threshold")
    require(regions["thoracic_barrel"]["mean_vertex_displacement_m"] >= 0.010,
            "Thoracic barrel displacement is below the review threshold")
    require(regions["brisket_projection"]["mean_vertical_shift_m"] <= -0.010,
            "Brisket drop is below the review threshold")
    require(regions["brisket_projection"]["mean_longitudinal_shift_m"] >= 0.005,
            "Brisket projection is below the review threshold")

    refinement = manifest["forequarter_refinement"]
    require(refinement["scapular_dome"]["mean_lateral_offset_m"] >= 0.0015,
            "Scapular dome outward refinement is below the review threshold")
    require(refinement["scapular_crest"]["mean_vertical_offset_m"] >= 0.0010,
            "Scapular crest lift is below the review threshold")
    require(refinement["foreleg_transition"]["mean_lateral_offset_m"] <= -0.0008,
            "Foreleg-root taper is below the review threshold")
    require(refinement["max_incremental_displacement_m"] <= 0.010,
            "V2.6 incremental refinement exceeds the 10 mm limit after final scale")

    proportion = manifest["proportion_calibration"]
    require(abs(float(proportion["scale_factor"]) - 1.50) < 1e-8,
            "V2.7 proportion scale factor is not 1.50x")
    require(proportion["hoof_ground_origin_preserved"] is True,
            "V2.7 does not document the fixed hoof-ground origin")
    measurements = proportion["measurements"]
    withers = measurements["withers_height"]
    body_length = measurements["nose_to_rump_body_length"]
    shoulder_width = measurements["sampled_forequarter_width"]
    crown = measurements["current_source_crown_height"]
    require(abs(withers["after_m"] - 1.55) <= 0.03,
            f"V2.7 withers height misses the provisional 1.55 m target: {withers['after_m']:.4f}")
    require(abs(body_length["after_m"] - 2.35) <= 0.02,
            f"V2.7 body length misses the provisional 2.35 m target: {body_length['after_m']:.4f}")
    shoulder_width_tolerance = float(proportion["measurement_tolerances_m"]["sampled_forequarter_width"])
    require(abs(shoulder_width["after_m"] - 0.75) <= shoulder_width_tolerance,
            f"V2.7 sampled shoulder width misses its documented +/-{shoulder_width_tolerance:.3f} m blockout tolerance: {shoulder_width['after_m']:.4f}")
    require(shoulder_width.get("within_provisional_tolerance") is True,
            "V2.7 manifest does not confirm the provisional shoulder-mask tolerance check")
    require(crown["remaining_vertical_extension_m"] > 0.35,
            "The provisional antler crown appears to have been mistaken for the final target crown")
    shoulder_field = proportion["additional_upper_shoulder_width_field"]
    require(shoulder_field["sample_count"] >= 100,
            "V2.7 local shoulder width correction has too few mesh samples")
    require(shoulder_field["mean_lateral_offset_m"] >= 0.008,
            "V2.7 local shoulder width correction is below the 8 mm mean target")
    require(shoulder_field["max_displacement_m"] <= 0.050,
            "V2.7 shoulder width correction exceeds its 50 mm local limit")

    require(manifest["topology_integrity"]["topology_preserved"] is True,
            "V2.7 changed the source LOD topology")
    require(manifest.get("rigging", {}).get("present") is False,
            "Rigging must remain deferred until retopology and visual approval")

    require(manifest.get("qa_status") == "pending_final_technical_validation",
            "Manifest QA state changed before the final Blender reopen check")
    print("THORNHELM_PROPORTION_V2P7_BLEND_REOPEN_VALIDATION=passed")
    print("Reopened Blender version:", bpy.app.version_string)
    print("LOD0 triangles:", actual_triangles)
    print("UV layers:", list(low.data.uv_layers.keys()))
    print("Packed V18 PBR images:", ", ".join(expected.values()))
    print("Proportion scale:", proportion["scale_factor"])
    print("Final world dimensions (X/Y/Z):", [round(value, 4) for value in world_dimensions])
    print("Withers / body length / shoulder mask:", round(withers["after_m"], 4), round(body_length["after_m"], 4), round(shoulder_width["after_m"], 4))


if __name__ == "__main__":
    main()
