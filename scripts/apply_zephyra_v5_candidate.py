#!/usr/bin/env python3
"""Prepare an isolated Foundation 0.8 + Zephyra V5 integration candidate."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
from pathlib import Path


def read_glb(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("Zephyra asset is not a GLB file")
    version, total = struct.unpack_from("<II", data, 4)
    if version != 2 or total != len(data):
        raise ValueError("Invalid GLB 2.0 header or length")
    json_length = struct.unpack_from("<I", data, 12)[0]
    if data[16:20] != b"JSON":
        raise ValueError("GLB JSON chunk is missing")
    document = json.loads(data[20:20 + json_length].decode("utf-8").rstrip(" \\0\\t\\r\\n"))
    return document


def count_triangles(document: dict) -> int:
    total = 0
    accessors = document.get("accessors", [])
    for mesh in document.get("meshes", []):
        for primitive in mesh.get("primitives", []):
            if primitive.get("mode", 4) != 4:
                continue
            indices = primitive.get("indices")
            if indices is not None:
                total += accessors[indices]["count"] // 3
            else:
                position = primitive.get("attributes", {}).get("POSITION")
                if position is not None:
                    total += accessors[position]["count"] // 3
    return total


def patch_runtime(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    changes = 0

    old_root = "const rootNode = container.transformNodes.find((node) => node.name === 'Zephyra_Root');"
    new_root = """const rootNode = container.transformNodes.find((node) =>
      node.name === 'Zephyra_Root' || node.name === 'Zephyra_Rig');"""
    if old_root in source:
        source = source.replace(old_root, new_root)
        changes += 1
    elif new_root not in source:
        raise ValueError("Unexpected Zephyra root lookup; manual review is required")

    old_error = "Zephyra GLB içinde Zephyra_Root TransformNode bulunamadı."
    new_error = "Zephyra GLB içinde Zephyra_Root veya Zephyra_Rig TransformNode bulunamadı."
    if old_error in source:
        source = source.replace(old_error, new_error)
        changes += 1

    old_clip_constants = """const CLIP_SECONDS: Record<string, number> = {
  Glide: 1.2,
  Bond: 1.9,
};
"""
    if old_clip_constants in source:
        source = source.replace(old_clip_constants, "")
        changes += 1

    source, removed_timer_field = re.subn(
        r"^\\s*private\\s+overrideRemaining\\s*=\\s*0;\\s*$",
        "",
        source,
        flags=re.MULTILINE,
    )
    changes += removed_timer_field

    old_override = """    if (this.overrideClip) {
      this.overrideRemaining -= deltaSeconds;
      if (this.overrideRemaining <= 0) {
        this.overrideClip = false;
      } else {
        return;
      }
    }
"""
    new_override = """    // Keep the companion in its one-shot pose until Babylon reports clip completion.
    if (this.overrideClip) return;
"""
    if old_override in source:
        source = source.replace(old_override, new_override)
        changes += 1
    elif new_override not in source:
        raise ValueError("Unexpected one-shot animation timing logic; manual review is required")

    old_play_once = """    this.overrideClip = true;
    this.overrideRemaining = CLIP_SECONDS[name] ?? 1.5;
    next.start(false, 1);
"""
    new_play_once = """    this.overrideClip = true;
    next.onAnimationEndObservable.addOnce(() => {
      if (!this.disposed && this.currentClip === next) {
        this.overrideClip = false;
      }
    });
    next.start(false, 1);
"""
    if old_play_once in source:
        source = source.replace(old_play_once, new_play_once)
        changes += 1
    elif new_play_once not in source:
        raise ValueError("Unexpected playOnce implementation; manual review is required")

    if changes < 3:
        raise ValueError(f"Expected to apply the runtime compatibility changes, applied {changes}")
    path.write_text(source, encoding="utf-8")


def patch_foundation_zephyra_test(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    old_nodes = """  const requiredNodes = [
    'Zephyra_Root', 'Body_Motion', 'Head_Pivot', 'Tail_Pivot',
    'Front_L_Hip', 'Front_R_Hip', 'Rear_L_Hip', 'Rear_R_Hip',
    'Wing_Pivot_L', 'Wing_Pivot_R',
  ];"""
    new_nodes = """  const requiredNodes = [
    'Zephyra_Rig', 'Armature', 'hips', 'spine0', 'spine1', 'neck', 'head',
    'earL', 'earR', 'thighL0', 'thighR0',
    'Zephyra_Tail_L_Base', 'Zephyra_Tail_Center_Base', 'Zephyra_Tail_R_Base',
    'Zephyra_Glider_L_Base', 'Zephyra_Glider_R_Base',
  ];"""
    if old_nodes in source:
        source = source.replace(old_nodes, new_nodes)
    elif new_nodes not in source:
        raise ValueError("Foundation Zephyra test node contract changed; manual review required")

    old_scene_root = "assert.equal(document.nodes[document.scenes[0].nodes[0]].name, 'Zephyra_Root');"
    new_scene_root = "assert.equal(document.nodes[document.scenes[0].nodes[0]].name, 'Zephyra_Rig');"
    if old_scene_root in source:
        source = source.replace(old_scene_root, new_scene_root)
    elif new_scene_root not in source:
        raise ValueError("Foundation Zephyra scene-root assertion changed; manual review required")

    # Keep the existing HD quality thresholds; do not weaken them just to admit V5.
    for gate in (
        "assert.ok(document.meshes.length >= 100, 'HD model should retain detailed mesh parts');",
        "assert.ok(document.materials.length >= 12);",
        "assert.ok(document.images.length >= 30, 'PBR images must be embedded in GLB');",
    ):
        if gate not in source:
            raise ValueError(f"Existing visual-quality gate was changed or missing: {gate}")

    path.write_text(source, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", required=True, type=Path)
    parser.add_argument("--art-root", required=True, type=Path)
    parser.add_argument("--output-report", required=True, type=Path)
    args = parser.parse_args()

    source_root = args.source_root.resolve()
    art_root = args.art_root.resolve()
    asset_source = art_root / "ci/public/assets/creatures/zephyra/zephyra_blockout.glb"
    manifest_source = art_root / "ci/assets/creatures/zephyra/zephyra_v5_manifest.json"
    attribution_source = art_root / "ci/public/assets/creatures/zephyra/ATTRIBUTION.txt"
    manifest = json.loads(manifest_source.read_text(encoding="utf-8"))
    document = read_glb(asset_source)
    data = asset_source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()

    if digest != manifest.get("runtime_glb_sha256"):
        raise ValueError("V5 GLB SHA-256 does not match its manifest")
    if manifest.get("runtime_contract") != "zephyra-v1":
        raise ValueError("Unexpected Zephyra runtime contract")
    if len(document.get("scenes", [])) != 1:
        raise ValueError("Expected exactly one GLB scene")
    root_nodes = document["scenes"][0].get("nodes", [])
    if len(root_nodes) != 1:
        raise ValueError("Expected one authored scene root")
    root_name = document["nodes"][root_nodes[0]].get("name")
    if root_name != "Zephyra_Rig":
        raise ValueError(f"Unexpected V5 root: {root_name}")

    clip_names = sorted(animation.get("name", "") for animation in document.get("animations", []))
    required_clips = {"Idle", "Walk", "Sprint", "Glide", "Bond"}
    missing = sorted(required_clips - set(clip_names))
    if missing:
        raise ValueError(f"Missing required animation clips: {missing}")
    if not document.get("skins"):
        raise ValueError("V5 GLB has no skin")
    joints = max(len(skin.get("joints", [])) for skin in document["skins"])
    if joints < 35:
        raise ValueError(f"Expected at least 35 skin joints; found {joints}")

    mesh_count = len(document.get("meshes", []))
    material_count = len(document.get("materials", []))
    image_count = len(document.get("images", []))
    full_pbr_materials = sum(
        1 for material in document.get("materials", [])
        if material.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        and material.get("pbrMetallicRoughness", {}).get("metallicRoughnessTexture")
        and material.get("normalTexture")
    )
    uv_meshes = sum(
        1 for mesh in document.get("meshes", [])
        if all("TEXCOORD_0" in primitive.get("attributes", {})
               for primitive in mesh.get("primitives", []))
    )

    # These thresholds are preserved from the current Foundation Zephyra HD asset test.
    thresholds = {"meshes": 100, "materials": 12, "embedded_images": 30}
    quality_failures = []
    if mesh_count < thresholds["meshes"]:
        quality_failures.append(f"meshes {mesh_count}/{thresholds['meshes']}")
    if material_count < thresholds["materials"]:
        quality_failures.append(f"materials {material_count}/{thresholds['materials']}")
    if image_count < thresholds["embedded_images"]:
        quality_failures.append(f"embedded images {image_count}/{thresholds['embedded_images']}")
    if full_pbr_materials != material_count:
        quality_failures.append(f"full PBR maps on {full_pbr_materials}/{material_count} materials")
    if uv_meshes != mesh_count:
        quality_failures.append(f"UV coordinates on {uv_meshes}/{mesh_count} meshes")
    quality_passed = not quality_failures

    # Source and Vite public copies must match; the existing Foundation test reads both paths.
    destinations = [
        source_root / "assets/creatures/zephyra",
        source_root / "public/assets/creatures/zephyra",
    ]
    for destination in destinations:
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(asset_source, destination / "zephyra_blockout.glb")
        shutil.copy2(manifest_source, destination / "zephyra_v5_manifest.json")
        if attribution_source.exists():
            shutil.copy2(attribution_source, destination / "ATTRIBUTION.txt")

    patch_runtime(source_root / "src/creatures/ZephyraCompanion.ts")
    patch_foundation_zephyra_test(source_root / "tests/zephyra-glb.test.mjs")

    report = {
        "status": "prepared" if quality_passed else "prepared_but_rejected_by_existing_hd_quality_gate",
        "asset": "Zephyra V5",
        "root": root_name,
        "clip_names": clip_names,
        "required_clips": sorted(required_clips),
        "skin_count": len(document["skins"]),
        "joint_count": joints,
        "mesh_count": mesh_count,
        "material_count": material_count,
        "embedded_image_count": image_count,
        "full_pbr_material_count": full_pbr_materials,
        "uv_mesh_count": uv_meshes,
        "triangle_count": count_triangles(document),
        "glb_bytes": len(data),
        "glb_sha256": digest,
        "existing_foundation_hd_quality_gate": {
            "thresholds": thresholds,
            "passed": quality_passed,
            "failures": quality_failures,
        },
        "runtime_changes": [
            "Accept Zephyra_Rig as the authored root while retaining Zephyra_Root compatibility",
            "End Glide/Bond overrides from Babylon animation completion instead of fixed timers",
        ],
        "asset_copied_to_source_and_vite_public": True,
        "live_deployment": False,
    }
    args.output_report.parent.mkdir(parents=True, exist_ok=True)
    args.output_report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
