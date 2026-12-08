#!/usr/bin/env python3
"""Inject and validate the accepted Zephyra V7 candidate in Foundation 0.8."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
from pathlib import Path

from prune_legacy_creatures import prune_legacy_creatures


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
    return json.loads(data[20:20 + json_length].decode("utf-8").rstrip(" \x00\t\r\n"))


def patch_runtime(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    changes: list[str] = []

    old_asset = "const ASSET_URL = 'assets/creatures/zephyra/zephyra_blockout.glb';"
    new_asset = """const ASSET_URL = (() => {
  const desktop = typeof window !== 'undefined'
    && typeof window.matchMedia === 'function'
    && window.matchMedia('(hover: hover) and (pointer: fine) and (min-width: 900px)').matches;
  return desktop
    ? 'assets/creatures/zephyra/zephyra_pc.glb'
    : 'assets/creatures/zephyra/zephyra_blockout.glb';
})();"""
    if old_asset in source:
        source = source.replace(old_asset, new_asset)
        changes.append("select-pc-mobile-zephyra-lod")
    elif new_asset not in source:
        raise ValueError("Unexpected Zephyra asset URL; manual review required")

    old_root = "const rootNode = container.transformNodes.find((node) => node.name === 'Zephyra_Root');"
    new_root = """const rootNode = container.transformNodes.find((node) =>
      node.name === 'Zephyra_Rig' || node.name === 'Zephyra_Root');"""
    if old_root in source:
        source = source.replace(old_root, new_root)
        changes.append("accept-authored-rig-root")
    elif new_root not in source:
        raise ValueError("Unexpected Zephyra root lookup; manual review required")

    old_error = "Zephyra GLB içinde Zephyra_Root TransformNode bulunamadı."
    new_error = "Zephyra GLB içinde Zephyra_Rig veya Zephyra_Root TransformNode bulunamadı."
    if old_error in source:
        source = source.replace(old_error, new_error)
        changes.append("update-root-error-message")
    elif new_error not in source:
        raise ValueError("Unexpected Zephyra root error message; manual review required")

    source, timer_count = re.subn(
        r"const CLIP_SECONDS: Record<string, number> = \{\s*Glide: 1\.2,\s*Bond: 1\.9,\s*\};\s*",
        "",
        source,
        count=1,
    )
    if timer_count:
        changes.append("remove-fixed-animation-durations")
    elif "CLIP_SECONDS" in source:
        raise ValueError("Unknown fixed animation duration map; manual review required")

    source, field_count = re.subn(
        r"^\s*private\s+overrideRemaining\s*=\s*0;\s*\n",
        "",
        source,
        flags=re.MULTILINE,
        count=1,
    )
    if field_count:
        changes.append("remove-animation-countdown-field")
    elif "overrideRemaining" in source:
        raise ValueError("Unknown overrideRemaining field; manual review required")

    old_override = """    if (this.overrideClip) {
      this.overrideRemaining -= deltaSeconds;
      if (this.overrideRemaining <= 0) {
        this.overrideClip = false;
      } else {
        return;
      }
    }"""
    new_override = """    // Let the active AnimationGroup finish naturally before locomotion resumes.
    if (this.overrideClip) return;"""
    if old_override in source:
        source = source.replace(old_override, new_override)
        changes.append("use-animation-end-state")
    elif new_override not in source:
        raise ValueError("Unexpected one-shot update logic; manual review required")

    old_glide = """  playGlide(): void {
    this.playOnce('Glide');
  }

  playBond(): void {"""
    new_glide = """  playGlide(): void {
    this.playOnce('Glide');
  }

  playLegendaryAscend(): void {
    this.playOnce('Zephyra_Legendary_Ascend');
  }

  playBond(): void {"""
    if old_glide in source:
        source = source.replace(old_glide, new_glide)
        changes.append("expose-legendary-ascend-action")
    elif "playLegendaryAscend(): void" not in source:
        raise ValueError("Unexpected playGlide/playBond API; manual review required")

    old_once = """  private playOnce(name: string): void {
    const next = this.clips.get(name);
    if (!next) return;
    this.currentClip?.stop();
    this.currentClip = next;
    this.overrideClip = true;
    this.overrideRemaining = CLIP_SECONDS[name] ?? 1.5;
    next.start(false, 1);
  }"""
    new_once = """  private playOnce(name: string): void {
    const next = this.clips.get(name);
    if (!next) {
      console.warn('[WILDHAVEN] Zephyra animation clip is missing: ' + name);
      return;
    }
    this.currentClip?.stop();
    this.currentClip = next;
    this.overrideClip = true;
    next.onAnimationEndObservable.addOnce(() => {
      if (!this.disposed && this.currentClip === next) {
        this.overrideClip = false;
        this.currentClip = null;
        this.playLoop('Idle', 1);
      }
    });
    next.start(false, 1);
  }"""
    if old_once in source:
        source = source.replace(old_once, new_once)
        changes.append("use-real-animation-end-observable")
    elif "next.onAnimationEndObservable.addOnce" not in source or "this.currentClip = null;" not in source:
        raise ValueError("Unexpected playOnce implementation; manual review required")

    if "overrideRemaining" in source or "CLIP_SECONDS" in source:
        raise ValueError("Fixed-duration one-shot animation code remains")
    if "playLegendaryAscend(): void" not in source:
        raise ValueError("Legendary Ascend is not exposed to the game")
    if "next.onAnimationEndObservable.addOnce" not in source:
        raise ValueError("Animation completion is not event-driven")

    path.write_text(source, encoding="utf-8")
    return changes


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", required=True, type=Path)
    parser.add_argument("--art-root", required=True, type=Path)
    parser.add_argument("--output-report", required=True, type=Path)
    args = parser.parse_args()

    source_root = args.source_root.resolve()
    art_root = args.art_root.resolve()
    asset_source = art_root / "ci/public/assets/creatures/zephyra/zephyra_blockout.glb"
    pc_source = art_root / "ci/public/assets/creatures/zephyra/zephyra_pc.glb"
    manifest_source = art_root / "ci/assets/creatures/zephyra/zephyra_v7_manifest.json"
    attribution_source = art_root / "ci/public/assets/creatures/zephyra/ATTRIBUTION.txt"
    manifest = json.loads(manifest_source.read_text(encoding="utf-8"))
    mobile_data = asset_source.read_bytes()
    pc_data = pc_source.read_bytes()
    mobile_sha = hashlib.sha256(mobile_data).hexdigest()
    pc_sha = hashlib.sha256(pc_data).hexdigest()
    if mobile_sha != manifest.get("runtime_glb_sha256"):
        raise ValueError("Mobile Zephyra SHA-256 does not match its manifest")
    if pc_sha != manifest.get("runtime_pc_glb_sha256"):
        raise ValueError("PC Zephyra SHA-256 does not match its manifest")
    if manifest.get("runtime_contract") != "zephyra-v1":
        raise ValueError("Unexpected Zephyra runtime contract")

    mobile = read_glb(asset_source)
    pc = read_glb(pc_source)
    required_clips = {"Idle", "Walk", "Sprint", "Glide", "Bond", "Zephyra_Legendary_Ascend"}
    for label, document in (("mobile", mobile), ("pc", pc)):
        if len(document.get("scenes", [])) != 1:
            raise ValueError(label + " GLB must contain exactly one scene")
        roots = document["scenes"][0].get("nodes", [])
        if len(roots) != 1 or document["nodes"][roots[0]].get("name") != "Zephyra_Rig":
            raise ValueError(label + " GLB does not have one Zephyra_Rig root")
        names = {clip.get("name") for clip in document.get("animations", [])}
        if not required_clips.issubset(names):
            raise ValueError(label + " GLB missing clips: " + str(sorted(required_clips - names)))
        if len(document.get("meshes", [])) < 20 or len(document.get("materials", [])) < 12:
            raise ValueError(label + " GLB failed the HD mesh/material gate")
        if len(document.get("images", [])) < 30:
            raise ValueError(label + " GLB failed the embedded image gate")
        for material in document.get("materials", []):
            pbr = material.get("pbrMetallicRoughness", {})
            if not pbr.get("baseColorTexture") or not pbr.get("metallicRoughnessTexture") or not material.get("normalTexture"):
                raise ValueError(label + " GLB has incomplete PBR material: " + str(material.get("name")))

    destinations = [
        source_root / "assets/creatures/zephyra",
        source_root / "public/assets/creatures/zephyra",
    ]
    for destination in destinations:
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(asset_source, destination / "zephyra_blockout.glb")
        shutil.copy2(pc_source, destination / "zephyra_pc.glb")
        shutil.copy2(manifest_source, destination / "zephyra_v7_manifest.json")
        if attribution_source.exists():
            shutil.copy2(attribution_source, destination / "ATTRIBUTION.txt")

    runtime_changes = patch_runtime(source_root / "src/creatures/ZephyraCompanion.ts")
    legacy_cleanup_changes = prune_legacy_creatures(source_root)
    final_test = art_root / "ci/foundation-overlays/zephyra-final.test.mjs"
    test_destination = source_root / "tests/zephyra-glb.test.mjs"
    test_destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(final_test, test_destination)

    report = {
        "status": "prepared",
        "asset": "Zephyra V7",
        "root": "Zephyra_Rig",
        "required_clips": sorted(required_clips),
        "mobile_sha256": mobile_sha,
        "pc_sha256": pc_sha,
        "mobile_bytes": len(mobile_data),
        "pc_bytes": len(pc_data),
        "mobile_meshes": len(mobile.get("meshes", [])),
        "pc_meshes": len(pc.get("meshes", [])),
        "mobile_materials": len(mobile.get("materials", [])),
        "pc_materials": len(pc.get("materials", [])),
        "mobile_embedded_images": len(mobile.get("images", [])),
        "pc_embedded_images": len(pc.get("images", [])),
        "runtime_changes": runtime_changes,
        "legacy_creature_cleanup": legacy_cleanup_changes,
        "active_creature_count": 1,
        "asset_copied_to_source_and_vite_public": True,
        "animation_completion": "Babylon AnimationGroup.onAnimationEndObservable",
        "live_deployment": False,
    }
    args.output_report.parent.mkdir(parents=True, exist_ok=True)
    args.output_report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
