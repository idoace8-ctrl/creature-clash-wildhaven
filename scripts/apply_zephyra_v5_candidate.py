#!/usr/bin/env python3
"""Prepare an isolated Foundation 0.8 + Zephyra V5 integration candidate."""
from __future__ import annotations

import argparse
import hashlib
import json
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

    if "private overrideRemaining = 0;" in source:
        source = source.replace("  private overrideRemaining = 0;\n", "")
        changes += 1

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

    destination = source_root / "public/assets/creatures/zephyra"
    destination.mkdir(parents=True, exist_ok=True)
    asset_destination = destination / "zephyra_blockout.glb"
    shutil.copy2(asset_source, asset_destination)
    shutil.copy2(manifest_source, destination / "zephyra_v5_manifest.json")
    shutil.copy2(attribution_source, destination / "ATTRIBUTION.txt")

    runtime_file = source_root / "src/creatures/ZephyraCompanion.ts"
    patch_runtime(runtime_file)

    report = {
        "status": "prepared",
        "asset": "Zephyra V5",
        "root": root_name,
        "clip_names": clip_names,
        "required_clips": sorted(required_clips),
        "skin_count": len(document["skins"]),
        "joint_count": joints,
        "mesh_count": len(document.get("meshes", [])),
        "material_count": len(document.get("materials", [])),
        "triangle_count": count_triangles(document),
        "glb_bytes": len(data),
        "glb_sha256": digest,
        "runtime_changes": [
            "Accept Zephyra_Rig as the authored root while retaining Zephyra_Root compatibility",
            "End Glide/Bond overrides from Babylon animation completion instead of fixed timers",
        ],
        "live_deployment": False,
    }
    args.output_report.parent.mkdir(parents=True, exist_ok=True)
    args.output_report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
