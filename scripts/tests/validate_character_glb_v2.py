#!/usr/bin/env python3
"""Strict structural QA for Wildhaven Visual Master V2 character GLBs.

Checks GLB container integrity, mesh/skin references, JOINTS_0 and WEIGHTS_0
accessors, finite normalized skin weights, animation channels, and authored
vertex-colour attributes. This is structural QA, not a substitute for visual
deformation review in Blender/Babylon or Android device testing.
"""
from __future__ import annotations
import argparse
import json
import math
import struct
from pathlib import Path

COMPONENTS = {
    5120: ("b", 1), 5121: ("B", 1),
    5122: ("h", 2), 5123: ("H", 2),
    5125: ("I", 4), 5126: ("f", 4),
}
TYPE_WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4,
              "MAT2": 4, "MAT3": 9, "MAT4": 16}

def fail(message: str) -> None:
    raise AssertionError(message)

def read_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        fail(f"{path}: invalid GLB magic/header")
    version, total = struct.unpack_from("<II", data, 4)
    if version != 2 or total != len(data):
        fail(f"{path}: GLB version/length mismatch")
    offset = 12
    chunks = []
    while offset < len(data):
        if offset + 8 > len(data):
            fail(f"{path}: truncated chunk header")
        length, kind = struct.unpack_from("<II", data, offset)
        offset += 8
        end = offset + length
        if end > len(data):
            fail(f"{path}: chunk extends beyond file")
        chunks.append((kind, data[offset:end]))
        offset = end
    json_chunks = [b for k, b in chunks if k == 0x4E4F534A]
    bin_chunks = [b for k, b in chunks if k == 0x004E4942]
    if len(json_chunks) != 1 or len(bin_chunks) != 1:
        fail(f"{path}: expected one JSON and one BIN chunk")
    doc = json.loads(json_chunks[0].decode("utf-8").rstrip(" \t\r\n\0"))
    if doc.get("asset", {}).get("version") != "2.0":
        fail(f"{path}: glTF asset version is not 2.0")
    return doc, bin_chunks[0]

def accessor_values(doc, binary, accessor_index):
    accessors = doc.get("accessors", [])
    views = doc.get("bufferViews", [])
    if not 0 <= accessor_index < len(accessors):
        fail(f"accessor index out of range: {accessor_index}")
    a = accessors[accessor_index]
    if "sparse" in a:
        fail(f"sparse accessor {accessor_index} is not supported by this QA reader")
    vi = a.get("bufferView")
    if vi is None or not 0 <= vi < len(views):
        fail(f"accessor {accessor_index} has invalid bufferView")
    view = views[vi]
    ctype = a.get("componentType")
    if ctype not in COMPONENTS:
        fail(f"accessor {accessor_index} has unsupported componentType {ctype}")
    fmt, csize = COMPONENTS[ctype]
    width = TYPE_WIDTH.get(a.get("type"))
    if width is None:
        fail(f"accessor {accessor_index} has invalid type")
    count = a.get("count", 0)
    if count <= 0:
        fail(f"accessor {accessor_index} has no elements")
    element_size = csize * width
    stride = view.get("byteStride", element_size)
    if stride < element_size:
        fail(f"accessor {accessor_index} byteStride is too small")
    start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    end = start + (count - 1) * stride + element_size
    if start < 0 or end > len(binary):
        fail(f"accessor {accessor_index} reads outside BIN chunk")
    normalized = bool(a.get("normalized", False))
    signed = ctype in (5120, 5122)
    unsigned_max = {5121: 255, 5123: 65535}.get(ctype)
    signed_max = {5120: 127, 5122: 32767}.get(ctype)
    result = []
    for i in range(count):
        values = struct.unpack_from("<" + fmt * width, binary, start + i * stride)
        if normalized and ctype != 5126:
            if signed:
                values = tuple(max(-1.0, v / signed_max) for v in values)
            else:
                values = tuple(v / unsigned_max for v in values)
        result.append(values)
    return a, result

def validate(path: Path, expected_animations: set[str]):
    doc, binary = read_glb(path)
    nodes = doc.get("nodes", [])
    meshes = doc.get("meshes", [])
    skins = doc.get("skins", [])
    if not meshes or not skins:
        fail(f"{path}: missing mesh or skin")
    for si, skin in enumerate(skins):
        joints = skin.get("joints", [])
        if len(joints) < 10:
            fail(f"{path}: skin {si} has fewer than 10 joints")
        if any(not isinstance(j, int) or j < 0 or j >= len(nodes) for j in joints):
            fail(f"{path}: skin {si} references an invalid joint node")
        if len(set(joints)) != len(joints):
            fail(f"{path}: skin {si} contains duplicate joints")

    skinned_primitives = 0
    vertex_colour_primitives = 0
    vertices_checked = 0
    for ni, node in enumerate(nodes):
        if "mesh" in node and not 0 <= node["mesh"] < len(meshes):
            fail(f"{path}: node {ni} has invalid mesh index")
        if "skin" in node and not 0 <= node["skin"] < len(skins):
            fail(f"{path}: node {ni} has invalid skin index")
    for mi, mesh in enumerate(meshes):
        for pi, primitive in enumerate(mesh.get("primitives", [])):
            attrs = primitive.get("attributes", {})
            if "COLOR_0" in attrs:
                vertex_colour_primitives += 1
            if ("JOINTS_0" in attrs) != ("WEIGHTS_0" in attrs):
                fail(f"{path}: mesh {mi} primitive {pi} has only one skin attribute")
            if "JOINTS_0" not in attrs:
                continue
            skinned_primitives += 1
            ja, jvals = accessor_values(doc, binary, attrs["JOINTS_0"])
            wa, wvals = accessor_values(doc, binary, attrs["WEIGHTS_0"])
            if ja.get("type") != "VEC4" or wa.get("type") != "VEC4":
                fail(f"{path}: skin attributes must be VEC4")
            if ja["count"] != wa["count"]:
                fail(f"{path}: JOINTS_0 and WEIGHTS_0 vertex counts differ")
            if ja["componentType"] not in (5121, 5123):
                fail(f"{path}: JOINTS_0 must use unsigned byte/short")
            for vi, (js, ws) in enumerate(zip(jvals, wvals)):
                if any(not math.isfinite(float(w)) or w < -1e-6 for w in ws):
                    fail(f"{path}: invalid skin weight at primitive {mi}/{pi} vertex {vi}")
                total = sum(ws)
                if abs(total - 1.0) > 0.025:
                    fail(f"{path}: weights sum to {total:.4f} at primitive {mi}/{pi} vertex {vi}")
                if any(int(j) < 0 or int(j) >= max(len(s["joints"]) for s in skins) for j in js):
                    fail(f"{path}: joint attribute index out of skin joint range")
                vertices_checked += 1
    if skinned_primitives < 5:
        fail(f"{path}: expected >=5 skinned primitives, got {skinned_primitives}")
    if vertex_colour_primitives < 1:
        fail(f"{path}: no COLOR_0 vertex-painted primitive exported")

    animations = doc.get("animations", [])
    names = {a.get("name", "") for a in animations}
    missing = expected_animations - names
    unexpected = names - expected_animations
    if missing or unexpected:
        fail(f"{path}: animation mismatch; missing={sorted(missing)}, unexpected={sorted(unexpected)}")
    for animation in animations:
        samplers = animation.get("samplers", [])
        channels = animation.get("channels", [])
        if not samplers or not channels:
            fail(f"{path}: animation {animation.get('name')} has no samplers/channels")
        for channel in channels:
            if not 0 <= channel.get("sampler", -1) < len(samplers):
                fail(f"{path}: animation has invalid sampler reference")
            target = channel.get("target", {})
            if not 0 <= target.get("node", -1) < len(nodes):
                fail(f"{path}: animation has invalid target node")
            if target.get("path") not in ("translation", "rotation", "scale", "weights"):
                fail(f"{path}: animation has invalid target path")
    if not any(n.get("skin") is not None for n in nodes):
        fail(f"{path}: no node references a skin")

    return {
        "file": path.name, "bytes": path.stat().st_size,
        "meshes": len(meshes), "nodes": len(nodes), "skins": len(skins),
        "skin_joints": max(len(s["joints"]) for s in skins),
        "skinned_primitives": skinned_primitives,
        "vertices_weight_checked": vertices_checked,
        "vertex_color_primitives": vertex_colour_primitives,
        "animations": sorted(names),
        "images": len(doc.get("images", [])),
        "textures": len(doc.get("textures", [])),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--directory", required=True, type=Path)
    args = ap.parse_args()
    cases = [
        ("WH_Trainer_V2.glb", {"WH_Trainer_Idle","WH_Trainer_Walk","WH_Trainer_Sprint","WH_Trainer_Bond"}),
        ("WH_Zephyra_V2.glb", {"WH_Zephyra_Idle","WH_Zephyra_Walk","WH_Zephyra_Sprint","WH_Zephyra_Glide","WH_Zephyra_Bond","WH_Zephyra_DangerSense"}),
    ]
    reports = [validate(args.directory / name, expected) for name, expected in cases]
    print(json.dumps({"status":"passed","assets":reports}, indent=2))
if __name__ == "__main__":
    main()
