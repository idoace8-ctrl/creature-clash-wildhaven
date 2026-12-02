#!/usr/bin/env python3
"""Headless Blender packaging pipeline for CREATURE CLASH: WILDHAVEN.

Scans common creature asset folders for .glb/.gltf files, imports them into a
clean Blender scene, saves a .blend studio file, and exports normalized GLBs.
If no creature files exist yet, it still produces a valid starter .blend file
and a manifest explaining what folders to populate.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy


CREATURE_DIRS = (
    "public/assets/creatures",
    "assets/creatures",
    "public/models/creatures",
    "models/creatures",
)


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--output-name", default="wildhaven-cloud-build")
    return parser.parse_args(argv)


def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name != "Collection":
            bpy.data.collections.remove(collection)
    root = bpy.context.scene.collection
    for child in list(root.children):
        root.children.unlink(child)
    studio = bpy.data.collections.new("WILDHAVEN | Imported Creatures")
    root.children.link(studio)
    return studio


def import_asset(path: Path, collection):
    before = set(bpy.data.objects)
    if path.suffix.lower() == ".glb":
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        bpy.ops.import_scene.gltf(filepath=str(path))
    created = set(bpy.data.objects) - before
    for obj in created:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
    return sorted(obj.name for obj in created)


def main():
    args = parse_args()
    project_root = Path(args.project_root).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    studio_collection = reset_scene()

    found = []
    for relative in CREATURE_DIRS:
        folder = project_root / relative
        if folder.exists():
            found.extend(p for p in folder.rglob("*") if p.suffix.lower() in (".glb", ".gltf"))

    imported = []
    errors = []
    for asset in sorted(set(found)):
        try:
            object_names = import_asset(asset, studio_collection)
            imported.append({"file": str(asset.relative_to(project_root)), "objects": object_names, "objects_imported": len(object_names)})
        except Exception as exc:
            errors.append({"file": str(asset), "error": str(exc)})

    blend_path = output_dir / "CREATURE_CLASH_Cloud_Studio.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    exported = []
    for item in imported:
        source = Path(item["file"])
        export_path = output_dir / (source.stem + "_cloud.glb")
        bpy.ops.object.select_all(action="DESELECT")
        for object_name in item["objects"]:
            obj = bpy.data.objects.get(object_name)
            if obj:
                obj.select_set(True)
        if bpy.context.selected_objects:
            bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
            bpy.ops.export_scene.gltf(filepath=str(export_path), export_format="GLB", use_selection=True)
            exported.append(export_path.name)

    manifest = {
        "project": "CREATURE CLASH: WILDHAVEN",
        "blender_version": bpy.app.version_string,
        "source_asset_count": len(found),
        "imported_asset_count": len(imported),
        "imported_assets": imported,
        "exported_files": exported,
        "errors": errors,
        "note": "No creature assets are generated from scratch by this packaging pipeline. Add GLB/GLTF files to one of the scanned folders to import and package them."
    }
    (output_dir / "build_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
