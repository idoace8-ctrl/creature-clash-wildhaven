#!/usr/bin/env python3
"""Zephyra Character V2 - reproducible Blender 4.x production pass.

Creates:
- editable .blend source
- self-contained animated GLB
- front / three-quarter / side / back preview renders
- machine-readable manifest and validation summary

This is a production blockout pass with fused torso volumes, articulated rig,
material-separated detail meshes and animation clips. It is not hand-sculpted
final art; the manifest labels the exact fidelity tier honestly.
Run:
  blender --background --factory-startup --python scripts/blender/generate_zephyra_character_v2.py -- --output-dir cloud_output/zephyra-v2
"""
from __future__ import annotations
import argparse, json, math, os, sys, hashlib
from pathlib import Path
import bpy
from mathutils import Vector

def args():
    av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir",required=True)
    p.add_argument("--render",action="store_true")
    return p.parse_args(av)

def mat(name, color, rough=.72, metallic=0.0, emission=None, strength=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metallic
    if emission:
        key="Emission Color" if "Emission Color" in b.inputs else "Emission"
        b.inputs[key].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=strength
    return m

def sphere(name, loc, scale, material, collection, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for f in o.data.polygons: f.use_smooth=True
    o.data.materials.append(material); move(o,collection); return o

def move(o,c):
    for old in list(o.users_collection): old.objects.unlink(o)
    c.objects.link(o); return o

def cone_between(name,a,b,r1,r2,material,collection,vertices=24):
    va,vb=Vector(a),Vector(b); d=vb-va
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r1,radius2=r2,depth=d.length,location=(va+vb)/2)
    o=bpy.context.object; o.name=name; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y")
    o.data.materials.append(material)
    for f in o.data.polygons: f.use_smooth=True
    move(o,collection); return o

def curve_tube(name, points, radius, material, collection, radii=None):
    cu=bpy.data.curves.new(name+"_Curve","CURVE"); cu.dimensions="3D"; cu.resolution_u=20
    cu.bevel_depth=radius; cu.bevel_resolution=5; cu.resolution_u=24
    sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(points)-1)
    for i,(p,bp) in enumerate(zip(points,sp.bezier_points)):
        bp.co=p; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
        if radii: bp.radius=radii[i]
    o=bpy.data.objects.new(name,cu); collection.objects.link(o); o.data.materials.append(material)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target="MESH")
    o=bpy.context.object; o.name=name
    for f in o.data.polygons: f.use_smooth=True
    return o

def create_armature(coll):
    arm=bpy.data.armatures.new("Zephyra_V2_Skeleton")
    rig=bpy.data.objects.new("Zephyra_Rig",arm); coll.objects.link(rig)
    bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    def bone(n,h,t,parent=None,connected=False):
        b=arm.edit_bones.new(n); b.head=h; b.tail=t
        if parent: b.parent=arm.edit_bones[parent]; b.use_connect=connected
    bone("Root",(0,0,.45),(0,0,.9))
    bone("Spine",(0,0,.9),(0,.18,1.45),"Root")
    bone("Neck",(0,.18,1.45),(0,.48,1.63),"Spine")
    bone("Head",(0,.48,1.63),(0,.72,1.76),"Neck")
    for side,sgn in [("L",-1),("R",1)]:
        x=sgn*.31
        bone("Ear_"+side,(x,.58,1.83),(x*1.16,.56,2.28),"Head")
        bone("Foreleg_"+side,(sgn*.27,.27,.93),(sgn*.27,.31,.47),"Spine")
        bone("Forepaw_"+side,(sgn*.27,.31,.47),(sgn*.27,.47,.18),"Foreleg_"+side)
        bone("Hindleg_"+side,(sgn*.34,-.42,.83),(sgn*.34,-.36,.43),"Root")
        bone("Hindpaw_"+side,(sgn*.34,-.36,.43),(sgn*.34,-.13,.16),"Hindleg_"+side)
    for i,(x,z) in enumerate([(-.32,1.0),(0,1.04),(.32,1.0)],1):
        bone(f"Tail_{i}_A",(x,-.63,z),(x*1.25,-1.05,z+.12),"Root")
        bone(f"Tail_{i}_B",(x*1.25,-1.05,z+.12),(x*1.5,-1.48,z+.35),f"Tail_{i}_A")
    bone("Fin_L",(-.36,.08,1.36),(-.88,-.02,1.63),"Spine")
    bone("Fin_R",(.36,.08,1.36),(.88,-.02,1.63),"Spine")
    bpy.ops.object.mode_set(mode="OBJECT"); rig.show_in_front=True
    return rig

def bind(o,rig,bone_name):
    vg=o.vertex_groups.new(name=bone_name); vg.add(list(range(len(o.data.vertices))),1.0,"REPLACE")
    mod=o.modifiers.new("Zephyra Armature","ARMATURE"); mod.object=rig
    o.parent=rig
    return o

def create_tail(name, x, z, mat_main, mat_tip, coll, rig, index):
    pts=[(x,-.56,z),(x*1.18,-.86,z+.12),(x*1.38,-1.18,z+.23),(x*1.52,-1.52,z+.39)]
    radii=[.25,.24,.15,.015]
    tube=curve_tube(name,pts,.22,mat_main,coll,radii)
    # The tail is a separate articulated mesh; rigid segment weights keep export predictable.
    bind(tube,rig,f"Tail_{index}_A")
    tip=sphere(name+"_AirstreamTip",pts[-1],(.075,.13,.11),mat_tip,coll,24,16)
    bind(tip,rig,f"Tail_{index}_B")
    return [tube,tip]

def make_animation(rig,name,frames,rotations):
    scene=bpy.context.scene; scene.frame_start=frames[0]; scene.frame_end=frames[-1]
    for pb in rig.pose.bones: pb.rotation_mode="XYZ"
    for frame,pose in zip(frames,rotations):
        scene.frame_set(frame)
        for bn,rot in pose.items():
            pb=rig.pose.bones.get(bn)
            if pb:
                pb.rotation_euler=rot
                pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bn)
    if rig.animation_data and rig.animation_data.action:
        rig.animation_data.action.name=name
        # glTF exporter exports active action as a named animation clip.
    scene.frame_set(1)

def setup_scene(scene,coll):
    # Blender 4.0 (Ubuntu 24.04 package) uses BLENDER_EEVEE;
    # newer Blender builds expose BLENDER_EEVEE_NEXT. Select an installed engine.
    engine_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    available_engines = {item.identifier for item in engine_items}
    scene.render.engine = (
        "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available_engines else "BLENDER_EEVEE"
    )
    scene.render.resolution_x=1280; scene.render.resolution_y=1280; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.film_transparent=False
    scene.world.color=(.12,.16,.2)
    scene.view_settings.view_transform="AgX"
    def area(name,loc,power,size,color,target):
        d=bpy.data.lights.new(name,"AREA"); d.energy=power; d.shape="DISK"; d.size=size; d.color=color
        o=bpy.data.objects.new(name,d); coll.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    area("Key_Softbox",(4,5,6),900,5,(1.0,.82,.65),(0,0,1))
    area("Fill_Sky",(-4,3,3),650,4,(.55,.78,1),(0,0,1))
    area("Rim_Teal",(1,-4,4),1100,3,(.24,.82,.84),(0,0,1))
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.03))
    floor=bpy.context.object; floor.name="Preview_Ground"; floor.data.materials.append(mat("MAT_Studio_Backdrop",(.055,.09,.105),.92)); move(floor,coll)
    scene.camera=None

def camera(coll,name,loc,target,lens=55):
    d=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,d); coll.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler(); d.lens=lens
    return o

def main():
    a=args(); out=Path(a.output_dir).resolve(); out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name=="Collection": bpy.data.collections.remove(c)
    char=bpy.data.collections.new("ZEPHYRA V2 | Character"); bpy.context.scene.collection.children.link(char)
    studio=bpy.data.collections.new("ZEPHYRA V2 | Studio"); bpy.context.scene.collection.children.link(studio)
    M={
      "fur":mat("MAT_Zephyra_Warm_Ivory_Fur",(.78,.63,.43),.82),
      "cream":mat("MAT_Zephyra_Cream_Muzzle",(.94,.84,.67),.88),
      "shadow":mat("MAT_Zephyra_Cocoa_Markings",(.28,.16,.12),.82),
      "teal":mat("MAT_Zephyra_Deep_Wind_Teal",(.035,.31,.34),.48,.08),
      "cyan":mat("MAT_Zephyra_Airstream_Cyan",(.16,.69,.70),.4,.06),
      "inner":mat("MAT_Zephyra_Ear_Rose",(.63,.28,.24),.74),
      "eye":mat("MAT_Zephyra_Gem_Eyes",(.025,.22,.25),.18,.12),
      "glint":mat("MAT_Eye_Catchlight",(.98,.98,.88),.12),
      "crystal":mat("MAT_Forehead_Wind_Crystal",(.16,.77,.78),.2,.22,(.05,.48,.51),1.0),
      "gold":mat("MAT_Aged_Gold_Accents",(.68,.39,.13),.34,.58),
      "claw":mat("MAT_Charcoal_Claws",(.12,.13,.14),.38,.12),
    }
    rig=create_armature(char); parts=[]
    # Organic torso volumes overlap intentionally to establish a continuous stylized body mass.
    parts += [bind(sphere("Zephyra_Core", (0,-.03,1.12),(.48,.79,.48),M["fur"],char,48,32),rig,"Spine")]
    parts += [bind(sphere("Zephyra_Rump",(0,-.48,1.02),(.52,.48,.43),M["fur"],char,40,28),rig,"Root")]
    parts += [bind(sphere("Zephyra_Chest",(0,.36,1.28),(.43,.43,.48),M["fur"],char,40,28),rig,"Spine")]
    parts += [bind(sphere("Zephyra_Neck",(0,.47,1.52),(.30,.36,.35),M["cream"],char),rig,"Neck")]
    parts += [bind(sphere("Zephyra_Head",(0,.62,1.72),(.39,.43,.34),M["fur"],char,48,32),rig,"Head")]
    parts += [bind(sphere("Zephyra_Muzzle",(0,.96,1.61),(.26,.24,.17),M["cream"],char),rig,"Head")]
    parts += [bind(sphere("Zephyra_Nose",(0,1.16,1.66),(.09,.07,.065),M["shadow"],char),rig,"Head")]
    # Cheek tufts give a deliberate fox-lynx hybrid profile.
    for s in [-1,1]:
        parts.append(bind(cone_between("Cheek_Tuft", (s*.23,.58,1.58),(s*.39,.52,1.48),.13,.008,M["cream"],char),rig,"Head"))
        eye=sphere("Eye_"+str(s),(s*.255,.91,1.79),(.075,.045,.09),M["eye"],char)
        parts.append(bind(eye,rig,"Head"))
        parts.append(bind(sphere("Eye_Glint_"+str(s),(s*.27,.949,1.825),(.022,.012,.027),M["glint"],char,20,12),rig,"Head"))
        # Long tapered ears with separate inner panels.
        ear=cone_between("Ear_"+str(s),(s*.20,.58,1.91),(s*.30,.50,2.38),.13,.012,M["fur"],char,28)
        parts.append(bind(ear,rig,"Ear_L" if s<0 else "Ear_R"))
        inner=cone_between("Ear_Inner_"+str(s),(s*.22,.655,1.99),(s*.30,.565,2.29),.065,.006,M["inner"],char,20)
        parts.append(bind(inner,rig,"Ear_L" if s<0 else "Ear_R"))
    # Forehead crystal and engraved bronze setting.
    parts.append(bind(sphere("Wind_Crystal_Setting",(0,.77,2.025),(.16,.10,.13),M["gold"],char),rig,"Head"))
    parts.append(bind(sphere("Wind_Crystal",(0,.83,2.10),(.105,.10,.16),M["crystal"],char,32,24),rig,"Head"))
    # Four limbs, with visible shoulder/hip transitions and compact paws.
    limb_specs=[
      ("Foreleg_L",-.29,.31,1.03),("Foreleg_R",.29,.31,1.03),
      ("Hindleg_L",-.34,-.48,.98),("Hindleg_R",.34,-.48,.98)]
    for n,x,y,z in limb_specs:
        bn=n
        pawbn="Forepaw_"+n[-1] if n.startswith("Fore") else "Hindpaw_"+n[-1]
        upper=sphere(n+"_Upper",(x,y,z-.20),(.17,.20,.30),M["fur"],char)
        parts.append(bind(upper,rig,bn))
        lower=sphere(n+"_Lower",(x,y+.04,z-.48),(.12,.15,.24),M["cream"],char)
        parts.append(bind(lower,rig,pawbn))
        paw=sphere(n+"_Paw",(x,y+.16,.18),(.16,.23,.12),M["fur"],char)
        parts.append(bind(paw,rig,pawbn))
        for j in [-1,0,1]:
            claw=cone_between(n+"_Claw",(x+j*.075,y+.31,.16),(x+j*.075,y+.40,.10),.035,.003,M["claw"],char,12)
            parts.append(bind(claw,rig,pawbn))
    # Three distinct, separately articulated tails form the signature silhouette.
    parts += create_tail("Tail_01",-.30,1.03,M["teal"],M["cyan"],char,rig,1)
    parts += create_tail("Tail_02",0,1.10,M["teal"],M["cyan"],char,rig,2)
    parts += create_tail("Tail_03",.30,1.03,M["teal"],M["cyan"],char,rig,3)
    # Wind-glider fins: sculpted leaf-shaped blades, anchored behind shoulders.
    for s in [-1,1]:
        fin=cone_between("Wind_Glider_Fin",(s*.31,-.02,1.38),(s*.92,-.23,1.66),.20,.015,M["teal"],char,32)
        parts.append(bind(fin,rig,"Fin_L" if s<0 else "Fin_R"))
        ridge=curve_tube("Fin_Cyan_Ridge",[(s*.38,-.04,1.42),(s*.62,-.13,1.54),(s*.88,-.22,1.65)],.018,M["cyan"],char)
        parts.append(bind(ridge,rig,"Fin_L" if s<0 else "Fin_R"))
    # Fine facial markings and chest crest.
    for s in [-1,1]:
        mark=curve_tube("Cheek_Wind_Mark",[(s*.29,.79,1.58),(s*.34,.73,1.61),(s*.36,.66,1.62)],.018,M["teal"],char)
        parts.append(bind(mark,rig,"Head"))
    parts.append(bind(sphere("Chest_Crest",(0,.60,1.32),(.12,.045,.17),M["gold"],char,24,16),rig,"Spine"))
    # Scene setup, camera and preview renders.
    scene=bpy.context.scene; setup_scene(scene,studio)
    cams={
      "three_quarter":camera(studio,"Camera_ThreeQuarter",(4.2,5.4,3.2),(0,.0,1.15),58),
      "front":camera(studio,"Camera_Front",(0,6.8,2.4),(0,0,1.2),58),
      "side":camera(studio,"Camera_Side",(6.8,0,2.5),(0,0,1.2),58),
      "back":camera(studio,"Camera_Back",(0,-6.8,2.5),(0,0,1.2),58),
    }
    # Actions are intentionally simple first-pass motion studies; they must be polished in later animation pass.
    def action(name,frames,poses):
        rig.animation_data_create()
        act=bpy.data.actions.new(name)
        rig.animation_data.action=act
        for f,pose in zip(frames,poses):
            scene.frame_set(f)
            for bn,rot in pose.items():
                pb=rig.pose.bones.get(bn)
                if pb:
                    pb.rotation_mode="XYZ"; pb.rotation_euler=rot
                    pb.keyframe_insert(data_path="rotation_euler",frame=f,group=bn)
        # Store each clip as its own NLA strip so glTF can export all named animations.
        track=rig.animation_data.nla_tracks.new()
        track.name=name
        strip=track.strips.new(name,frames[0],act)
        strip.name=name
        strip.action_frame_start=frames[0]
        strip.action_frame_end=frames[-1]
        scene.frame_set(1)
    action("Idle", [1,16,32],[
      {"Spine":(0,0,0),"Head":(0,0,0)},
      {"Spine":(.015,0,0),"Head":(-.02,0,.025)},
      {"Spine":(0,0,0),"Head":(0,0,0)}])
    action("Walk", [1,7,13,19,25],[
      {"Foreleg_L":(.30,0,0),"Foreleg_R":(-.30,0,0),"Hindleg_L":(-.25,0,0),"Hindleg_R":(.25,0,0)},
      {"Foreleg_L":(0,0,0),"Foreleg_R":(0,0,0),"Hindleg_L":(0,0,0),"Hindleg_R":(0,0,0)},
      {"Foreleg_L":(-.30,0,0),"Foreleg_R":(.30,0,0),"Hindleg_L":(.25,0,0),"Hindleg_R":(-.25,0,0)},
      {"Foreleg_L":(0,0,0),"Foreleg_R":(0,0,0),"Hindleg_L":(0,0,0),"Hindleg_R":(0,0,0)},
      {"Foreleg_L":(.30,0,0),"Foreleg_R":(-.30,0,0),"Hindleg_L":(-.25,0,0),"Hindleg_R":(.25,0,0)}])
    action("Sprint", [1,5,9,13,17],[
      {"Spine":(.08,0,0),"Foreleg_L":(.55,0,0),"Foreleg_R":(-.55,0,0),"Hindleg_L":(-.55,0,0),"Hindleg_R":(.55,0,0)},
      {"Spine":(-.04,0,0),"Foreleg_L":(-.45,0,0),"Foreleg_R":(.45,0,0),"Hindleg_L":(.45,0,0),"Hindleg_R":(-.45,0,0)},
      {"Spine":(.08,0,0),"Foreleg_L":(.55,0,0),"Foreleg_R":(-.55,0,0),"Hindleg_L":(-.55,0,0),"Hindleg_R":(.55,0,0)},
      {"Spine":(-.04,0,0),"Foreleg_L":(-.45,0,0),"Foreleg_R":(.45,0,0),"Hindleg_L":(.45,0,0),"Hindleg_R":(-.45,0,0)},
      {"Spine":(.08,0,0),"Foreleg_L":(.55,0,0),"Foreleg_R":(-.55,0,0),"Hindleg_L":(-.55,0,0),"Hindleg_R":(.55,0,0)}])
    action("Glide",[1,12,24],[
      {"Spine":(-.15,0,0),"Fin_L":(0,-.35,0),"Fin_R":(0,.35,0),"Tail_1_A":(.2,0,0),"Tail_2_A":(0,0,0),"Tail_3_A":(-.2,0,0)},
      {"Spine":(-.12,0,0),"Fin_L":(0,-.48,0),"Fin_R":(0,.48,0),"Tail_1_B":(.12,0,0),"Tail_2_B":(0,0,0),"Tail_3_B":(-.12,0,0)},
      {"Spine":(-.15,0,0),"Fin_L":(0,-.35,0),"Fin_R":(0,.35,0),"Tail_1_A":(.2,0,0),"Tail_2_A":(0,0,0),"Tail_3_A":(-.2,0,0)}])
    action("Bond",[1,10,20,30],[
      {"Head":(0,0,-.18),"Spine":(0,0,-.04)},
      {"Head":(-.18,0,.12),"Spine":(-.05,0,0)},
      {"Head":(.08,0,-.08),"Spine":(.04,0,0)},
      {"Head":(0,0,0),"Spine":(0,0,0)}])
    # Restore Idle as default action for the exported asset.
    scene.frame_set(1)
    if rig.animation_data:
        rig.animation_data.action=None
        for track in rig.animation_data.nla_tracks:
            track.mute=False
    # Source project.
    blend=out/"Zephyra_Character_V2.blend"; bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    # GLB export of character only, including rig and animations.
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(char.objects):
        if o.type in {"MESH","ARMATURE"}: o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    glb=out/"zephyra_character_v2.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb),use_selection=True,export_animations=True,export_skins=True,export_materials="EXPORT",export_nla_strips=True,export_force_sampling=True)
    # Render four angles using the same neutral studio setup.
    renders=[]
    if a.render:
        for key,cam in cams.items():
            scene.camera=cam; scene.render.filepath=str(out/f"zephyra_{key}.png")
            bpy.ops.render.render(write_still=True); renders.append(f"zephyra_{key}.png")
    manifest={
      "project":"CREATURE CLASH: WILDHAVEN","asset":"Zephyra","version":"V2 production blockout",
      "status":"generated_review_candidate","fidelity_tier":"articulated_stylized_blockout_not_final_sculpt",
      "blender_version":bpy.app.version_string,"source_blend":blend.name,"glb":glb.name,
      "preview_renders":renders,"animations":["Idle","Walk","Sprint","Glide","Bond"],
      "rig_bones":[b.name for b in rig.data.bones],
      "mesh_count":sum(1 for o in char.objects if o.type=="MESH"),
      "material_count":len({m.name for o in char.objects if o.type=="MESH" for m in o.data.materials if m}),
      "notes":["Three separate tails and two glider fins are represented as articulated components.",
               "This is an original V2 production candidate, not a final hand-sculpted asset.",
               "Weight-paint polish, facial controls, retopology, texture painting and in-game QA remain required."]
    }
    (out/"zephyra_v2_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
    # Structural sanity checks fail the build rather than silently publishing a broken file.
    assert glb.exists() and glb.stat().st_size>10000
    assert rig.data.bones.get("Tail_1_A") and rig.data.bones.get("Tail_2_A") and rig.data.bones.get("Tail_3_A")
    assert all(bpy.data.actions.get(n) for n in ["Idle","Walk","Sprint","Glide","Bond"])
    report={"status":"passed","glb_bytes":glb.stat().st_size,"blend_bytes":blend.stat().st_size,
            "bone_count":len(rig.data.bones),"mesh_count":manifest["mesh_count"],"animations":manifest["animations"]}
    (out/"zephyra_v2_validation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({"manifest":manifest,"validation":report},indent=2,ensure_ascii=False))

if __name__=="__main__": main()
