#!/usr/bin/env python3
"""Reopen and validate the saved Thornhelm Stage 2 V2.6.1 forequarter Blender project."""
from __future__ import annotations
import argparse
import json
import math
import sys
from pathlib import Path

import bpy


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
    high = bpy.data.objects.get("Thornhelm | forequarter V2.6.1 high-detail sculpt")
    low = bpy.data.objects.get("Thornhelm | forequarter V2.6.1 textured LOD0")

    require(root is not None, "V18 root object is missing")
    require(source is not None and source.type == "MESH", "Untouched high-detail V18 source mesh is missing")
    require(original_lod is not None and original_lod.type == "MESH", "Untouched original V18 LOD is missing")
    previous_v25_high = bpy.data.objects.get("Thornhelm | chest shoulder V2.5 high-detail sculpt")
    previous_v25_low = bpy.data.objects.get("Thornhelm | chest shoulder V2.5 textured LOD0")
    if previous_v25_high is not None:
        require(previous_v25_high.hide_render, "Previous V2.5 high-detail candidate must remain hidden")
    if previous_v25_low is not None:
        require(previous_v25_low.hide_render, "Previous V2.5 LOD must remain hidden during V2.6.1 review")
    require(high is not None and high.type == "MESH", "Deformed high-detail review mesh is missing")
    require(low is not None and low.type == "MESH", "Export LOD0 mesh is missing")
    require(low.parent == root, "Export LOD0 lost its V18 root parent")
    require(high.parent == root, "High-detail review mesh lost its V18 root parent")
    require(low.data is not original_lod.data, "Export LOD0 is not an independent mesh copy")
    require(high.data is not source.data, "High-detail sculpt is not an independent mesh copy")
    require(not low.hide_render, "Export LOD0 is hidden from rendering")
    require(low.data.uv_layers and len(low.data.uv_layers) > 0, "Export LOD0 has no UV map")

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

    require(manifest.get("pipeline_version") == "THORNHELM_STAGE2_FOREQUARTER_V2P6P1",
            "Manifest does not describe the V2.6.1 forequarter refinement stage")
    require(bool(manifest.get("input_working_scene_sha256")),
            "Manifest does not record the working-scene source hash")
    require("untouched V18 high-detail source" in manifest.get("source_scene_lineage", ""),
            "Manifest does not prove the V2.6.1 baseline lineage")
    require(manifest.get("stage") == "STAGE_2_CHEST_AND_SHOULDER_ANATOMY",
            "Manifest stage label is incorrect")
    focus = manifest.get("anatomy_focus", {})
    require("scapular arch" in focus.get("incremental_regions", []),
            "The V2.6.1 scapular arch focus is missing from the manifest")
    require("pectoral shelf" in focus.get("incremental_regions", []),
            "The V2.6.1 pectoral shelf focus is missing from the manifest")
    require("sternal sweep" in focus.get("incremental_regions", []),
            "The V2.6.1 sternal sweep focus is missing from the manifest")
    require("neck-to-shoulder blend" in focus.get("incremental_regions", []),
            "The V2.6.1 neck-to-shoulder blend focus is missing from the manifest")
    silhouette = manifest["silhouette_deformation"]
    require(silhouette["max_displacement_m"] <= 0.055,
            "Cumulative V2.6.1 silhouette deformation exceeds the 55 mm safety limit")
    regions = silhouette["regions"]
    require(regions["forequarter_shoulder"]["mean_vertex_displacement_m"] >= 0.012,
            "Shoulder anatomy displacement is below the review threshold")
    require(regions["thoracic_barrel"]["mean_vertex_displacement_m"] >= 0.010,
            "Thoracic barrel displacement is below the review threshold")
    require(regions["brisket_projection"]["mean_vertical_shift_m"] <= -0.010,
            "Brisket drop is below the review threshold")
    require(regions["brisket_projection"]["mean_longitudinal_shift_m"] >= 0.005,
            "Brisket projection is below the review threshold")

    refinement = manifest["forequarter_refinement"]
    require(refinement["shoulder_arch"]["mean_lateral_offset_m"] >= 0.005,
            "Scapular arch outward refinement is below the review threshold")
    require(refinement["pectoral_shelf"]["mean_lateral_offset_m"] >= 0.003,
            "Pectoral shelf width refinement is below the review threshold")
    require(refinement["pectoral_shelf"]["mean_vertical_offset_m"] <= -0.002,
            "Pectoral shelf chest depth is below the review threshold")
    require(refinement["sternal_sweep"]["mean_vertical_offset_m"] <= -0.0015,
            "Sternal sweep is below the review threshold")
    require(refinement["neck_shoulder_blend"]["mean_longitudinal_offset_m"] >= 0.001,
            "Neck-to-shoulder bridge is below the review threshold")
    require(refinement["max_incremental_displacement_m"] <= 0.020,
            "V2.6.1 incremental refinement exceeds the 20 mm limit")
    require(manifest["topology_integrity"]["topology_preserved"] is True,
            "V2.6.1 changed the source LOD topology")
    require(manifest.get("rigging", {}).get("present") is False,
            "Rigging must remain deferred until retopology and visual approval")

    require(manifest.get("qa_status") == "pending_final_technical_validation",
            "Manifest QA state changed before the final Blender reopen check")
    print("THORNHELM_FOREQUARTER_V2P6P1_BLEND_REOPEN_VALIDATION=passed")
    print("Reopened Blender version:", bpy.app.version_string)
    print("LOD0 triangles:", actual_triangles)
    print("UV layers:", list(low.data.uv_layers.keys()))
    print("Packed V18 PBR images:", ", ".join(expected.values()))
    print("Anatomy focus:", focus["incremental_regions"])


if __name__ == "__main__":
    main()
