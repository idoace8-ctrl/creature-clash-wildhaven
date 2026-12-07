#!/usr/bin/env python3
"""Normalize generated Zephyra GLB to the Babylon runtime contract."""
from __future__ import annotations
import argparse
import copy
import json
import struct
from pathlib import Path


def read_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("Input is not a GLB file")
    version, total = struct.unpack_from("<II", data, 4)
    if version != 2 or total != len(data):
        raise ValueError("Invalid GLB 2.0 header")
    offset = 12
    chunks = []
    while offset < len(data):
        length, kind = struct.unpack_from("<I4s", data, offset)
        offset += 8
        chunk = data[offset:offset + length]
        if len(chunk) != length:
            raise ValueError("Truncated GLB chunk")
        chunks.append((kind, chunk))
        offset += length
    if not chunks or chunks[0][0] != b"JSON":
        raise ValueError("GLB must start with a JSON chunk")
    document = json.loads(chunks[0][1].decode("utf-8").rstrip(" \\x00\\t\\r\\n"))
    return document, chunks[1:]


def write_glb(path: Path, document, chunks):
    encoded = json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    encoded += b" " * ((4 - len(encoded) % 4) % 4)
    body = struct.pack("<I4s", len(encoded), b"JSON") + encoded
    for kind, data in chunks:
        data += b"\\0" * ((4 - len(data) % 4) % 4)
        body += struct.pack("<I4s", len(data), kind) + data
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)


def normalize(document):
    scenes = document.get("scenes", [])
    nodes = document.get("nodes", [])
    if len(scenes) != 1 or not scenes[0].get("nodes"):
        raise ValueError("Expected one GLB scene with at least one root node")
    names = {node.get("name") for node in nodes}
    if "Zephyra_Rig" not in names:
        children = list(scenes[0]["nodes"])
        root_index = len(nodes)
        nodes.append({"name": "Zephyra_Rig", "children": children})
        scenes[0]["nodes"] = [root_index]
    else:
        root_index = next(i for i, node in enumerate(nodes) if node.get("name") == "Zephyra_Rig")
        if scenes[0]["nodes"] != [root_index]:
            raise ValueError("Zephyra_Rig exists but is not the single scene root")

    animations = document.get("animations", [])
    by_name = {clip.get("name"): clip for clip in animations}
    for old, new in (("Look around", "Idle"), ("Zephyra_Bond", "Bond"), ("Zephyra_Glide", "Glide"), ("Zephyra_Sprint", "Sprint")):
        if old in by_name:
            by_name[old]["name"] = new
    by_name = {clip.get("name"): clip for clip in animations}
    if "Walk" not in by_name:
        raise ValueError("Source Walk animation is missing")
    if "Sprint" not in by_name:
        raise ValueError("Authored Zephyra_Sprint action is missing; Sprint must not be a renamed Walk clone")
    required = {"Idle", "Walk", "Sprint", "Glide", "Bond", "Zephyra_Legendary_Ascend"}
    missing = required - {clip.get("name") for clip in animations}
    if missing:
        raise ValueError(f"Missing runtime clips: {sorted(missing)}")

    node_names = {node.get("name", "") for node in nodes}
    required_sprint_bones = {"thighL0", "thighR0", "thighL1", "thighR1"}
    missing_sprint_bones = required_sprint_bones - node_names
    if missing_sprint_bones:
        raise ValueError(f"Sprint rig bones missing: {sorted(missing_sprint_bones)}")
    sprint_clip = next(clip for clip in animations if clip.get("name") == "Sprint")
    sprint_targets = {nodes[channel["target"]["node"]].get("name") for channel in sprint_clip.get("channels", [])}
    if not required_sprint_bones.issubset(sprint_targets):
        raise ValueError(f"Sprint does not animate all four limbs: {sorted(required_sprint_bones - sprint_targets)}")

    ascend = next(clip for clip in animations if clip.get("name") == "Zephyra_Legendary_Ascend")
    wing_bones = {
        "Zephyra_Glider_L_Base", "Zephyra_Glider_L_Mid", "Zephyra_Glider_L_Tip",
        "Zephyra_Glider_R_Base", "Zephyra_Glider_R_Mid", "Zephyra_Glider_R_Tip"
    }
    ascend_targets = {nodes[channel["target"]["node"]].get("name") for channel in ascend.get("channels", [])}
    if not wing_bones.issubset(ascend_targets):
        raise ValueError(f"Legendary Ascend is missing wing controls: {sorted(wing_bones - ascend_targets)}")

    document["nodes"] = nodes
    document["animations"] = animations
    document.setdefault("extras", {})["wildhavenRuntimeContract"] = "zephyra-v1"
    return {"root": "Zephyra_Rig", "root_children": len(nodes[root_index].get("children", [])),
            "animation_clips": sorted(required), "node_count": len(nodes),
            "sprint_limb_channels": sorted(required_sprint_bones),
            "legendary_wing_channels": sorted(wing_bones)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    document, chunks = read_glb(args.input)
    report = normalize(document)
    write_glb(args.output, document, chunks)
    check, _ = read_glb(args.output)
    root_index = check["scenes"][0]["nodes"][0]
    assert check["nodes"][root_index]["name"] == "Zephyra_Rig"
    assert check["extras"]["wildhavenRuntimeContract"] == "zephyra-v1"
    print(json.dumps({"status": "passed", **report, "output_bytes": args.output.stat().st_size}, indent=2))


if __name__ == "__main__":
    main()
