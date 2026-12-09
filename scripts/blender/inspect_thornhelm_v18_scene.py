#!/usr/bin/env python3
"""Inspect the approved V18 Blender scene without modifying it."""
import argparse, json, sys
from pathlib import Path
import bpy
from mathutils import Vector

def main():
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--blend",required=True)
    p.add_argument("--output",required=True)
    args=p.parse_args(argv)
    bpy.ops.wm.open_mainfile(filepath=args.blend)
    bpy.context.view_layer.update()

    def bounds(obj):
        deps=bpy.context.evaluated_depsgraph_get()
        ev=obj.evaluated_get(deps)
        pts=[ev.matrix_world @ Vector(c) for c in ev.bound_box]
        mins=[min(v[i] for v in pts) for i in range(3)]
        maxs=[max(v[i] for v in pts) for i in range(3)]
        return {"min":mins,"max":maxs,"size":[maxs[i]-mins[i] for i in range(3)]}

    collections=[]
    for coll in bpy.data.collections:
        collections.append({
            "name":coll.name,
            "objects":[o.name for o in coll.objects],
            "children":[c.name for c in coll.children]
        })

    objects=[]
    for obj in bpy.data.objects:
        item={
            "name":obj.name,"type":obj.type,
            "parent":obj.parent.name if obj.parent else None,
            "location":list(obj.location),
            "rotation_euler":list(obj.rotation_euler),
            "scale":list(obj.scale),
            "matrix_world":[list(row) for row in obj.matrix_world],
            "hide_render":obj.hide_render,
            "hide_viewport":obj.hide_viewport,
            "collections":[c.name for c in obj.users_collection],
            "custom_properties":{k:obj[k] for k in obj.keys() if k!="_RNA_UI"}
        }
        if obj.type=="MESH":
            item["bounds_world"]=bounds(obj)
            item["vertex_count"]=len(obj.data.vertices)
            item["polygon_count"]=len(obj.data.polygons)
            item["triangles"]=sum(max(0,len(poly.vertices)-2) for poly in obj.data.polygons)
            item["materials"]=[m.name if m else None for m in obj.data.materials]
            item["modifiers"]=[{"name":m.name,"type":m.type,"show_viewport":m.show_viewport,"show_render":m.show_render} for m in obj.modifiers]
        objects.append(item)

    scene=bpy.context.scene
    result={
        "blend":str(Path(args.blend).name),
        "blender_version":bpy.app.version_string,
        "scene":{"name":scene.name,"render_engine":scene.render.engine,
                 "resolution":[scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage],
                 "camera":scene.camera.name if scene.camera else None,
                 "world":scene.world.name if scene.world else None},
        "collections":collections,
        "objects":objects,
    }
    Path(args.output).write_text(json.dumps(result,indent=2,ensure_ascii=False))
    print("V18_SCENE_INVENTORY="+json.dumps({
        "blender_version":result["blender_version"],
        "collections":[c["name"] for c in collections],
        "objects":[{"name":o["name"],"type":o["type"],"bounds":o.get("bounds_world"),"triangles":o.get("triangles")} for o in objects]
    },ensure_ascii=False))

if __name__=="__main__":
    main()
