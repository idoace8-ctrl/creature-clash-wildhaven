#!/usr/bin/env python3
"""Headless Blender import, validation and packaging pipeline for WILDHAVEN."""

import argparse
import json
import sys
from pathlib import Path

import bpy

# Blender's embedded interpreter does not always prepend the script folder.
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from cloud_asset_sources import discover_creature_assets


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--output-name", default="wildhaven-cloud-build")
    parser.add_argument(
        "--require-assets",
        action="store_true",
        help="Fail the build if no creature asset is discovered and imported.",
    )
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
    bpy.ops.import_scene.gltf(filepath=str(path))
    created = set(bpy.data.objects) - before
    for obj in created:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
    return sorted(obj.name for obj in created)


def export_asset(item, output_dir: Path, used_names: set[str]):
    source = Path(item["path"])
    stem = source.stem
    export_name = f"{stem}_cloud.glb"
    suffix = 2
    while export_name in used_names:
        export_name = f"{stem}_cloud_{suffix}.glb"
        suffix += 1
    used_names.add(export_name)

    bpy.ops.object.select_all(action="DESELECT")
    selected = []
    for object_name in item["objects"]:
        obj = bpy.data.objects.get(object_name)
        if obj:
            obj.select_set(True)
            selected.append(obj)

    if not selected:
        raise RuntimeError(f"No Blender objects remained for {item['file']}")

    bpy.context.view_layer.objects.active = selected[0]
    export_path = output_dir / export_name
    bpy.ops.export_scene.gltf(
        filepath=str(export_path),
        export_format="GLB",
        use_selection=True,
    )
    return export_name


def main():
    args = parse_args()
    project_root = Path(args.project_root).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    studio_collection = reset_scene()

    imported = []
    errors = []
    exported = []
    duplicate_count = 0
    candidate_count = 0
    archive_infos = []
    archive_errors = []
    source_asset_count = 0

    # The context manager keeps safely extracted Foundation ZIP assets alive
    # until Blender has imported and exported all of them.
    with discover_creature_assets(project_root) as discovery:
        source_asset_count = len(discovery.assets)
        candidate_count = discovery.candidate_count
        duplicate_count = discovery.duplicate_count
        archive_infos = [
            {
                "file": archive.file,
                "size_bytes": archive.size_bytes,
                "extracted_file_count": archive.extracted_file_count,
                "extracted_bytes": archive.extracted_bytes,
            }
            for archive in discovery.archives
        ]
        archive_errors = list(discovery.archive_errors)

        for asset in discovery.assets:
            try:
                object_names = import_asset(asset.path, studio_collection)
                if not object_names:
                    raise RuntimeError("Blender imported no objects from this asset")
                imported.append(
                    {
                        "file": asset.relative_path,
                        "source": asset.source,
                        "source_archive": asset.archive_name,
                        "objects": object_names,
                        "objects_imported": len(object_names),
                    }
                )
            except Exception as exc:
                errors.append({"file": asset.relative_path, "error": str(exc)})

        blend_path = output_dir / "CREATURE_CLASH_Cloud_Studio.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

        used_export_names = set()
        for item in imported:
            try:
                exported.append(export_asset(item, output_dir, used_export_names))
            except Exception as exc:
                errors.append({"file": item["file"], "export_error": str(exc)})

    if archive_errors:
        errors.extend(
            {"file": item["file"], "archive_error": item["error"]}
            for item in archive_errors
        )

    build_status = "success"
    if errors:
        build_status = "partial"
    if not imported or (args.require_assets and (errors or not exported)):
        build_status = "failed"

    manifest = {
        "project": "CREATURE CLASH: WILDHAVEN",
        "build_status": build_status,
        "blender_version": bpy.app.version_string,
        "source_archive_count": len(archive_infos),
        "source_archives": archive_infos,
        "archive_error_count": len(archive_errors),
        "source_asset_candidate_count": candidate_count,
        "duplicate_asset_count": duplicate_count,
        "source_asset_count": source_asset_count,
        "imported_asset_count": len(imported),
        "imported_assets": imported,
        "exported_files": exported,
        "exported_file_count": len(exported),
        "errors": errors,
        "note": (
            "This pipeline imports and packages existing GLB/GLTF assets. "
            "It does not generate finished creature models from scratch."
        ),
    }
    (output_dir / "build_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False))

    if args.require_assets and build_status != "success":
        raise RuntimeError(
            "Required creature asset build did not complete cleanly; "
            "inspect build_manifest.json above and the Blender log."
        )


if __name__ == "__main__":
    main()
