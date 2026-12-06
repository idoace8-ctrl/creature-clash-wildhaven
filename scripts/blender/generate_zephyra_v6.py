#!/usr/bin/env python3
"""Zephyra V6 — custom character art pass using the licensed Bake3D fox rig.

Keeps the organic skinned source body and authored source texture. Adds a
recognizable Wildhaven identity: two articulated wind tails (three-tail read
including the original plume), paired glider membranes, forehead wind crystal,
chest crest and custom Glide/Bond clips. Source is preserved in the .blend.
"""
from __future__ import annotations
import argparse, json, math, sys, hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

def arguments():
    av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--source",required=True)
    p.add_argument("--out",required=True)
    return p.parse_args(av)

def mat(name, color, rough=.5, metal=0.0, emission=None, strength=0.0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    if emission:
        key="Emission Color" if "Emission Color" in bs.inputs else "Emission"
        bs.inputs[key].default_value=(*emission,1)
        bs.inputs["Emission Strength"].default_value=strength
    return m

def world_to_arm(rig, p):
    return rig.matrix_world.inverted() @ Vector(p)

def add_bone(rig, name, head, tail, parent_name):
    arm=rig.data
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones=arm.edit_bones
    if bones.get(name):
        bones.remove(bones[name])
    b=bones.new(name)
    b.head=world_to_arm(rig,head)
    b.tail=world_to_arm(rig,tail)
    if parent_name and bones.get(parent_name):
        b.parent=bones[parent_name]
        b.use_connect=False
    bpy.ops.object.mode_set(mode="OBJECT")
    return name

def create_mesh_object(name, verts, faces, materials, collection, weights=None, rig=None, material_ids=None):
    mesh=bpy.data.meshes.new(name+"_Mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    for m in materials:
        mesh.materials.append(m)
    if material_ids:
        for poly,mid in zip(mesh.polygons,material_ids):
            poly.material_index=mid
    for poly in mesh.polygons:
        poly.use_smooth=True
    if weights:
        for bone_name, entries in weights.items():
            vg=obj.vertex_groups.new(name=bone_name)
            for idx,w in entries:
                if w>0:
                    vg.add([idx],float(w),"REPLACE")
    if rig:
        mod=obj.modifiers.new("Zephyra | Skin deformation","ARMATURE")
        mod.object=rig
        mod.use_deform_preserve_volume=True
    obj["wildhaven_custom_asset"]=True
    return obj

def create_tail_feather(side, collection, rig, mats):
    """Three sculptural, articulated wind plumes fanning from the fox's rump."""
    rows=32
    around=20
    verts=[]
    weights_base=[]
    weights_tip=[]
    if side==0:
        base_name="Zephyra_Tail_Center_Base"; tip_name="Zephyra_Tail_Center_Tip"; label="Center"
    elif side<0:
        base_name="Zephyra_Tail_L_Base"; tip_name="Zephyra_Tail_L_Tip"; label="Left"
    else:
        base_name="Zephyra_Tail_R_Base"; tip_name="Zephyra_Tail_R_Tip"; label="Right"
    for i in range(rows+1):
        t=i/rows
        smooth=t*t*(3-2*t)
        if side==0:
            cx=0.0; cy=.205+.60*t; cz=.305+.31*t+.035*math.sin(math.pi*t)
            width=.006+.092*(math.sin(math.pi*t)**.78)
        else:
            cx=side*(.02+.265*smooth); cy=.185+.58*t
            cz=.305+.285*t+.035*math.sin(math.pi*t)
            width=.006+.078*(math.sin(math.pi*t)**.78)
        thick=.36*width
        for j in range(around):
            angle=2*math.pi*j/around
            verts.append((cx+math.cos(angle)*width,cy+math.sin(angle)*.008,cz+math.sin(angle)*thick))
            idx=len(verts)-1
            tipw=max(0.0,min(1.0,(t-.34)/.48))
            weights_base.append((idx,1-tipw)); weights_tip.append((idx,tipw))
    faces=[]; face_mats=[]
    for i in range(rows):
        for j in range(around):
            v0=i*around+j; v1=i*around+(j+1)%around
            v2=(i+1)*around+(j+1)%around; v6=(i+1)*around+j
            faces.append((v0,v1,v2,v6)); face_mats.append(0 if i/rows<.55 else 1)
    faces.append(tuple(range(around-1,-1,-1))); face_mats.append(0)
    last=rows*around
    faces.append(tuple(last+j for j in range(around))); face_mats.append(1)
    obj=create_mesh_object("Zephyra | "+label+" gale-tail plume",verts,faces,
        [mats["tail"],mats["aqua"]],collection,
        {base_name:weights_base,tip_name:weights_tip},rig,face_mats)
    sub=obj.modifiers.new("Soft sculpted plume","SUBSURF")
    sub.levels=1; sub.render_levels=1
    return obj

def create_wing(side, collection, rig, mats):
    """Thin curved wind-glider membrane with raised veins."""
    nu,nv=22,12
    verts=[]
    wbase=[]
    wtip=[]
    for i in range(nu+1):
        u=i/nu
        # span from shoulder/back toward outer rear quarter
        x=side*(.035+.205*u)
        y=.105+.125*u
        z=.345+.045*u
        breadth=.052*(math.sin(math.pi*u)**.88)
        for j in range(nv+1):
            v=(j/nv)*2-1
            # Curved membrane, swept slightly upward at trailing edge.
            zz=z + v*breadth
            yy=y + .030*(1-v*v) + .010*v
            xx=x + side*.018*math.sin(math.pi*u)*(1-v*v)
            verts.append((xx,yy,zz))
            idx=len(verts)-1
            tipw=max(0.0,min(1.0,(u-.48)/.4))
            wbase.append((idx,1-tipw))
            wtip.append((idx,tipw))
    faces=[]
    mids=[]
    for i in range(nu):
        for j in range(nv):
            a=i*(nv+1)+j
            b=a+1
            c=(i+1)*(nv+1)+j+1
            d=(i+1)*(nv+1)+j
            faces.append((a,b,c,d)); mids.append(0 if j not in (0,nv-1) else 1)
    base_name="Zephyra_Glider_L_Base" if side<0 else "Zephyra_Glider_R_Base"
    tip_name="Zephyra_Glider_L_Tip" if side<0 else "Zephyra_Glider_R_Tip"
    obj=create_mesh_object("Zephyra | "+("Left" if side<0 else "Right")+" wind-glider",verts,faces,
                           [mats["membrane"],mats["aqua"]],collection,
                           {base_name:wbase,tip_name:wtip},rig,mids)
    solid=obj.modifiers.new("Membrane micro-thickness","SOLIDIFY")
    solid.thickness=.009
    solid.offset=0
    smooth=obj.modifiers.new("Membrane smoothness","SUBSURF")
    smooth.levels=1
    smooth.render_levels=1
    return obj

def add_curve(name, points, radius, material, collection, rig, bone_name):
    cu=bpy.data.curves.new(name+"_Curve","CURVE")
    cu.dimensions="3D"; cu.resolution_u=20
    cu.bevel_depth=radius; cu.bevel_resolution=4
    sp=cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points)-1)
    for p,bp in zip(points,sp.bezier_points):
        bp.co=p; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
    obj=bpy.data.objects.new(name,cu)
    collection.objects.link(obj)
    obj.data.materials.append(material)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj=bpy.context.object
    obj.name=name
    for poly in obj.data.polygons: poly.use_smooth=True
    vg=obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))),1.0,"REPLACE")
    mod=obj.modifiers.new("Zephyra | accessory rig","ARMATURE")
    mod.object=rig
    obj["wildhaven_custom_asset"]=True
    return obj

def add_crystal(collection, rig, mats):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,-.258,.512))
    crystal=bpy.context.object
    crystal.name="Zephyra | Heart of the Gale"
    crystal.scale=(.035,.020,.050)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    crystal.data.materials.append(mats["crystal"])
    for p in crystal.data.polygons: p.use_smooth=False
    for c in list(crystal.users_collection):
        if c!=collection: c.objects.unlink(crystal)
    vg=crystal.vertex_groups.new(name="head")
    vg.add(list(range(len(crystal.data.vertices))),1,"REPLACE")
    mod=crystal.modifiers.new("Zephyra | head follow","ARMATURE"); mod.object=rig
    # A small aged-gold bezel behind the crystal.
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.mesh.primitive_torus_add(major_radius=.035,minor_radius=.004,major_segments=32,minor_segments=8,
                                     location=(0,-.251,.508),rotation=(math.radians(90),0,0))
    bezel=bpy.context.object
    bezel.name="Zephyra | crystal gold bezel"
    bezel.data.materials.append(mats["gold"])
    for c in list(bezel.users_collection):
        if c!=collection: c.objects.unlink(bezel)
    vg=bezel.vertex_groups.new(name="head")
    vg.add(list(range(len(bezel.data.vertices))),1,"REPLACE")
    mod=bezel.modifiers.new("Zephyra | head follow","ARMATURE"); mod.object=rig
    return [crystal,bezel]

def color_grade_source():
    """Warm, slightly desaturate the orange fox coat without replacing its 2K texture."""
    changed=[]
    for material in bpy.data.materials:
        if material.name.lower() not in {"fox","material"} or not material.use_nodes:
            continue
        nodes=material.node_tree.nodes
        links=material.node_tree.links
        bs=nodes.get("Principled BSDF")
        if not bs: continue
        source=next((n for n in nodes if n.bl_idname=="ShaderNodeTexImage" and n.image),None)
        if source and not any(n.bl_idname=="ShaderNodeHueSaturation" and n.label=="Wildhaven fur grade" for n in nodes):
            hue=nodes.new("ShaderNodeHueSaturation")
            hue.label="Wildhaven fur grade"
            hue.name="Wildhaven fur grade"
            hue.inputs["Hue"].default_value=.515
            hue.inputs["Saturation"].default_value=.84
            hue.inputs["Value"].default_value=1.03
            hue.location=(source.location.x+240,source.location.y)
            links.new(source.outputs["Color"],hue.inputs["Color"])
            # Replace only the image-to-base-color link; preserve all other original texture channels.
            for link in list(bs.inputs["Base Color"].links):
                links.remove(link)
            links.new(hue.outputs["Color"],bs.inputs["Base Color"])
        changed.append(material.name)
    return changed


def create_detail_octahedron(name, center, scale, material, collection, rig, bone):
    c=Vector(center); sx,sy,sz=scale
    verts=[
        (c.x-sx,c.y,c.z),(c.x+sx,c.y,c.z),
        (c.x,c.y-sy,c.z),(c.x,c.y+sy,c.z),
        (c.x,c.y,c.z-sz),(c.x,c.y,c.z+sz)
    ]
    faces=[(0,2,5),(2,1,5),(1,3,5),(3,0,5),(2,0,4),(1,2,4),(3,1,4),(0,3,4)]
    weights={bone:[(i,1.0) for i in range(6)]}
    return create_mesh_object(name,verts,faces,[material],collection,weights,rig)

def create_fur_tuft(name, center, direction, width_axis, width, length, thickness,
                    material, collection, rig, bone):
    c=Vector(center); d=Vector(direction).normalized(); w=Vector(width_axis).normalized()
    n=d.cross(w).normalized()
    verts=[
        tuple(c-w*width), tuple(c+w*width),
        tuple(c+d*(length*.46)+n*thickness),
        tuple(c+d*length),
        tuple(c+d*(length*.46)-n*thickness)
    ]
    faces=[
        (0,1,2),(1,3,2),(3,4,2),(4,0,2),
        (2,1,0),(2,3,1),(2,4,3),(2,0,4)
    ]
    weights={bone:[(i,1.0) for i in range(len(verts))]}
    return create_mesh_object(name,verts,faces,[material],collection,weights,rig)

def create_v6_surface_details(collection, rig, mats):
    """Add compact, skinned fur layers and readable facial/paw details."""
    made=[]
    # Low-profile fur scales follow both flanks.
    z_rows=(.315,.385,.455)
    y_rows=(-.19,-.115,-.04,.035,.11,.185)
    index=0
    for side in (-1,1):
        for row,z in enumerate(z_rows):
            for col,y in enumerate(y_rows):
                index+=1
                material=mats["fur_light"] if (row+col)%2==0 else mats["fur_shadow"]
                center=(side*(.112+.002*(col%2)),y,z+.006*math.sin(col))
                direction=(side*.06,.98,.06 if row==2 else .01)
                bone="spine1" if row>=1 else "hips"
                made.append(create_fur_tuft(
                    f"Zephyra V6 | flank fur {index:02d}",center,direction,(1,0,-side*.06),
                    .010,.037,.004,material,collection,rig,bone
                ))

    # A restrained dorsal crest adds separation from the back silhouette.
    for i in range(10):
        y=-.19+i*.052
        x=(-1 if i%2 else 1)*.024
        made.append(create_fur_tuft(
            f"Zephyra V6 | dorsal crest {i+1:02d}",(x,y,.565),
            (0,.82,.48),(1,0,0),.012,.043,.006,
            mats["fur_shadow"],collection,rig,"spine1"
        ))

    # Short quills sit along three narrower, separately articulated tail plumes.
    for side in (-1,0,1):
        for k in range(1,5):
            t=k/5
            smooth=t*t*(3-2*t)
            x=0.0 if side==0 else side*(.02+.265*smooth)
            y=.185+.58*t
            z=.305+.31*t+.035*math.sin(math.pi*t)+.010
            bone=("Zephyra_Tail_Center_Base" if side==0 else
                  "Zephyra_Tail_L_Base" if side<0 else "Zephyra_Tail_R_Base")
            made.append(create_fur_tuft(
                f"Zephyra V6 | tail plume inlay {side} {k}",(x,y,z),
                (side*.10,1,.10),(1,0,0),.008,.032,.003,
                mats["fur_light"] if k%2 else mats["aqua"],collection,rig,bone
            ))

    # Eight small breast locks layer the chest instead of using one flat plate.
    for i in range(8):
        side=-1 if i<4 else 1
        row=i%4
        made.append(create_fur_tuft(
            f"Zephyra V6 | chest ruff {i+1:02d}",
            (side*(.018+.018*row),-.235,.335+.045*row),
            (side*.10,-.85,-.40),(1,0,0),.010,.034,.004,
            mats["fur_light"] if row%2==0 else mats["fur_shadow"],
            collection,rig,"chest"
        ))

    # Small face, ear and paw accents are individually weighted to the skeleton.
    made.append(create_detail_octahedron("Zephyra V6 | left amber eye",(-.052,-.278,.505),
                                         (.012,.006,.010),mats["eye"],collection,rig,"head"))
    made.append(create_detail_octahedron("Zephyra V6 | right amber eye",(.052,-.278,.505),
                                         (.012,.006,.010),mats["eye"],collection,rig,"head"))
    made.append(create_detail_octahedron("Zephyra V6 | left inner ear",(-.070,-.205,.565),
                                         (.014,.006,.022),mats["ear"],collection,rig,"earL"))
    made.append(create_detail_octahedron("Zephyra V6 | right inner ear",(.070,-.205,.565),
                                         (.014,.006,.022),mats["ear"],collection,rig,"earR"))
    for side in (-1,1):
        for y,foot in ((-.255,"front"),(.235,"rear")):
            made.append(create_detail_octahedron(
                f"Zephyra V6 | {foot} paw pad {side}",
                (side*.068,y,.055),(.018,.014,.006),mats["paw"],collection,rig,"hips"
            ))
            for claw_index,offset in enumerate((-.012,.012),1):
                made.append(create_detail_octahedron(
                    f"Zephyra V6 | {foot} claw {side} {claw_index}",
                    (side*.068+offset,y-.012,.050),(.004,.010,.003),
                    mats["claw"],collection,rig,"hips"
                ))
    return made

def ensure_mesh_uvs(character_collection):
    """Unwrap all newly-authored meshes for reliable PBR export."""
    for obj in list(character_collection.objects):
        if obj.type!="MESH" or obj.data.uv_layers:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=.02)
        bpy.ops.object.mode_set(mode="OBJECT")
        obj.select_set(False)

def generated_image(name, rgba, width, height, non_color=False):
    image=bpy.data.images.new(name,width=width,height=height,alpha=True,float_buffer=False)
    image.pixels.foreach_set(np.asarray(rgba,dtype=np.float32).reshape(-1))
    if non_color:
        image.colorspace_settings.name="Non-Color"
    image.pack()
    return image

def apply_complete_pbr_materials():
    """Pack a distinct base-colour, metallic-roughness and normal map per material."""
    height=128; width=128
    yy,xx=np.mgrid[0:height,0:width].astype(np.float32)
    for material_index,material in enumerate(list(bpy.data.materials)):
        if not material.use_nodes:
            material.use_nodes=True
        nodes=material.node_tree.nodes
        links=material.node_tree.links
        bs=nodes.get("Principled BSDF")
        if bs is None:
            continue
        seed=material_index+1
        pattern=(np.sin((xx+seed*7)*.19)*np.cos((yy-seed*11)*.17)*.5+
                 np.sin((xx+yy+seed*13)*.071)*.25)
        pattern=np.clip(pattern,-1,1)

        # Preserve the original fox albedo when available; create unique albedo
        # images for every custom Wildhaven material.
        base_node=next((node for node in nodes if node.bl_idname=="ShaderNodeTexImage"
                        and node.image is not None),None)
        if base_node is None:
            base_color=np.array(material.diffuse_color[:3],dtype=np.float32)
            shade=(.94+.07*pattern)[...,None]
            rgb=np.clip(shade*base_color[None,None,:],0,1)
            rgba=np.concatenate([rgb,np.ones((height,width,1),dtype=np.float32)],axis=2)
            base_image=generated_image(f"V6_{material.name}_BaseColor",rgba,width,height)
            base_node=nodes.new("ShaderNodeTexImage")
            base_node.name=f"V6_{material.name}_BaseColor"
            base_node.image=base_image
            base_node.location=(-520,260)
        base_node.image.pack()
        base_node.image.colorspace_settings.name="sRGB"
        for link in list(bs.inputs["Base Color"].links):
            links.remove(link)
        links.new(base_node.outputs["Color"],bs.inputs["Base Color"])

        roughness=float(bs.inputs["Roughness"].default_value) if not bs.inputs["Roughness"].is_linked else .48
        metallic=float(bs.inputs["Metallic"].default_value) if not bs.inputs["Metallic"].is_linked else .08
        mr=np.zeros((height,width,4),dtype=np.float32)
        mr[:,:,1]=np.clip(roughness+.08*pattern,0.08,1.0)
        mr[:,:,2]=np.clip(metallic+.05*pattern,0.0,1.0)
        mr[:,:,3]=1.0
        mr_image=generated_image(f"V6_{material.name}_MetalRough",mr,width,height,True)
        mr_node=nodes.new("ShaderNodeTexImage")
        mr_node.name=f"V6_{material.name}_MetalRough"
        mr_node.image=mr_image
        mr_node.location=(-520,40)
        separate=nodes.new("ShaderNodeSeparateColor")
        separate.mode="RGB"
        separate.location=(-260,40)
        links.new(mr_node.outputs["Color"],separate.inputs["Color"])
        for socket in ("Roughness","Metallic"):
            for link in list(bs.inputs[socket].links):
                links.remove(link)
        links.new(separate.outputs["Green"],bs.inputs["Roughness"])
        links.new(separate.outputs["Blue"],bs.inputs["Metallic"])

        normal_map=np.zeros((height,width,4),dtype=np.float32)
        normal_map[:,:,0]=np.clip(.5+.10*np.gradient(pattern,axis=1),0,1)
        normal_map[:,:,1]=np.clip(.5+.10*np.gradient(pattern,axis=0),0,1)
        normal_map[:,:,2]=1.0
        normal_map[:,:,3]=1.0
        normal_image=generated_image(f"V6_{material.name}_Normal",normal_map,width,height,True)
        normal_node=nodes.new("ShaderNodeTexImage")
        normal_node.name=f"V6_{material.name}_Normal"
        normal_node.image=normal_image
        normal_node.location=(-520,-180)
        normal=nodes.new("ShaderNodeNormalMap")
        normal.location=(-260,-180)
        normal.inputs["Strength"].default_value=.42
        links.new(normal_node.outputs["Color"],normal.inputs["Color"])
        for link in list(bs.inputs["Normal"].links):
            links.remove(link)
        links.new(normal.outputs["Normal"],bs.inputs["Normal"])


def create_actions(rig):
    rig.animation_data_create()
    # Use non-conflicting, additive actions that animate only the new appendages
    # (the imported source remains in its own actions/NLA strips).
    def make(name,frames,poses):
        act=bpy.data.actions.new(name)
        rig.animation_data.action=act
        for frame,pose in zip(frames,poses):
            bpy.context.scene.frame_set(frame)
            for bn,rot in pose.items():
                pb=rig.pose.bones.get(bn)
                if pb:
                    pb.rotation_mode="XYZ"
                    pb.rotation_euler=rot
                    pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bn)
        track=rig.animation_data.nla_tracks.new()
        track.name=name
        strip=track.strips.new(name,frames[0],act)
        strip.name=name
        strip.action_frame_start=frames[0]
        strip.action_frame_end=frames[-1]
    make("Zephyra_Glide",[1,12,24],[
        {"Zephyra_Glider_L_Base":(0,0,-.20),"Zephyra_Glider_R_Base":(0,0,.20),
         "Zephyra_Glider_L_Tip":(0,0,-.12),"Zephyra_Glider_R_Tip":(0,0,.12),
         "Zephyra_Tail_L_Base":(.12,0,-.08),"Zephyra_Tail_Center_Base":(.05,0,0),"Zephyra_Tail_R_Base":(-.12,0,.08)},
        {"Zephyra_Glider_L_Base":(0,0,-.82),"Zephyra_Glider_R_Base":(0,0,.72),
         "Zephyra_Glider_L_Tip":(0,0,-.25),"Zephyra_Glider_R_Tip":(0,0,.25),
         "Zephyra_Tail_L_Base":(.20,0,-.16),"Zephyra_Tail_Center_Base":(.10,0,0),"Zephyra_Tail_R_Base":(-.20,0,.16)},
        {"Zephyra_Glider_L_Base":(0,0,-.20),"Zephyra_Glider_R_Base":(0,0,.20),
         "Zephyra_Glider_L_Tip":(0,0,-.12),"Zephyra_Glider_R_Tip":(0,0,.12),
         "Zephyra_Tail_L_Base":(.12,0,-.08),"Zephyra_Tail_R_Base":(-.12,0,.08)}
    ])
    make("Zephyra_Bond",[1,10,20,30],[
        {"head":(0,0,0),"Zephyra_Tail_L_Base":(0,0,-.08),"Zephyra_Tail_Center_Base":(0,0,0),"Zephyra_Tail_R_Base":(0,0,.08)},
        {"head":(-.10,0,.10),"Zephyra_Tail_L_Base":(.10,0,-.16),"Zephyra_Tail_Center_Base":(.08,0,.04),"Zephyra_Tail_R_Base":(-.10,0,.16)},
        {"head":(.04,0,-.04),"Zephyra_Tail_L_Base":(-.10,0,-.08),"Zephyra_Tail_R_Base":(.10,0,.08)},
        {"head":(0,0,0),"Zephyra_Tail_L_Base":(0,0,-.08),"Zephyra_Tail_R_Base":(0,0,.08)}
    ])
    rig.animation_data.action=None
    for track in rig.animation_data.nla_tracks:
        track.mute=False
    bpy.context.scene.frame_set(1)

def render_setup(scene,studio,char):
    # Compute the actual imported character bounds from object-space bounds
    # transformed through the full parent hierarchy. Do not delete glTF empties:
    # they can carry axis/scale transforms for the original skinned mesh.
    points=[]
    for obj in char.objects:
        if obj.type=="MESH":
            for corner in obj.bound_box:
                points.append(obj.matrix_world @ Vector(corner))
    if not points:
        raise RuntimeError("Cannot frame Zephyra: no mesh bounds found")
    mins=Vector((min(p[i] for p in points) for i in range(3)))
    maxs=Vector((max(p[i] for p in points) for i in range(3)))
    size=maxs-mins
    center=(mins+maxs)*.5
    target=center+Vector((0,0,max(.015,float(size.z)*.08)))

    engines={e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    scene.render.resolution_x=1400
    scene.render.resolution_y=1400
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA"
    scene.render.image_settings.compression=18
    scene.view_settings.view_transform="AgX"
    scene.render.film_transparent=False
    world=scene.world or bpy.data.worlds.new("Wildhaven | Zephyra portrait studio")
    scene.world=world
    world.use_nodes=True
    world.node_tree.nodes["Background"].inputs["Color"].default_value=(.018,.034,.052,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=.34

    def area(name,loc,power,radius,color):
        d=bpy.data.lights.new(name,"AREA")
        d.energy=power
        d.shape="DISK"
        d.size=radius
        d.color=color
        o=bpy.data.objects.new(name,d)
        studio.objects.link(o)
        o.location=loc
        o.rotation_euler=(target-o.location).to_track_quat("-Z","Y").to_euler()

    # Use softboxes without a bright floor plane; this keeps the model readable
    # and prevents a ground surface from filling/exposing the whole preview.
    span=max(float(size.length),.8)
    area("KEY | warm sculpting softbox",target+Vector((1.6,-1.8,2.1))*span,420,2.2,(1.0,.78,.58))
    area("FILL | sky cyan",target+Vector((-1.8,-.8,1.1))*span,300,2.6,(.46,.72,1.0))
    area("RIM | teal edge",target+Vector((.2,1.8,1.6))*span,520,1.6,(.22,.92,.88))
    area("TOP | soft warm",target+Vector((0,0,2.6))*span,240,2.8,(1.0,.92,.78))

    distance=max(span*1.62,1.45)
    height=max(float(size.z),.5)
    def cam(name,offset,lens=68):
        d=bpy.data.cameras.new(name)
        o=bpy.data.objects.new(name,d)
        studio.objects.link(o)
        o.location=target+offset
        o.rotation_euler=(target-o.location).to_track_quat("-Z","Y").to_euler()
        d.lens=lens
        d.dof.use_dof=False
        return o
    cameras={
      "three_quarter":cam("CAM | Zephyra Hero 3Q",Vector((.62*distance, -.86*distance, .28*height)),88),
      "front":cam("CAM | Zephyra Front",Vector((0,-distance,.18*height)),72),
      "side":cam("CAM | Zephyra Side",Vector((distance,0,.18*height)),72),
      "back":cam("CAM | Zephyra Back",Vector((0,distance,.18*height)),72),
      "portrait":cam("CAM | Zephyra Portrait",Vector((.48*distance,-.72*distance,.32*height)),84)
    }
    return cameras

def main():
    a=arguments()
    out=Path(a.out).resolve(); out.mkdir(parents=True,exist_ok=True)
    source=Path(a.source).resolve()
    if not source.exists(): raise FileNotFoundError(source)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    char=bpy.data.collections.new("ZEPHYRA V6 | Character")
    scene.collection.children.link(char)
    studio=bpy.data.collections.new("STUDIO ONLY | Never export")
    scene.collection.children.link(studio)
    bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[char.name]
    bpy.ops.import_scene.gltf(filepath=str(source))
    imported=list(scene.objects)
    for obj in imported:
        for old in list(obj.users_collection):
            if old!=char:
                old.objects.unlink(obj)
        if char not in obj.users_collection:
            char.objects.link(obj)
    # The Bake3D source GLB contains exactly one skinned mesh named "model".
    # Blender's import context can leave behind a default, unskinned Icosphere
    # that is not present in the source GLB. Remove only non-skinned mesh helpers;
    # never touch the original skinned character mesh.
    rigs=[o for o in imported if o.type=="ARMATURE"]
    meshes=[o for o in imported if o.type=="MESH"]
    if len(rigs)!=1:
        raise RuntimeError(f"Expected one armature, got {len(rigs)}")
    source_meshes=[]
    discarded_import_helpers=[]
    for obj in meshes:
        has_armature_modifier=any(m.type=="ARMATURE" and m.object==rigs[0] for m in obj.modifiers)
        has_skin_groups=len(obj.vertex_groups)>0
        if has_armature_modifier and has_skin_groups:
            source_meshes.append(obj)
        else:
            discarded_import_helpers.append({
                "name":obj.name,
                "dimensions":[round(float(v),5) for v in obj.dimensions],
                "parent":obj.parent.name if obj.parent else None,
                "reason":"not part of the skinned Bake3D character mesh"
            })
            bpy.data.objects.remove(obj,do_unlink=True)
    if len(source_meshes)!=1:
        raise RuntimeError(f"Expected exactly one skinned Bake3D character mesh after helper cleanup, got {len(source_meshes)}")
    meshes=source_meshes
    # Only keep pointers to live imported objects; removed Blender RNA objects
    # become invalid and must never be queried again.
    imported_object_ids={rigs[0].as_pointer(), *(o.as_pointer() for o in meshes)}
    source_mesh_ids={o.as_pointer() for o in meshes}
    source_triangles=sum(max(0,len(poly.vertices)-2) for obj in meshes for poly in obj.data.polygons)
    source_mesh_details=[{
        "name":o.name,
        "parent":o.parent.name if o.parent else None,
        "dimensions":[round(float(v),5) for v in o.dimensions],
        "matrix_world":[[round(float(v),6) for v in row] for row in o.matrix_world]
    } for o in meshes]
    rig=rigs[0]
    # Preserve imported EMPTY nodes: glTF may use them to carry mesh and rig transforms.
    # Only remove stray cameras/lights from the source asset.
    for obj in list(char.objects):
        if obj.type in {"CAMERA","LIGHT"}:
            bpy.data.objects.remove(obj,do_unlink=True)
    texture_grade=color_grade_source()
    # New appendage bones use world-space coordinates converted to armature local.
    add_bone(rig,"Zephyra_Tail_L_Base",(-.015,.12,.278),(-.12,.37,.39),"hips")
    add_bone(rig,"Zephyra_Tail_L_Tip",(-.12,.37,.39),(-.30,.76,.59),"Zephyra_Tail_L_Base")
    add_bone(rig,"Zephyra_Tail_Center_Base",(0,.12,.292),(0,.46,.47),"hips")
    add_bone(rig,"Zephyra_Tail_Center_Tip",(0,.46,.47),(0,.82,.68),"Zephyra_Tail_Center_Base")
    add_bone(rig,"Zephyra_Tail_R_Base",(.015,.12,.278),(.12,.37,.39),"hips")
    add_bone(rig,"Zephyra_Tail_R_Tip",(.12,.37,.39),(.30,.76,.59),"Zephyra_Tail_R_Base")
    add_bone(rig,"Zephyra_Glider_L_Base",(-.045,.10,.345),(-.13,.18,.375),"chest")
    add_bone(rig,"Zephyra_Glider_L_Tip",(-.13,.18,.375),(-.25,.24,.40),"Zephyra_Glider_L_Base")
    add_bone(rig,"Zephyra_Glider_R_Base",(.045,.10,.345),(.13,.18,.375),"chest")
    add_bone(rig,"Zephyra_Glider_R_Tip",(.13,.18,.375),(.25,.24,.40),"Zephyra_Glider_R_Base")
    mats={
      "tail":mat("ZEPHYRA | deep wind-jade",(.018,.20,.22),.39,.10),
      "aqua":mat("ZEPHYRA | luminous airstream",(.12,.63,.67),.28,.12,(.035,.24,.26),.26),
      "membrane":mat("ZEPHYRA | glider jade membrane",(.025,.26,.28),.42,.08),
      "crystal":mat("ZEPHYRA | heart of the gale",(.11,.72,.78),.18,.2,(.05,.42,.48),1.1),
      "gold":mat("ZEPHYRA | weathered sun-bronze",(.64,.38,.14),.34,.56),
      "fur_light":mat("ZEPHYRA V6 | silver-jade fur",(.30,.62,.60),.58,.02),
      "fur_shadow":mat("ZEPHYRA V6 | deep teal fur",(.025,.13,.16),.68,.01),
      "paw":mat("ZEPHYRA V6 | warm paw leather",(.20,.095,.065),.76,0.0),
      "claw":mat("ZEPHYRA V6 | ivory claw",(.83,.73,.53),.42,.04),
      "eye":mat("ZEPHYRA V6 | amber eye",(.95,.43,.07),.2,.16,(.52,.15,.015),.35),
      "ear":mat("ZEPHYRA V6 | rose inner ear",(.38,.105,.10),.72,0.0)
    }
    custom=[]
    custom.append(create_tail_feather(-1,char,rig,mats))
    custom.append(create_tail_feather(0,char,rig,mats))
    custom.append(create_tail_feather(1,char,rig,mats))
    custom.append(create_wing(-1,char,rig,mats))
    custom.append(create_wing(1,char,rig,mats))
    add_curve("Zephyra | left glider gold vein",[(-.045,.105,.35),(-.11,.16,.37),(-.20,.21,.39),(-.245,.24,.40)],.0024,mats["gold"],char,rig,"Zephyra_Glider_L_Base")
    add_curve("Zephyra | right glider gold vein",[(.045,.105,.35),(.11,.16,.37),(.20,.21,.39),(.245,.24,.40)],.0024,mats["gold"],char,rig,"Zephyra_Glider_R_Base")
    # Luminous spines make the three individual tail plumes read clearly.
    add_curve("Zephyra | center tail spine",[(0,.22,.315),(0,.50,.49),(0,.82,.67)],.0028,mats["aqua"],char,rig,"Zephyra_Tail_Center_Base")
    add_curve("Zephyra | left tail spine",[(-.025,.21,.315),(-.13,.45,.46),(-.30,.76,.59)],.0025,mats["aqua"],char,rig,"Zephyra_Tail_L_Base")
    add_curve("Zephyra | right tail spine",[(.025,.21,.315),(.13,.45,.46),(.30,.76,.59)],.0025,mats["aqua"],char,rig,"Zephyra_Tail_R_Base")
    # Two subtle rib accents per compact shoulder fin.
    for side in (-1,1):
        bone="Zephyra_Glider_L_Base" if side<0 else "Zephyra_Glider_R_Base"
        for k,offset in enumerate((-.3,.3),1):
            x0=side*(.07+.025*k); x1=side*(.19+.025*k)
            z0=.345+offset*.018; z1=.385+offset*.022
            add_curve(f"Zephyra | compact glider rib {side} {k}",[(x0,.13,z0),(side*.14,.18,z0+.012),(x1,.23,z1)],.0012,mats["aqua"],char,rig,bone)
    add_curve("Zephyra | chest wind sigil",[(-.035,-.218,.32),(0,-.23,.35),(.035,-.218,.32)],.007,mats["gold"],char,rig,"chest")
    custom.extend(add_crystal(char,rig,mats))
    custom.extend(create_v6_surface_details(char,rig,mats))
    apply_complete_pbr_materials()
    ensure_mesh_uvs(char)
    # The source GLB has no Icosphere object. Remove any accidental default
    # primitive left behind by Blender operator selection/context.
    stray=[o for o in list(char.objects)
           if o.type=="MESH" and o.name=="Icosphere" and o.as_pointer() not in imported_object_ids]
    for obj in stray:
        bpy.data.objects.remove(obj,do_unlink=True)
    # An imported object with the same name is part of the source hierarchy and
    # must not be deleted. Only operator-created extras are eligible for cleanup.
    create_actions(rig)
    # Non-destructive export LOD on the imported skinned body; source .blend retains
    # the untouched high-quality master and modifier is evaluated for GLB output.
    # source is about 60K triangles. Use mild decimation first to preserve the texture silhouette.
    decimate_ratios=[]
    live_source_meshes=[o for o in char.objects if o.type=="MESH" and o.as_pointer() in source_mesh_ids]
    if len(live_source_meshes)!=len(source_mesh_ids):
        raise RuntimeError(f"Source mesh hierarchy changed unexpectedly: expected {len(source_mesh_ids)}, found {len(live_source_meshes)}")
    for obj in live_source_meshes:
        dec=obj.modifiers.new("Wildhaven mobile LOD | non-destructive","DECIMATE")
        dec.ratio=.58
        dec.use_collapse_triangulate=True
        decimate_ratios.append(dec.ratio)
    scene.frame_set(1)
    cams=render_setup(scene,studio,char)
    # Hero preview with the head and three-tail silhouette visible.
    renders=[]
    for name,cam in cams.items():
        scene.camera=cam
        scene.render.filepath=str(out/f"zephyra_v6_{name}.png")
        bpy.ops.render.render(write_still=True)
        renders.append(f"zephyra_v6_{name}.png")
    blend=out/"Zephyra_Character_V6.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    # Export only character mesh + rig; exclude floor, cameras and studio lights.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in list(char.objects):
        if obj.type in {"MESH","ARMATURE"}:
            obj.select_set(True)
    bpy.context.view_layer.objects.active=rig
    glb=out/"zephyra_character_v6.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format="GLB",use_selection=True,
        export_animations=True,export_skins=True,export_materials="EXPORT",
        export_nla_strips=True,export_force_sampling=True)
    if not glb.exists() or glb.stat().st_size<25000:
        raise RuntimeError("GLB export missing or unexpectedly small")
    # Read GLB JSON chunk to verify exported clips and meshes.
    raw=glb.read_bytes()
    if raw[:4]!=b"glTF": raise RuntimeError("Exported file is not a GLB")
    jlen=int.from_bytes(raw[12:16],"little")
    gltf=json.loads(raw[20:20+jlen].decode("utf-8"))
    animation_names=[a.get("name","<unnamed>") for a in gltf.get("animations",[])]
    node_names=[n.get("name","") for n in gltf.get("nodes",[])]
    required=["Zephyra_Tail_L_Base","Zephyra_Tail_Center_Base","Zephyra_Tail_R_Base","Zephyra_Glider_L_Base","Zephyra_Glider_R_Base"]
    missing=[n for n in required if n not in node_names]
    if missing: raise RuntimeError(f"GLB lost custom bones: {missing}")
    if len(gltf.get("skins",[]))<1: raise RuntimeError("GLB contains no skins")
    if not any("Glide" in n for n in animation_names): raise RuntimeError(f"Custom Glide clip missing: {animation_names}")
    # Copy original model and record attribution so source stays traceable.
    source_copy=out/"Bake3D_Fox_Source_CC_BY_4.0.glb"
    source_copy.write_bytes(source.read_bytes())
    report={
      "status":"passed",
      "asset":"Zephyra V6 — licensed organic base + Wildhaven redesign",
      "fidelity_tier":"custom_stylized_character_pass_candidate_requires_visual_and_gameplay_review",
      "source_asset":"Fox by Bake3D",
      "source_url":"https://bake3d.ai",
      "license":"CC BY 4.0",
      "attribution":"Fox by Bake3D (https://bake3d.ai), licensed under CC BY 4.0. Modified and adapted as Zephyra for Creature Clash: Wildhaven.",
      "source_triangles":source_triangles,
      "mobile_decimate_ratio":decimate_ratios,
      "source_mesh_count":len(source_mesh_ids),
      "source_mesh_details":source_mesh_details,
      "discarded_import_helpers":discarded_import_helpers,
      "custom_mesh_count":sum(1 for o in char.objects if o.type=="MESH")-len(meshes),
      "bone_count":len(rig.data.bones),
      "custom_bones":required,
      "skin_count":len(gltf.get("skins",[])),
      "gltf_animation_names":animation_names,
      "gltf_mesh_count":len(gltf.get("meshes",[])),
      "gltf_material_count":len(gltf.get("materials",[])),
      "source_texture_grade":texture_grade,
      "render_previews":renders,
      "glb_bytes":glb.stat().st_size,
      "blend_bytes":blend.stat().st_size,
      "glb_sha256":hashlib.sha256(raw).hexdigest(),
      "notes":[
        "The organic skinned Bake3D fox body and original texture are retained as the base.",
        "V4 visual pass enlarges and separates the two wind-tail plumes, refines the glider silhouette, adds four membrane ribs per side and tighter hero framing.",
        "Three separately articulated wind plumes form a visible fan behind the fox.",
        "Compact shoulder fins, luminous tail spines and a forehead wind crystal establish Zephyra identity.",
        "This is a custom production candidate, not yet accepted as final; validate in the Babylon game camera and on Android."
      ]
    }
    (out/"zephyra_v6_manifest.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=="__main__":
    main()
