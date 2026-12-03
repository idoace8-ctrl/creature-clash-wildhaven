#!/usr/bin/env python3
"""Wildhaven Character Art V2: rigged Trainer + Zephyra prototypes.
Run with Blender 4.x: blender -b --python generate_character_art_v2.py -- --output-dir ./out
Creates editable .blend, skinned GLB files, previews and validation manifest.
"""
import bpy, math, json, os, sys, struct, random
from pathlib import Path
from mathutils import Vector

SEED=24017
random.seed(SEED)
def cli_args():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    out=Path('./wildhaven_character_art_v2')
    for i,a in enumerate(args):
        if a=='--output-dir' and i+1<len(args): out=Path(args[i+1])
    out.mkdir(parents=True,exist_ok=True)
    return out
OUT=cli_args()

def clear_scene():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes,bpy.data.curves,bpy.data.materials,bpy.data.cameras,bpy.data.lights,bpy.data.armatures):
        for d in list(datablocks):
            if d.users==0: datablocks.remove(d)
def active(obj):
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active=obj
def apply_transform(obj):
    active(obj); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)

# ---------- image/material authoring ----------
MATS={}
def color_texture(name, base, accent=None, size=256, pattern='soft'):
    img=bpy.data.images.new(name,width=size,height=size,alpha=True); pixels=[]
    for y in range(size):
        for x in range(size):
            u=x/size; v=y/size
            n=(math.sin(u*43+math.sin(v*13)*1.7)+math.sin(v*57+u*9)*.55+math.sin((u+v)*91)*.22)/2
            if pattern=='cloth': n+=.12*math.sin(x*.75)+.08*math.sin(y*1.2)
            elif pattern=='fur': n+=.18*math.sin(x*.45+math.sin(y*.06)*2.5)
            elif pattern=='leather': n+=.16*math.sin(u*12)*math.sin(v*17)
            elif pattern=='crystal': n+=.22*math.sin(u*17+v*11)
            n=max(-1,min(1,n*.10)); mix=0.0
            if accent:
                band=.5+.5*math.sin(v*math.pi*4+math.sin(u*8)); mix=max(0,(band-.78)*.75)
            c=[max(0,min(1,base[k]*(1+n)*(1-mix)+(accent[k] if accent else base[k])*mix)) for k in range(3)]
            pixels.extend([c[0],c[1],c[2],1.0])
    img.pixels.foreach_set(pixels); img.pack(); return img
def mat(name, base, rough=.72, metal=0.0, accent=None, emit=0.0, pattern='soft'):
    m=bpy.data.materials.new(name); m.diffuse_color=(*base,1); m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
    if emit>0:
        e=bs.inputs.get('Emission Color') or bs.inputs.get('Emission')
        if e: e.default_value=(*base,1)
        es=bs.inputs.get('Emission Strength')
        if es: es.default_value=emit
    tex=color_texture(name+'_BaseColor',base,accent,256,pattern)
    tn=nt.nodes.new('ShaderNodeTexImage'); tn.image=tex; tn.interpolation='Linear'
    nt.links.new(tn.outputs['Color'],bs.inputs['Base Color']); nt.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
    m['wildhaven_roughness']=rough; m['wildhaven_metallic']=metal; MATS[name]=m; return m
def init_materials():
    mat('Trainer_Teal_Cloth',(.045,.23,.22),.82,0,(.10,.40,.37),pattern='cloth')
    mat('Trainer_Cream_Linen',(.78,.71,.56),.92,0,(.92,.84,.68),pattern='cloth')
    mat('Trainer_Dark_Pine',(.07,.12,.11),.87,0,(.12,.20,.17),pattern='cloth')
    mat('Trainer_Leather',(.25,.105,.055),.73,0,(.40,.21,.10),pattern='leather')
    mat('Trainer_Boot',(.105,.07,.055),.78,0,(.20,.12,.08),pattern='leather')
    mat('Trainer_Brass',(.62,.35,.10),.34,.72,(.86,.60,.20),pattern='metal')
    mat('Trainer_Crystal',(.02,.55,.63),.18,.22,(.22,.90,.93),.28,pattern='crystal')
    mat('Trainer_Skin',(.70,.43,.29),.83,0,(.86,.62,.43),pattern='soft')
    mat('Trainer_Hair',(.11,.055,.035),.88,0,(.28,.13,.07),pattern='fur')
    mat('Zephyra_Fur_Ivory',(.82,.75,.61),.91,0,(.96,.90,.77),pattern='fur')
    mat('Zephyra_Fur_Sand',(.48,.28,.13),.92,0,(.72,.52,.31),pattern='fur')
    mat('Zephyra_Fur_Cream',(.95,.87,.73),.89,0,(1.0,.96,.85),pattern='fur')
    mat('Zephyra_Midnight_Mask',(.055,.075,.12),.68,.02,(.10,.13,.20),pattern='fur')
    mat('Zephyra_Wind_Teal',(.02,.42,.43),.42,.12,(.05,.70,.68),pattern='soft')
    mat('Zephyra_Ice_Cyan',(.20,.78,.78),.24,.15,(.58,.98,.94),.18,pattern='crystal')
    mat('Zephyra_Deep_Teal',(.025,.20,.25),.43,.12,(.08,.38,.42),pattern='fur')
    mat('Zephyra_Eye_Obsidian',(.012,.018,.03),.16,.08,pattern='crystal')
    mat('Zephyra_Eye_Glow',(.16,.88,.91),.18,.15,(.36,1.0,1.0),.42,pattern='crystal')
    mat('Zephyra_Nose',(.10,.12,.15),.4,.02,pattern='soft')
    mat('Zephyra_Paw',(.34,.25,.17),.90,0,(.50,.39,.27),pattern='fur')
    mat('Zephyra_Claw',(.74,.78,.72),.32,.2,pattern='crystal')
    mat('Zephyra_Gold',(.65,.40,.12),.34,.72,(.92,.68,.25),pattern='metal')

# ---------- mesh helpers / skin weighting ----------
CHAR_PARTS=[]
def add_ellipsoid(name, loc, scale, material, bone, rot=(0,0,0), seg=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale; apply_transform(o)
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.append(MATS[material]); o['skin_bone']=bone; CHAR_PARTS.append(o); return o
def add_capsule(name, a, b, radius, material, bone, aspect=(1,1), seg=18):
    a=Vector(a); b=Vector(b); d=b-a; mid=(a+b)*.5
    o=add_ellipsoid(name,mid,(radius*aspect[0],d.length*.5+radius*.35,radius*aspect[1]),material,bone,seg=seg,rings=14)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,1,0)).rotation_difference(d.normalized()); apply_transform(o); return o
def add_cone_between(name,a,b,r1,r2,material,bone,vertices=12):
    a=Vector(a); b=Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r1,radius2=r2,depth=d.length,location=(a+b)*.5)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized()); apply_transform(o)
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.append(MATS[material]); o['skin_bone']=bone; CHAR_PARTS.append(o); return o
def add_curve_tube(name,points,bevel,material,bone,resolution=3):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.resolution_u=16; c.bevel_depth=bevel; c.bevel_resolution=resolution
    sp=c.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for p,co in zip(sp.bezier_points,points):p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(MATS[material])
    active(o);bpy.ops.object.convert(target='MESH');o=bpy.context.object;o['skin_bone']=bone;CHAR_PARTS.append(o)
    for p in o.data.polygons:p.use_smooth=True
    return o
def add_leaf(name,base,tip,width,material,bone,thickness=.045):
    base=Vector(base);tip=Vector(tip);d=(tip-base).normalized();up=Vector((0,1,0))
    if abs(d.dot(up))>.88:up=Vector((1,0,0))
    side=d.cross(up).normalized();normal=d.cross(side).normalized();verts=[];faces=[];steps=10
    for i in range(steps+1):
        t=i/steps;center=base.lerp(tip,t)+normal*math.sin(math.pi*t)*width*.15;w=width*(math.sin(math.pi*t)**.78)*(.95-.22*t)
        verts += [center-side*w,center+normal*thickness*math.sin(math.pi*t),center+side*w]
    for i in range(steps):
        a=i*3;b=(i+1)*3;faces.extend([(a,b,a+1),(a+1,b,b+1),(a+1,b+1,b+2),(a+1,b+2,a+2)])
    me=bpy.data.meshes.new(name+'_Mesh');me.from_pydata(verts,[],faces);me.materials.append(MATS[material]);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o['skin_bone']=bone;CHAR_PARTS.append(o)
    for p in o.data.polygons:p.use_smooth=True
    return o


def remesh_skin_region(parts,rig,name,material,bones,voxel=.04):
    """Fuse core forms into one organic surface and compute spatial multi-bone weights."""
    members=[o for o in parts if o and o.type=='MESH']
    if len(members)<2: raise ValueError("Remesh region needs at least two mesh parts: "+name)
    old_names={o.name for o in members}
    # Remove references before Blender deletes the joined source objects.
    CHAR_PARTS[:]=[o for o in CHAR_PARTS if o.name not in old_names]
    # Bake all transforms to model-local coordinates before joining.
    for o in members:
        active(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in members:o.select_set(True)
    bpy.context.view_layer.objects.active=members[0]
    bpy.ops.object.join();merged=bpy.context.object;merged.name=name
    merged.data.materials.clear();merged.data.materials.append(MATS[material])
    rem=merged.modifiers.new("Organic_Voxel_Remesh","REMESH");rem.mode='VOXEL';rem.voxel_size=voxel;rem.use_smooth_shade=True
    active(merged);bpy.ops.object.modifier_apply(modifier=rem.name)
    sm=merged.modifiers.new("Organic_Surface_Soften","SMOOTH");sm.factor=0.85;sm.iterations=5
    active(merged);bpy.ops.object.modifier_apply(modifier=sm.name)
    for p in merged.data.polygons:p.use_smooth=True
    merged['spatial_bones']=','.join(bones);merged['wildhaven_remesh_voxel']=voxel
    # Register the fused mesh as the replacement for the consumed core parts.
    CHAR_PARTS.append(merged)
    return merged

def make_armature(name,bones):
    arm=bpy.data.armatures.new(name+'_Data');rig=bpy.data.objects.new(name,arm);bpy.context.collection.objects.link(rig);active(rig);bpy.ops.object.mode_set(mode='EDIT');eb={}
    for n,(head,tail,parent) in bones.items():
        b=arm.edit_bones.new(n);b.head=head;b.tail=tail;eb[n]=b
        if parent and parent in eb:b.parent=eb[parent]
    bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True;rig.display_type='WIRE';rig['wildhaven_rig_version']='2.0';return rig
def bind_parts(rig,parts):
    # Prototype weights: bone-local regions with a small parent blend at joints.
    # Final art approval requires manual weight-paint refinement.
    bone_parents={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}
    meshes=[o for o in parts if o.type=='MESH']
    for o in meshes:
        spatial=o.get('spatial_bones')
        if spatial:
            allowed=[n for n in spatial.split(',') if rig.data.bones.get(n)]
            groups={n:(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)) for n in allowed}
            segments={n:(Vector(rig.data.bones[n].head_local),Vector(rig.data.bones[n].tail_local)) for n in allowed}
            for v in o.data.vertices:
                p=Vector(v.co);distances=[]
                for n,(a,b) in segments.items():
                    ab=b-a;den=max(ab.length_squared,1e-8);t=max(0.0,min(1.0,(p-a).dot(ab)/den));q=a+ab*t
                    distances.append(((p-q).length,n))
                closest=sorted(distances)[:3]
                raw=[math.exp(-(d*d)/(2*.42*.42)) for d,n in closest];total=sum(raw) or 1.0
                for (d,n),w in zip(closest,raw):groups[n].add([v.index],w/total,'REPLACE')
        else:
            bone=o.get('skin_bone','root'); vg=o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
            vg.add(list(range(len(o.data.vertices))),.86,'REPLACE')
            parent=bone_parents.get(bone)
            if parent:
                pv=o.vertex_groups.get(parent) or o.vertex_groups.new(name=parent)
                pv.add(list(range(len(o.data.vertices))),.14,'REPLACE')
    # Bake component object origins/transforms into mesh vertices before joining.
    # Without this, the first primitive's origin becomes the joined mesh origin and shifts the character when parented.
    for o in meshes:
        active(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.join();body=bpy.context.object;body.name=rig.name.replace('_RIG','_SKIN')
    body.parent=rig;mod=body.modifiers.new('Armature_Deform','ARMATURE');mod.object=rig
    body['wildhaven_skin_mesh']=True
    return body

# ---------- animation helpers ----------
def set_rot(rig,bone,frame,rot):
    pb=rig.pose.bones.get(bone)
    if pb is None: raise ValueError('Animation references missing rig bone: '+bone+' on '+rig.name)
    pb.rotation_mode='XYZ';pb.rotation_euler=rot;pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=bone)
def add_action(rig,name,frames,keys):
    action=bpy.data.actions.new(name);rig.animation_data_create();rig.animation_data.action=action
    for bone,values in keys:
        for fr,val in zip(frames,values):set_rot(rig,bone,fr,val)
    for fc in action.fcurves:
        for kp in fc.keyframe_points:kp.interpolation='BEZIER'
    track=rig.animation_data.nla_tracks.new();track.name=name;strip=track.strips.new(name,frames[0],action);strip.name=name;strip.blend_type='REPLACE'
    rig.animation_data.action=None
    return action

def add_trainer_actions(rig):
    add_action(rig,'WH_Trainer_Idle',[1,12,24],[('chest',[(0,0,0),(-.025,0,0),(0,0,0)]),('head',[(0,0,0),(.018,.025,0),(0,0,0)]),('cape',[(0,0,0),(.025,0,.018),(0,0,0)])])
    fr=[1,7,13,19,25]
    add_action(rig,'WH_Trainer_Walk',fr,[('upper_arm.L',[(.10,0,.12),(-.10,0,-.12),(.10,0,.12),(-.10,0,-.12),(.10,0,.12)]),('upper_arm.R',[(-.10,0,-.12),(.10,0,.12),(-.10,0,-.12),(.10,0,.12),(-.10,0,-.12)]),('thigh.L',[(-.34,0,0),(.34,0,0),(-.34,0,0),(.34,0,0),(-.34,0,0)]),('thigh.R',[(.34,0,0),(-.34,0,0),(.34,0,0),(-.34,0,0),(.34,0,0)])])
    fr=[1,6,11,16,21]
    add_action(rig,'WH_Trainer_Sprint',fr,[('upper_arm.L',[(.46,0,.18),(-.40,0,-.16),(.46,0,.18),(-.40,0,-.16),(.46,0,.18)]),('upper_arm.R',[(-.40,0,-.16),(.46,0,.18),(-.40,0,-.16),(.46,0,.18),(-.40,0,-.16)]),('thigh.L',[(-.62,0,0),(.60,0,0),(-.62,0,0),(.60,0,0),(-.62,0,0)]),('thigh.R',[(.60,0,0),(-.62,0,0),(.60,0,0),(-.62,0,0),(.60,0,0)])])
    add_action(rig,'WH_Trainer_Bond',[1,10,20],[('upper_arm.R',[(0,0,0),(-1.10,0,-.20),(-.10,0,-.08)]),('head',[(0,0,0),(.12,.10,0),(.02,.04,0)]),('chest',[(0,0,0),(-.035,0,0),(0,0,0)])])
def add_zephyra_actions(rig):
    add_action(rig,'WH_Zephyra_Idle',[1,12,24],[('chest',[(0,0,0),(-.025,0,0),(0,0,0)]),('head',[(0,0,0),(.035,.025,0),(0,0,0)]),('ear.L',[(0,0,0),(.10,0,.05),(0,0,0)]),('tail_center_02',[(0,0,0),(.04,0,.10),(0,0,0)])])
    fr=[1,7,13,19,25]
    add_action(rig,'WH_Zephyra_Walk',fr,[('front_upper.L',[(.30,0,0),(-.28,0,0),(.30,0,0),(-.28,0,0),(.30,0,0)]),('front_upper.R',[(-.28,0,0),(.30,0,0),(-.28,0,0),(.30,0,0),(-.28,0,0)]),('hind_upper.L',[(-.27,0,0),(.29,0,0),(-.27,0,0),(.29,0,0),(-.27,0,0)]),('hind_upper.R',[(.29,0,0),(-.27,0,0),(.29,0,0),(-.27,0,0),(.29,0,0)]),('tail_left_01',[(0,-.06,0),(0,.08,0),(0,-.06,0),(0,.08,0),(0,-.06,0)]),('tail_right_01',[(0,.06,0),(0,-.08,0),(0,.06,0),(0,-.08,0),(0,.06,0)])])
    fr=[1,6,11,16,21]
    add_action(rig,'WH_Zephyra_Sprint',fr,[('front_upper.L',[(.52,0,0),(-.48,0,0),(.52,0,0),(-.48,0,0),(.52,0,0)]),('front_upper.R',[(-.48,0,0),(.52,0,0),(-.48,0,0),(.52,0,0),(-.48,0,0)]),('hind_upper.L',[(-.50,0,0),(.50,0,0),(-.50,0,0),(.50,0,0),(-.50,0,0)]),('hind_upper.R',[(.50,0,0),(-.50,0,0),(.50,0,0),(-.50,0,0),(.50,0,0)]),('chest',[(.05,0,0),(-.07,0,0),(.05,0,0),(-.07,0,0),(.05,0,0)])])
    add_action(rig,'WH_Zephyra_Glide',[1,10,20,30],[('fin.L',[(0,0,0),(.05,0,-.65),(.05,0,-.65),(0,0,0)]),('fin.R',[(0,0,0),(.05,0,.65),(.05,0,.65),(0,0,0)]),('tail_center_01',[(0,0,0),(.12,0,0),(-.08,0,0),(0,0,0)]),('chest',[(0,0,0),(.08,0,0),(.04,0,0),(0,0,0)])])
    add_action(rig,'WH_Zephyra_Bond',[1,10,20,30],[('root',[(0,0,0),(0,0,-.18),(0,0,.18),(0,0,0)]),('head',[(0,0,0),(.12,.12,0),(.02,-.12,0),(0,0,0)]),('tail_left_01',[(0,0,0),(.12,0,-.12),(-.10,0,.12),(0,0,0)]),('tail_right_01',[(0,0,0),(-.12,0,.12),(.10,0,-.12),(0,0,0)]),('tail_center_01',[(0,0,0),(.08,0,0),(-.08,0,0),(0,0,0)])])
    add_action(rig,'WH_Zephyra_DangerSense',[1,9,18,27],[('head',[(0,0,0),(.18,-.10,0),(.12,.12,0),(0,0,0)]),('ear.L',[(0,0,0),(.22,0,-.08),(.08,0,.04),(0,0,0)]),('ear.R',[(0,0,0),(.04,0,.08),(.20,0,-.05),(0,0,0)]),('tail_center_01',[(0,0,0),(-.12,0,0),(-.20,0,0),(0,0,0)])])

# ---------- trainer ----------
def build_trainer():
    global CHAR_PARTS;CHAR_PARTS=[]
    bones={'root':((0,0,0),(0,.30,0),None),'pelvis':((0,.78,0),(0,1.02,0),'root'),'spine':((0,.96,0),(0,1.23,0),'pelvis'),'chest':((0,1.18,0),(0,1.42,0),'spine'),'neck':((0,1.38,0),(0,1.48,0),'chest'),'head':((0,1.48,0),(0,1.73,0),'neck'),
    'upper_arm.L':((-.25,1.34,0),(-.40,1.16,.02),'chest'),'forearm.L':((-.40,1.16,.02),(-.43,.97,.08),'upper_arm.L'),'hand.L':((-.43,.97,.08),(-.44,.88,.14),'forearm.L'),
    'upper_arm.R':((.25,1.34,0),(.40,1.16,.02),'chest'),'forearm.R':((.40,1.16,.02),(.43,.97,.08),'upper_arm.R'),'hand.R':((.43,.97,.08),(.44,.88,.14),'forearm.R'),
    'thigh.L':((-.15,.82,0),(-.16,.45,.02),'pelvis'),'shin.L':((-.16,.45,.02),(-.16,.13,.08),'thigh.L'),'foot.L':((-.16,.13,.08),(-.16,.08,.26),'shin.L'),
    'thigh.R':((.15,.82,0),(.16,.45,.02),'pelvis'),'shin.R':((.16,.45,.02),(.16,.13,.08),'thigh.R'),'foot.R':((.16,.13,.08),(.16,.08,.26),'shin.R'),
    'cape':((0,1.30,-.08),(0,.65,-.40),'chest'),'hood':((0,1.40,-.08),(0,1.64,-.14),'neck')}
    rig=make_armature('WH_Trainer_RIG',bones)
    add_ellipsoid('Trainer_Torso',(0,1.15,0),(.31,.40,.19),'Trainer_Cream_Linen','chest')
    add_ellipsoid('Trainer_Tunic_Overlay',(0,1.02,-.005),(.33,.34,.205),'Trainer_Teal_Cloth','spine')
    add_ellipsoid('Trainer_Pelvis',(0,.82,0),(.30,.22,.19),'Trainer_Dark_Pine','pelvis')
    add_ellipsoid('Trainer_Neck',(0,1.43,.01),(.115,.12,.12),'Trainer_Skin','neck')
    add_ellipsoid('Trainer_Head',(0,1.58,.07),(.22,.25,.20),'Trainer_Skin','head',seg=32,rings=24)
    for side in (-1,1):
        add_ellipsoid('Trainer_Ear',(side*.205,1.59,.045),(.055,.095,.055),'Trainer_Skin','head')
        add_ellipsoid('Trainer_Eye',(side*.082,1.61,.252),(.033,.047,.018),'Trainer_Hair','head')
        add_ellipsoid('Trainer_Iris',(side*.082,1.61,.267),(.018,.028,.010),'Trainer_Crystal','head')
        add_ellipsoid('Trainer_Brow',(side*.082,1.675,.242),(.050,.014,.012),'Trainer_Hair','head',rot=(0,0,side*.09))
    add_ellipsoid('Trainer_Nose',(0,1.565,.267),(.026,.019,.018),'Trainer_Skin','head')
    add_curve_tube('Trainer_Mouth',[(-.04,1.53,.258),(0,1.523,.266),(.04,1.53,.258)],.006,'Trainer_Leather','head',2)
    add_ellipsoid('Trainer_Hair_Cap',(0,1.75,.045),(.235,.14,.205),'Trainer_Hair','head')
    for i in range(8):
        x=-.18+i*.05;z=.11+random.uniform(-.02,.05)
        add_cone_between('Trainer_Hair_Lock',(x,1.80,z),(x+random.uniform(-.04,.04),1.66,z+.10),.055,.006,'Trainer_Hair','head',10)
    add_ellipsoid('Trainer_Hood',(0,1.53,-.12),(.26,.28,.12),'Trainer_Teal_Cloth','hood')
    add_ellipsoid('Trainer_Cape_Shoulder',(0,1.36,-.11),(.43,.20,.13),'Trainer_Teal_Cloth','chest')
    add_leaf('Trainer_Cape_Left',(-.28,1.34,-.13),(-.30,.55,-.42),.23,'Trainer_Teal_Cloth','cape',.025)
    add_leaf('Trainer_Cape_Right',(.28,1.34,-.13),(.30,.55,-.42),.23,'Trainer_Teal_Cloth','cape',.025)
    add_curve_tube('Trainer_Cape_Gold_Piping',[(-.28,1.34,-.12),(-.35,.95,-.37),(-.30,.55,-.42)],.012,'Trainer_Brass','cape',2)
    add_ellipsoid('Trainer_Compass_Medallion',(0,1.34,.145),(.10,.10,.022),'Trainer_Brass','chest')
    add_ellipsoid('Trainer_Compass_Crystal',(0,1.34,.169),(.045,.045,.012),'Trainer_Crystal','chest')
    add_ellipsoid('Trainer_Belt',(0,.91,.015),(.32,.055,.205),'Trainer_Leather','pelvis')
    add_ellipsoid('Trainer_Buckle',(0,.91,.222),(.06,.055,.025),'Trainer_Brass','pelvis')
    for side in (-1,1):
        add_ellipsoid('Trainer_Pouch',(side*.28,.88,.02),(.095,.12,.10),'Trainer_Leather','pelvis')
        add_curve_tube('Trainer_Pouch_Flap',[(side*.22,.96,.10),(side*.28,.98,.12),(side*.34,.96,.10)],.012,'Trainer_Brass','pelvis',2)
    add_curve_tube('Trainer_Scarf_Collar',[(-.20,1.43,.02),(-.12,1.49,.09),(0,1.50,.12),(.12,1.49,.09),(.20,1.43,.02)],.045,'Trainer_Teal_Cloth','neck',3)
    add_curve_tube('Trainer_Backpack_Strap',[(.22,1.34,-.02),(.16,1.16,.18),(.26,.92,.14)],.025,'Trainer_Leather','chest',3)
    add_ellipsoid('Trainer_Backpack',(0,1.08,-.28),(.26,.32,.16),'Trainer_Leather','spine')
    add_ellipsoid('Trainer_Rolled_Map',(.08,1.36,-.40),(.08,.28,.08),'Trainer_Cream_Linen','chest')
    for side,tag in [(-1,'L'),(1,'R')]:
        add_capsule('Trainer_Sleeve_'+tag,(side*.28,1.32,0),(side*.40,1.15,.02),.105,'Trainer_Teal_Cloth','upper_arm.'+tag,aspect=(.92,.88))
        add_capsule('Trainer_Forearm_'+tag,(side*.40,1.15,.02),(side*.43,.97,.08),.075,'Trainer_Cream_Linen','forearm.'+tag)
        add_ellipsoid('Trainer_Glove_'+tag,(side*.44,.91,.12),(.07,.08,.07),'Trainer_Leather','hand.'+tag)
        add_ellipsoid('Trainer_Bracer_'+tag,(side*.42,1.03,.05),(.09,.055,.085),'Trainer_Brass','forearm.'+tag)
    for side,tag in [(-1,'L'),(1,'R')]:
        add_capsule('Trainer_Trousers_'+tag,(side*.15,.80,0),(side*.16,.42,.02),.14,'Trainer_Dark_Pine','thigh.'+tag,aspect=(.95,.90))
        add_capsule('Trainer_Lower_Leg_'+tag,(side*.16,.43,.02),(side*.16,.13,.08),.095,'Trainer_Dark_Pine','shin.'+tag)
        add_ellipsoid('Trainer_Boot_'+tag,(side*.16,.12,.16),(.12,.12,.22),'Trainer_Boot','foot.'+tag)
        add_ellipsoid('Trainer_Boot_Sole_'+tag,(side*.16,.045,.17),(.125,.04,.22),'Trainer_Leather','foot.'+tag)
        add_ellipsoid('Trainer_Knee_Guard_'+tag,(side*.16,.45,.10),(.10,.09,.055),'Trainer_Leather','shin.'+tag)
    body=bind_parts(rig,CHAR_PARTS);add_trainer_actions(rig);return rig,body

# ---------- Zephyra ----------
def build_zephyra():
    global CHAR_PARTS;CHAR_PARTS=[]
    bones={'root':((0,0,0),(0,.35,0),None),'pelvis':((0,.78,-.62),(0,.93,-.42),'root'),'spine':((0,.82,-.36),(0,1.02,.12),'pelvis'),'chest':((0,.94,.12),(0,1.12,.50),'spine'),'neck':((0,1.05,.45),(0,1.23,.70),'chest'),'head':((0,1.20,.66),(0,1.38,.95),'neck'),
    'front_upper.L':((-.36,.91,.48),(-.38,.52,.50),'chest'),'front_lower.L':((-.38,.52,.50),(-.40,.16,.58),'front_upper.L'),'front_paw.L':((-.40,.16,.58),(-.40,.10,.72),'front_lower.L'),
    'front_upper.R':((.36,.91,.48),(.38,.52,.50),'chest'),'front_lower.R':((.38,.52,.50),(.40,.16,.58),'front_upper.R'),'front_paw.R':((.40,.16,.58),(.40,.10,.72),'front_lower.R'),
    'hind_upper.L':((-.38,.82,-.55),(-.40,.48,-.62),'pelvis'),'hind_lower.L':((-.40,.48,-.62),(-.40,.16,-.48),'hind_upper.L'),'hind_paw.L':((-.40,.16,-.48),(-.40,.10,-.32),'hind_lower.L'),
    'hind_upper.R':((.38,.82,-.55),(.40,.48,-.62),'pelvis'),'hind_lower.R':((.40,.48,-.62),(.40,.16,-.48),'hind_upper.R'),'hind_paw.R':((.40,.16,-.48),(.40,.10,-.32),'hind_lower.R'),
    'ear.L':((-.18,1.47,.73),(-.25,1.83,.80),'head'),'ear.R':((.18,1.47,.73),(.25,1.83,.80),'head'),'fin.L':((-.40,1.15,.20),(-.78,1.35,.04),'chest'),'fin.R':((.40,1.15,.20),(.78,1.35,.04),'chest'),
    'tail_left_01':((-.28,.91,-.80),(-.52,1.10,-1.14),'pelvis'),'tail_left_02':((-.52,1.10,-1.14),(-.74,1.26,-1.48),'tail_left_01'),'tail_left_03':((-.74,1.26,-1.48),(-.87,1.30,-1.76),'tail_left_02'),
    'tail_center_01':((0,.94,-.82),(0,1.16,-1.20),'pelvis'),'tail_center_02':((0,1.16,-1.20),(0,1.39,-1.59),'tail_center_01'),'tail_center_03':((0,1.39,-1.59),(0,1.50,-1.93),'tail_center_02'),
    'tail_right_01':((.28,.91,-.80),(.52,1.10,-1.14),'pelvis'),'tail_right_02':((.52,1.10,-1.14),(.74,1.26,-1.48),'tail_right_01'),'tail_right_03':((.74,1.26,-1.48),(.87,1.30,-1.76),'tail_right_02')}
    rig=make_armature('WH_Zephyra_RIG',bones)
    core_parts=[]
    core_parts.append(add_ellipsoid('Zephyra_Body_Core',(0,.91,-.10),(.48,.48,.80),'Zephyra_Fur_Ivory','spine',seg=32,rings=20))
    add_ellipsoid('Zephyra_Haunch_L',(-.31,.88,-.58),(.30,.39,.34),'Zephyra_Fur_Sand','pelvis')
    add_ellipsoid('Zephyra_Haunch_R',(.31,.88,-.58),(.30,.39,.34),'Zephyra_Fur_Sand','pelvis')
    add_ellipsoid('Zephyra_Chest_Ruff',(0,1.08,.43),(.48,.51,.38),'Zephyra_Fur_Cream','chest')
    core_parts.append(add_ellipsoid('Zephyra_Neck',(0,1.18,.62),(.34,.36,.35),'Zephyra_Fur_Ivory','neck'))
    core_parts.append(add_ellipsoid('Zephyra_Head',(0,1.37,.82),(.34,.31,.36),'Zephyra_Fur_Ivory','head',seg=32,rings=24))
    for side in (-1,1):
        core_parts.append(add_ellipsoid('Zephyra_Cheek_Plumage',(side*.25,1.29,.91),(.12,.13,.17),'Zephyra_Fur_Ivory','head',rot=(0,side*.15,side*.22)))
        core_parts.append(add_ellipsoid('Zephyra_Muzzle',(side*.095,1.25,1.12),(.105,.10,.16),'Zephyra_Fur_Ivory','head'))
        add_ellipsoid('Zephyra_Eye_Mask',(side*.22,1.42,1.135),(.095,.062,.032),'Zephyra_Midnight_Mask','head',rot=(0,side*.12,side*.20))
        add_ellipsoid('Zephyra_Eye',(side*.22,1.425,1.166),(.045,.040,.022),'Zephyra_Eye_Obsidian','head')
        add_ellipsoid('Zephyra_Iris',(side*.22,1.425,1.185),(.027,.028,.012),'Zephyra_Eye_Glow','head')
        add_ellipsoid('Zephyra_Pupil',(side*.22,1.425,1.196),(.012,.020,.006),'Zephyra_Eye_Obsidian','head')
        add_ellipsoid('Zephyra_Glint',(side*.21,1.44,1.203),(.010,.009,.005),'Trainer_Cream_Linen','head')
        add_leaf('Zephyra_Brow_Tuft',(side*.16,1.49,1.01),(side*.31,1.54,.94),.07,'Zephyra_Fur_Sand','head')
        add_leaf('Zephyra_Cheek_Tuft',(side*.25,1.24,.93),(side*.43,1.18,.80),.11,'Zephyra_Fur_Cream','head')
    add_ellipsoid('Zephyra_Muzzle_Patch',(0,1.245,1.19),(.16,.085,.105),'Zephyra_Fur_Cream','head')
    add_ellipsoid('Zephyra_Nose',(0,1.25,1.31),(.045,.035,.045),'Zephyra_Nose','head')
    add_curve_tube('Zephyra_Mouth',[(-.035,1.205,1.285),(0,1.19,1.305),(.035,1.205,1.285)],.006,'Zephyra_Nose','head',2)
    add_ellipsoid('Zephyra_Forehead_Crest',(0,1.58,.96),(.12,.09,.12),'Zephyra_Wind_Teal','head')
    add_cone_between('Zephyra_Wind_Crystal',(0,1.60,1.02),(0,1.82,1.02),.10,.005,'Zephyra_Ice_Cyan','head',8)
    for side,tag in [(-1,'L'),(1,'R')]:
        add_leaf('Zephyra_Ear_'+tag,(side*.16,1.48,.76),(side*.25,1.88,.80),.105,'Zephyra_Fur_Ivory','ear.'+tag,.055)
        add_leaf('Zephyra_Ear_Inner_'+tag,(side*.18,1.52,.81),(side*.25,1.82,.83),.048,'Zephyra_Wind_Teal','ear.'+tag,.018)
        add_leaf('Zephyra_Glider_Fin_'+tag,(side*.35,1.12,.30),(side*.90,1.40,.12),.23,'Zephyra_Wind_Teal','fin.'+tag,.075)
        add_curve_tube('Zephyra_Glider_Rib_'+tag,[(side*.37,1.13,.32),(side*.62,1.29,.22),(side*.90,1.40,.12)],.018,'Zephyra_Ice_Cyan','fin.'+tag,2)
    leg_data=[(-1,'front',.50,.40,.58,'front_upper.L','front_lower.L','front_paw.L'),(1,'front',.50,.40,.58,'front_upper.R','front_lower.R','front_paw.R'),(-1,'hind',-.55,-.40,-.48,'hind_upper.L','hind_lower.L','hind_paw.L'),(1,'hind',-.55,-.40,-.48,'hind_upper.R','hind_lower.R','hind_paw.R')]
    for side,kind,z,x,pz,upper,lower,paw in leg_data:
        core_parts.append(add_ellipsoid('Zephyra_Leg_Upper_'+kind+'_'+str(side),(side*.37,.68,z),(.16,.28,.17),'Zephyra_Fur_Ivory',upper))
        core_parts.append(add_capsule('Zephyra_Leg_Lower_'+kind+'_'+str(side),(side*.39,.50,z),(side*.40,.17,z+.07),.105,'Zephyra_Fur_Ivory',lower))
        add_ellipsoid('Zephyra_Paw_'+kind+'_'+str(side),(side*.40,.115,z+.12),(.15,.095,.18),'Zephyra_Paw',paw)
        for toe in (-1,0,1):add_ellipsoid('Zephyra_Toe_'+kind+'_'+str(side)+'_'+str(toe),(side*.40+toe*.085,.095,z+.25),(.042,.035,.065),'Zephyra_Claw',paw,seg=12,rings=8)
    for side_name,x,bonebase in [('left',-.38,'tail_left'),('center',0,'tail_center'),('right',.38,'tail_right')]:
        add_capsule('Zephyra_Tail_Root_'+side_name,(x,.94,-.78),(x*1.5,1.08,-1.10),.12,'Zephyra_Fur_Sand',bonebase+'_01',aspect=(1,.8))
        add_capsule('Zephyra_Tail_Mid_'+side_name,(x*1.35,1.10,-1.10),(x*1.8,1.28,-1.56),.105,'Zephyra_Fur_Ivory',bonebase+'_02',aspect=(1.0,.85))
        add_leaf('Zephyra_Tail_Vane_'+side_name,(x*1.7,1.27,-1.42),(x*2.3,1.48,-1.98),.24,'Zephyra_Wind_Teal',bonebase+'_03',.07)
        add_leaf('Zephyra_Tail_Ice_Edge_'+side_name,(x*1.95,1.35,-1.60),(x*2.35,1.50,-1.94),.085,'Zephyra_Ice_Cyan',bonebase+'_03',.025)
    for i in range(8):
        a=math.tau*i/8;x=math.cos(a)*.34;z=.42+math.sin(a)*.24
        add_leaf('Zephyra_Neck_Ruff_%02d'%i,(x,1.22,z),(x*1.35,1.12,z-.10),.10,'Zephyra_Fur_Cream','neck',.035)
    for side in (-1,1):
        add_curve_tube('Zephyra_Shoulder_Mark',[(side*.22,1.24,.34),(side*.31,1.32,.30),(side*.42,1.28,.22)],.012,'Zephyra_Gold','chest',2)
    remesh_skin_region(core_parts,rig,'Zephyra_Organic_Core','Zephyra_Fur_Ivory', ['pelvis','spine','chest','neck','head','front_upper.L','front_lower.L','front_upper.R','front_lower.R','hind_upper.L','hind_lower.L','hind_upper.R','hind_lower.R'],voxel=.035)
    body=bind_parts(rig,CHAR_PARTS);add_zephyra_actions(rig);return rig,body

# ---------- render / export / QA ----------
def setup_render():
    scene=bpy.context.scene
    scene.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
    if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=64
    scene.render.resolution_x=1200;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
    if scene.world is None:scene.world=bpy.data.worlds.new('Wildhaven_Studio_World')
    scene.world.use_nodes=True;scene.world.color=(.16,.20,.28)
    w=scene.world.node_tree;w.nodes['Background'].inputs['Color'].default_value=(.11,.15,.22,1);w.nodes['Background'].inputs['Strength'].default_value=.35
    def area(name,loc,power,color,size,target):
        bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.name=name;l.data.energy=power;l.data.color=color;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
    area('Key_Warm_Softbox',(4,-5,6),850,(1.0,.78,.56),5,(0,0,1))
    area('Fill_Cool_Softbox',(-4,-3,4),600,(.48,.72,1.0),4,(0,0,1))
    area('Rim_Cyan',(-1,4,4),1000,(.22,.82,1.0),3,(0,0,1))
    scene.view_settings.view_transform='AgX'
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.03));floor=bpy.context.object;floor.name='Studio_Floor';floor.hide_select=True
    fm=bpy.data.materials.new('Studio_Floor_Matte');fm.diffuse_color=(.09,.12,.16,1);fm.use_nodes=True;fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.09,.12,.16,1);fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;floor.data.materials.append(fm)
def camera_for(target,scale,loc):
    bpy.ops.object.camera_add(location=loc);cam=bpy.context.object;cam.name='Preview_Camera';cam.data.type='ORTHO';cam.data.ortho_scale=scale
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=cam;return cam
def export_character(rig,body,path,other_rigs=()):
    # Keep the export deterministic: mute NLA tracks belonging to the other character.
    muted=[]
    for other in other_rigs:
        if other == rig or not other.animation_data: continue
        for track in other.animation_data.nla_tracks:
            muted.append((track,track.mute));track.mute=True
    try:
        bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);body.select_set(True);bpy.context.view_layer.objects.active=rig
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_apply=True,export_animations=True,export_skins=True,export_morph=True,export_nla_strips=True,export_anim_single_armature=False,export_current_frame=False)
        bpy.ops.object.select_all(action='DESELECT')
    finally:
        for track,old_mute in muted: track.mute=old_mute
def parse_glb(path):
    data=Path(path).read_bytes();magic,version,total=struct.unpack_from('<4sII',data,0);assert magic==b'glTF' and version==2 and total==len(data)
    jslen,typ=struct.unpack_from('<I4s',data,12);assert typ==b'JSON';j=json.loads(data[20:20+jslen].decode('utf8').rstrip(' \\t\\r\\n\\0'))
    return {'bytes':len(data),'nodes':len(j.get('nodes',[])),'meshes':len(j.get('meshes',[])),'materials':len(j.get('materials',[])),'skins':len(j.get('skins',[])),'animations':[a['name'] for a in j.get('animations',[])],'textures':len(j.get('textures',[])),'images':len(j.get('images',[]))}
def render_preview(filename,target,scale,loc):
    cam=camera_for(target,scale,loc);bpy.context.scene.render.filepath=str(OUT/filename);bpy.ops.render.render(write_still=True);bpy.data.objects.remove(cam,do_unlink=True)
def main():
    clear_scene();init_materials();setup_render()
    tr,tm=build_trainer();ze,zm=build_zephyra()
    # The modelling helpers use a Y-up local convention; rotate both rigs into Blender's Z-up world.
    # glTF export then performs Blender Z-up -> glTF Y-up conversion.
    for rig in (tr,ze):
        rig.rotation_mode='XYZ';rig.rotation_euler[0]=math.radians(90)
        rig['wildhaven_axis_conversion']='local Y-up -> Blender Z-up (+90deg X); glTF exporter converts to Y-up'
    tr.location.x=-2.4;ze.location.x=2.0
    tr.location=(0,0,0);export_character(tr,tm,OUT/'wildhaven_trainer_v2.glb',(ze,));tr.location.x=-2.4
    ze.location=(0,0,0);export_character(ze,zm,OUT/'wildhaven_zephyra_v2.glb',(tr,));ze.location.x=2.0
    ze.hide_render=True;zm.hide_render=True;tr.location=(0,0,0)
    render_preview('trainer_v2_preview.png',(0,0,.9),2.3,(3,-5,2.8))
    ze.hide_render=False;zm.hide_render=False;tr.hide_render=True;tm.hide_render=True;tr.location.x=-2.4;ze.location=(0,0,0)
    render_preview('zephyra_v2_preview.png',(0,0,.95),4.8,(4,-6,2.7))
    tr.hide_render=False;tm.hide_render=False;tr.location.x=-2.4;ze.location.x=2.0
    camera_for((0,0,.95),7.6,(6,-9,3.5));bpy.context.scene.render.filepath=str(OUT/'trainer_zephyra_hero_v2.png');bpy.ops.render.render(write_still=True)
    bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'WILDHAVEN_CHARACTER_ART_V2.blend'))
    ti=parse_glb(OUT/'wildhaven_trainer_v2.glb');zi=parse_glb(OUT/'wildhaven_zephyra_v2.glb')
    et={'WH_Trainer_Idle','WH_Trainer_Walk','WH_Trainer_Sprint','WH_Trainer_Bond'}
    ez={'WH_Zephyra_Idle','WH_Zephyra_Walk','WH_Zephyra_Sprint','WH_Zephyra_Glide','WH_Zephyra_Bond','WH_Zephyra_DangerSense'}
    assert ti['skins']>=1 and et.issubset(set(ti['animations'])),ti
    assert zi['skins']>=1 and ez.issubset(set(zi['animations'])),zi
    manifest={'project':'Creature Clash: Wildhaven','stage':'Visual Master V2 — Trainer + Zephyra','status':'created','blender_version':bpy.app.version_string,'seed':SEED,
    'assets':{'trainer':{'file':'wildhaven_trainer_v2.glb',**ti,'rig_bones':len(bpy.data.objects['WH_Trainer_RIG'].data.bones),'expected_actions':sorted(et)},
    'zephyra':{'file':'wildhaven_zephyra_v2.glb',**zi,'rig_bones':len(bpy.data.objects['WH_Zephyra_RIG'].data.bones),'expected_actions':sorted(ez)}},
    'previews':['trainer_v2_preview.png','zephyra_v2_preview.png','trainer_zephyra_hero_v2.png'],'source_blend':'WILDHAVEN_CHARACTER_ART_V2.blend',
    'notes':['Rigged procedural art prototype; not final hand-sculpted AAA asset.','GLB skin and animation clips are asserted by the build script.','Initial bone-region weights require manual weight-paint polish before final game use.','The combined .blend is retained for sculpting, retopology, UV, texture painting and animation cleanup.']}
    (OUT/'wildhaven_character_art_v2_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('WILDHAVEN_CHARACTER_ART_V2_OK');print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
