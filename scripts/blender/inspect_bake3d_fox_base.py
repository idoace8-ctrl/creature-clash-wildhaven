#!/usr/bin/env python3
"""Zephyra V3 base-model inspection and art-pass staging.

Imports a licensed, rigged fox GLB to inspect its real skeleton, animations,
materials and silhouette before the custom Zephyra conversion pass.
This is an inspection candidate, not a final game asset.
"""
from __future__ import annotations
import argparse, json, math, os, sys
from pathlib import Path
import bpy
from mathutils import Vector

def parse_args():
    av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--source",required=True)
    p.add_argument("--out",required=True)
    return p.parse_args(av)

def get_bounds(objects):
    pts=[]
    for o in objects:
        if o.type!="MESH":
            continue
        deps=bpy.context.evaluated_depsgraph_get()
        ev=o.evaluated_get(deps)
        mesh=ev.to_mesh()
        try:
            pts.extend([o.matrix_world @ v.co for v in mesh.vertices])
        finally:
            ev.to_mesh_clear()
    if not pts:
        raise RuntimeError("No mesh vertices found after GLB import")
    mins=Vector((min(p[i] for p in pts) for i in range(3)))
    maxs=Vector((max(p[i] for p in pts) for i in range(3)))
    return mins,maxs

def material_report():
    out=[]
    for m in bpy.data.materials:
        row={"name":m.name,"use_nodes":m.use_nodes,"nodes":[]}
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                item={"type":n.bl_idname,"name":n.name}
                if n.bl_idname=="ShaderNodeTexImage" and n.image:
                    item["image"]={"name":n.image.name,"size":list(n.image.size),"channels":n.image.channels,"filepath":n.image.filepath}
                if n.bl_idname=="ShaderNodeBsdfPrincipled":
                    item["base_color_input_linked"]=bool(n.inputs["Base Color"].is_linked)
                    item["roughness"]=float(n.inputs["Roughness"].default_value)
                row["nodes"].append(item)
        out.append(row)
    return out

def setup_render(scene, center, size, forward, right):
    mins_z = float(center.z - size.z * 0.5)
    try:
        engines={e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
        scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    except Exception:
        scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=1400
    scene.render.resolution_y=1400
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX"
    scene.render.image_settings.color_mode="RGBA"
    scene.render.image_settings.compression=18
    try:
        scene.eevee.taa_render_samples=96
    except Exception:
        pass
    world=scene.world or bpy.data.worlds.new("Zephyra Studio World")
    scene.world=world
    world.use_nodes=True
    world.node_tree.nodes["Background"].inputs["Color"].default_value=(.065,.085,.12,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=.35
    floor_mat=bpy.data.materials.new("Studio | Deep Teal Slate")
    floor_mat.diffuse_color=(.035,.075,.085,1)
    floor_mat.use_nodes=True
    bs=floor_mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(.035,.075,.085,1)
    bs.inputs["Roughness"].default_value=.78
    bpy.ops.mesh.primitive_plane_add(size=max(size.x,size.y,size.z)*15, location=(center.x,center.y,mins_z-.025))
    plane=bpy.context.object
    plane.name="STUDIO_ONLY_Ground"
    plane.data.materials.append(floor_mat)
    plane["exclude_from_game_export"]=True
    studio=bpy.data.collections.new("STUDIO ONLY | lights cameras ground")
    scene.collection.children.link(studio)
    # Move floor to studio collection.
    for c in list(plane.users_collection):
        c.objects.unlink(plane)
    studio.objects.link(plane)
    def area(name,loc,power,radius,color):
        d=bpy.data.lights.new(name,"AREA")
        d.energy=power
        d.shape="DISK"
        d.size=radius
        d.color=color
        o=bpy.data.objects.new(name,d)
        studio.objects.link(o)
        o.location=loc
        o.rotation_euler=(center-o.location).to_track_quat("-Z","Y").to_euler()
    area("Key | warm softbox",center+Vector((3.8,4.0,5.4))*size.length*.48,1100,4.0,(1.0,.78,.57))
    area("Fill | cool sky",center+Vector((-4.0,2.2,2.6))*size.length*.43,800,5.0,(.55,.78,1.0))
    area("Rim | aqua edge",center+Vector((1.0,-4.5,3.4))*size.length*.52,1250,3.0,(.28,.78,.82))
    area("Top | broad",center+Vector((0,0,6.0))*size.length*.38,500,5.0,(1.0,.94,.82))
    def cam(name,pos):
        d=bpy.data.cameras.new(name)
        o=bpy.data.objects.new(name,d)
        studio.objects.link(o)
        o.location=pos
        o.rotation_euler=(center-o.location).to_track_quat("-Z","Y").to_euler()
        d.lens=55
        d.dof.use_dof=False
        return o
    dist=max(size.length*2.35,3.4)
    zoff=max(size.z*.13,.12)
    cameras={
        "three_quarter":cam("CAM | Three Quarter",center+forward*dist*.78+right*dist*.42+Vector((0,0,zoff))),
        "front":cam("CAM | Front",center+forward*dist+Vector((0,0,zoff*.7))),
        "side":cam("CAM | Side",center+right*dist+Vector((0,0,zoff*.7))),
        "back":cam("CAM | Back",center-forward*dist+Vector((0,0,zoff*.7))),
    }
    return cameras,studio

def main():
    a=parse_args()
    out=Path(a.out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(Path(a.source).resolve()))
    imported=list(bpy.context.scene.objects)
    meshes=[o for o in imported if o.type=="MESH"]
    rigs=[o for o in imported if o.type=="ARMATURE"]
    if not meshes or not rigs:
        raise RuntimeError(f"Expected skinned mesh + armature. meshes={len(meshes)} armatures={len(rigs)}")
    mins,maxs=get_bounds(meshes)
    center=(mins+maxs)*.5
    size=maxs-mins
    rig=rigs[0]
    bones=[]
    for b in rig.data.bones:
        head=rig.matrix_world @ b.head_local
        tail=rig.matrix_world @ b.tail_local
        bones.append({"name":b.name,"parent":b.parent.name if b.parent else None,
                      "head":[round(float(v),5) for v in head],
                      "tail":[round(float(v),5) for v in tail]})
    # Infer front from chest toward head. Fall back to the model's local +Y.
    by_name={b["name"]:b for b in bones}
    if "head" in by_name and "chest" in by_name:
        front=Vector(by_name["head"]["head"])-Vector(by_name["chest"]["head"])
        front.z=0
    else:
        front=Vector((0,1,0))
    if front.length<.001:
        front=Vector((0,1,0))
    front.normalize()
    right=front.cross(Vector((0,0,1))).normalized()
    if right.length<.001:
        right=Vector((1,0,0))
    scene=bpy.context.scene
    # Keep the source animations exactly as imported and report actual names.
    actions=[{"name":act.name,"frame_range":[int(act.frame_range[0]),int(act.frame_range[1])],
              "fcurves":len(act.fcurves)} for act in bpy.data.actions]
    cameras,studio=setup_render(scene,center,size,front,right)
    # save editable inspection blend, studio renders, and unmodified source GLB
    blend=out/"Zephyra_V3_Base_Inspection.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    renders=[]
    for name,camera in cameras.items():
        scene.camera=camera
        scene.render.filepath=str(out/f"zephyra_v3_base_{name}.png")
        bpy.ops.render.render(write_still=True)
        renders.append(f"zephyra_v3_base_{name}.png")
    # Copy source GLB intact as a reference / rollback.
    source=Path(a.source).resolve()
    raw=out/"Bake3D_Fox_Source_CC_BY_4.0.glb"
    raw.write_bytes(source.read_bytes())
    report={
      "status":"inspection_passed",
      "source_asset":"Fox by Bake3D",
      "source_url":"https://bake3d.ai",
      "license":"CC BY 4.0",
      "required_credit":"Fox by Bake3D (https://bake3d.ai), licensed under CC BY 4.0. Modified for Zephyra in Creature Clash: Wildhaven.",
      "mesh_count":len(meshes),
      "armature_count":len(rigs),
      "bone_count":len(bones),
      "bones":bones,
      "animations":actions,
      "bounds_min":[round(float(v),5) for v in mins],
      "bounds_max":[round(float(v),5) for v in maxs],
      "dimensions":[round(float(v),5) for v in size],
      "forward":[round(float(v),5) for v in front],
      "materials":material_report(),
      "preview_renders":renders,
      "note":"This is the licensed source-base inspection. It is not yet the final Zephyra asset."
    }
    (out/"zephyra_v3_base_inspection.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({"status":report["status"],"dimensions":report["dimensions"],
                      "bones":[b["name"] for b in bones],"actions":actions,
                      "materials":report["materials"]},indent=2,ensure_ascii=False))
if __name__=="__main__":
    main()
