# -*- coding: utf-8 -*-
"""Wildhaven Visual Master V2 character prototype generator.
Builds an editable Trainer + Zephyra scene, weighted armatures, NLA clips,
GLB exports, turntable renders and a machine-readable QA manifest.
Run in background: blender --background --python build_characters_v2.py -- --output-dir /path
"""
import bpy, os, sys, json, math, struct, random, traceback
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi

random.seed(20261203)
VERSION = "2.0.0"
EXPECTED = {
 "trainer": ["WH_Trainer_Idle","WH_Trainer_Walk","WH_Trainer_Sprint","WH_Trainer_Bond"],
 "zephyra": ["WH_Zephyra_Idle","WH_Zephyra_Walk","WH_Zephyra_Sprint","WH_Zephyra_Glide","WH_Zephyra_Bond","WH_Zephyra_DangerSense"]
}

def args_after_dashes():
    a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    out={"output_dir":os.getcwd()}
    for i,v in enumerate(a):
        if v=="--output-dir" and i+1<len(a): out["output_dir"]=a[i+1]
    return out

OUT=Path(args_after_dashes()["output_dir"]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
REPORT={"status":"started","version":VERSION,"blender_version":bpy.app.version_string,"outputs":{},"characters":{},"warnings":[],"errors":[]}

def collection(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c

def link_to(obj, coll):
    for old in list(obj.users_collection): old.objects.unlink(obj)
    coll.objects.link(obj)
    return obj

def mat(name, color, rough=0.75, metal=0.0, emissive=None, strength=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    if emissive:
        if "Emission Color" in bs.inputs: bs.inputs["Emission Color"].default_value=(*emissive,1)
        elif "Emission" in bs.inputs: bs.inputs["Emission"].default_value=(*emissive,1)
        if "Emission Strength" in bs.inputs: bs.inputs["Emission Strength"].default_value=strength
    return m

M={
 "teal":mat("WH_MAT_Cloak_Teal",(0.025,0.19,0.18),.82),
 "teal_light":mat("WH_MAT_Cloak_Edge",(0.08,.34,.32),.7),
 "cream":mat("WH_MAT_Linen_Cream",(.72,.62,.45),.9),
 "linen":mat("WH_MAT_Linen_Light",(.9,.82,.68),.88),
 "pants":mat("WH_MAT_Forest_Cloth",(.055,.12,.10),.88),
 "leather":mat("WH_MAT_Leather_Warm",(.19,.075,.028),.76),
 "leather_light":mat("WH_MAT_Leather_Edge",(.34,.16,.06),.7),
 "bronze":mat("WH_MAT_Old_Bronze",(.48,.25,.07),.42,.62),
 "gold":mat("WH_MAT_Bond_Gold",(.78,.48,.12),.3,.55,(.6,.28,.04),.2),
 "skin":mat("WH_MAT_Skin_Warm",(.62,.36,.23),.78),
 "hair":mat("WH_MAT_Hair_Chestnut",(.075,.025,.012),.9),
 "hair_hi":mat("WH_MAT_Hair_Highlight",(.18,.065,.025),.86),
 "boot":mat("WH_MAT_Boot_Leather",(.075,.035,.022),.82),
 "gem":mat("WH_MAT_Compass_Cyan",(.025,.52,.58),.22,.18,(.02,.68,.76),1.1),
 "fur":mat("WH_MAT_Zephyra_Sand",(.58,.43,.25),.88),
 "fur_light":mat("WH_MAT_Zephyra_Cream",(.88,.78,.58),.86),
 "fur_warm":mat("WH_MAT_Zephyra_Cinnamon",(.34,.15,.055),.9),
 "mask":mat("WH_MAT_Zephyra_Indigo",(.025,.035,.085),.65),
 "teal_fur":mat("WH_MAT_Zephyra_Teal",(.025,.26,.29),.48),
 "cyan":mat("WH_MAT_Zephyra_Cyan",(.16,.78,.78),.25,.1,(.08,.55,.7),.65),
 "eye":mat("WH_MAT_Zephyra_Eye",(.015,.46,.57),.12,.1,(.02,.28,.45),.6),
 "black":mat("WH_MAT_Pupil",(.006,.01,.018),.12),
 "white":mat("WH_MAT_Eye_Highlight",(.95,.98,.94),.12),
 "claw":mat("WH_MAT_Paw_Claw",(.68,.66,.55),.36,.12)
}

def add_armature(name, coll, bones):
    data=bpy.data.armatures.new(name+"_DATA")
    arm=bpy.data.objects.new(name,data); coll.objects.link(arm)
    bpy.context.view_layer.objects.active=arm; arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    made={}
    for n,head,tail,parent in bones:
        b=data.edit_bones.new(n); b.head=head; b.tail=tail
        if parent and parent in made: b.parent=made[parent]
        made[n]=b
    bpy.ops.object.mode_set(mode="OBJECT"); arm.select_set(False)
    arm.show_in_front=True
    return arm

def weighted(obj, arm, bone):
    if bone not in arm.data.bones: raise RuntimeError("Missing bone "+bone+" for "+obj.name)
    vg=obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))),1.0,"REPLACE")
    mod=obj.modifiers.new("WH_Armature_Deform","ARMATURE"); mod.object=arm
    obj.parent=arm
    return obj

def mesh_obj(name, verts, faces, material, coll, arm=None, bone=None, smooth=True):
    me=bpy.data.meshes.new(name+"_MESH"); me.from_pydata(verts,[],faces); me.materials.append(material); me.update()
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob)
    for p in me.polygons: p.use_smooth=smooth
    if arm and bone: weighted(ob,arm,bone)
    return ob

def ellipsoid(name, loc, scale, material, coll, arm=None, bone=None, rotation=None, seg=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    ob=bpy.context.object; ob.name=name; link_to(ob,coll)
    ob.scale=scale
    if rotation: ob.rotation_euler=rotation
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    ob.data.materials.append(material)
    for p in ob.data.polygons:p.use_smooth=True
    if arm and bone: weighted(ob,arm,bone)
    return ob

def cylinder_between(name, a, b, r1, r2, material, coll, arm=None, bone=None, vertices=12):
    a=Vector(a); b=Vector(b); d=b-a; mid=(a+b)/2
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=d.length, location=mid)
    ob=bpy.context.object; ob.name=name; link_to(ob,coll)
    ob.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    ob.data.materials.append(material)
    for p in ob.data.polygons:p.use_smooth=True
    bevel=ob.modifiers.new("Soft_Edges","BEVEL"); bevel.width=min(r1,r2)*.18; bevel.segments=2
    if arm and bone: weighted(ob,arm,bone)
    return ob

def leaf_mesh(name, base, tip, width, material, coll, arm=None, bone=None):
    base=Vector(base); tip=Vector(tip); axis=(tip-base).normalized()
    side=axis.cross(Vector((0,1,0)))
    if side.length<.01: side=axis.cross(Vector((1,0,0)))
    side.normalize()
    mid=base.lerp(tip,.52); bulge=Vector((0,0,width*.18))
    verts=[base, mid+side*width+bulge, tip, mid-side*width+bulge, mid+Vector((0,-width*.18,0))]
    faces=[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]
    return mesh_obj(name,verts,faces,material,coll,arm,bone)

def tube_path(name, points, radii, bone_names, material, coll, arm, accent=None):
    pts=[Vector(p) for p in points]; sides=10; verts=[]; faces=[]; weights={}
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        ref=Vector((0,0,1))
        if abs(tangent.dot(ref))>.92: ref=Vector((1,0,0))
        u=tangent.cross(ref).normalized(); v=tangent.cross(u).normalized()
        for j in range(sides):
            a=2*pi*j/sides
            q=p+(u*cos(a)+v*sin(a))*radii[i]
            verts.append(tuple(q))
        idx=min(len(bone_names)-1,max(0,int((i/(len(pts)-1))*len(bone_names))))
        weights.setdefault(bone_names[idx],[]).extend(range(i*sides,(i+1)*sides))
    for i in range(len(pts)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.extend([tuple(range(sides-1,-1,-1)),tuple((len(pts)-1)*sides+j for j in range(sides))])
    ob=mesh_obj(name,verts,faces,material,coll)
    if accent:
        ob.data.materials.append(accent)
        for poly in ob.data.polygons:
            band=poly.index//sides
            if band >= max(0,len(pts)-2): poly.material_index=1
    for bn,inds in weights.items():
        vg=ob.vertex_groups.new(name=bn); vg.add(inds,1.0,"REPLACE")
    mod=ob.modifiers.new("WH_Armature_Deform","ARMATURE"); mod.object=arm; ob.parent=arm
    return ob


def weighted_vertex_groups(ob, arm, weight_fn):
    """Create normalized multi-bone weights from each mesh vertex's local position."""
    bucket={}
    for v in ob.data.vertices:
        weights=weight_fn(v.co)
        weights={k:max(0.0,float(w)) for k,w in weights.items() if w>1e-5}
        total=sum(weights.values())
        if total<=0: continue
        for name,value in weights.items():
            bucket.setdefault(name,[]).append((v.index,value/total))
    for name,items in bucket.items():
        if name not in arm.data.bones:
            raise RuntimeError("Weight map references missing bone: "+name)
        vg=ob.vertex_groups.new(name=name)
        for idx,value in items: vg.add([idx],value,"REPLACE")
    mod=ob.modifiers.new("WH_Armature_Deform","ARMATURE"); mod.object=arm
    ob.parent=arm
    return ob

def organic_union(name, pieces, material, coll, arm, weight_fn, voxel=.035):
    """Fuse overlapping anatomical volumes into one smooth, weighted organic surface."""
    objs=[]
    for i,(loc,scale) in enumerate(pieces):
        ob=ellipsoid(name+"_volume_%02d"%i,loc,scale,material,coll,seg=28,rings=20)
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True); bpy.context.view_layer.objects.active=ob
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        objs.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs: ob.select_set(True)
    active=objs[0]; bpy.context.view_layer.objects.active=active
    bpy.ops.object.join()
    active.name=name
    active.data.remesh_voxel_size=voxel
    bpy.ops.object.voxel_remesh()
    smooth=active.modifiers.new("WH_Organic_Surface_Smooth","SMOOTH")
    smooth.factor=1.15; smooth.iterations=4
    bpy.context.view_layer.objects.active=active
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    for poly in active.data.polygons: poly.use_smooth=True
    weighted_vertex_groups(active,arm,weight_fn)
    return active

def loft_torso(name, rings, material, coll, arm, weight_fn, sides=32):
    """Create a continuous tailored torso shell from elliptical cross-section rings."""
    verts=[]; faces=[]
    for z,rx,ry in rings:
        for j in range(sides):
            a=2*pi*j/sides
            verts.append((rx*cos(a),ry*sin(a),z))
    for i in range(len(rings)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.append(tuple(range(sides-1,-1,-1)))
    faces.append(tuple((len(rings)-1)*sides+j for j in range(sides)))
    ob=mesh_obj(name,verts,faces,material,coll,smooth=True)
    sub=ob.modifiers.new("WH_Tunic_Subdivision","SUBSURF"); sub.levels=2; sub.render_levels=2
    weighted_vertex_groups(ob,arm,weight_fn)
    return ob



def paint_vertex_colors(ob, template, material_name, layer_name, color_fn):
    """Bake subtle hand-painted-style gradients and mottling into glTF vertex colors."""
    m=template.copy(); m.name=material_name; m.use_nodes=True
    nodes=m.node_tree.nodes; links=m.node_tree.links
    bs=nodes.get("Principled BSDF")
    if bs:
        for link in list(bs.inputs["Base Color"].links): links.remove(link)
        bs.inputs["Base Color"].default_value=(1,1,1,1)
        vc=nodes.new("ShaderNodeVertexColor"); vc.layer_name=layer_name
        vc.label="Wildhaven authored vertex paint"
        links.new(vc.outputs["Color"],bs.inputs["Base Color"])
    attr=ob.data.color_attributes.new(name=layer_name,type="FLOAT_COLOR",domain="POINT")
    for v in ob.data.vertices:
        rgb=color_fn(v.co)
        attr.data[v.index].color=(max(0,min(1,rgb[0])),max(0,min(1,rgb[1])),max(0,min(1,rgb[2])),1.0)
    ob.data.materials.clear(); ob.data.materials.append(m)
    return ob

def clamp01(x):
    return max(0.0,min(1.0,float(x)))

def smooth01(x):
    x=clamp01(x); return x*x*(3.0-2.0*x)

def wing_blade(name, points, widths, thicknesses, material, coll, arm, bone, accent=None):
    """Generate a tapered 3D glider blade with rounded cross-sections and real thickness."""
    pts=[Vector(p) for p in points]; sides=12; verts=[]; faces=[]
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        width_axis=Vector((0,0,1))-tangent*tangent.dot(Vector((0,0,1)))
        if width_axis.length<.05: width_axis=Vector((0,1,0))
        width_axis.normalize(); normal=tangent.cross(width_axis).normalized()
        for j in range(sides):
            a=2*pi*j/sides
            q=p+width_axis*(cos(a)*widths[i])+normal*(sin(a)*thicknesses[i])
            verts.append(tuple(q))
    for i in range(len(pts)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.extend([tuple(range(sides-1,-1,-1)),tuple((len(pts)-1)*sides+j for j in range(sides))])
    ob=mesh_obj(name,verts,faces,material,coll)
    if accent:
        ob.data.materials.append(accent)
        for poly in ob.data.polygons:
            if poly.index//sides >= len(pts)-3: poly.material_index=1
    vg=ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))),1.0,"REPLACE")
    mod=ob.modifiers.new("WH_Armature_Deform","ARMATURE"); mod.object=arm; ob.parent=arm
    return ob

def plume_mesh(name, points, widths, thicknesses, material, accent, coll, arm, bone_names):
    """Build a broad, softly rounded feather plume instead of a cylindrical tail tube."""
    pts=[Vector(p) for p in points]
    if not (len(pts)==len(widths)==len(thicknesses)==len(bone_names)):
        raise ValueError("Plume profile arrays must have equal lengths")
    sides=16; verts=[]; faces=[]; rings=len(pts)
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,rings-1)]-pts[max(i-1,0)]).normalized()
        width_axis=Vector((1,0,0))
        width_axis=width_axis-tangent*tangent.dot(width_axis)
        if width_axis.length<.05:
            width_axis=Vector((0,0,1))-tangent*tangent.dot(Vector((0,0,1)))
        width_axis.normalize()
        normal=tangent.cross(width_axis).normalized()
        for j in range(sides):
            a=2*pi*j/sides
            q=p+width_axis*(cos(a)*widths[i])+normal*(sin(a)*thicknesses[i])
            verts.append(tuple(q))
    for i in range(rings-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.extend([tuple(range(sides-1,-1,-1)),tuple((rings-1)*sides+j for j in range(sides))])
    ob=mesh_obj(name,verts,faces,material,coll,smooth=True)
    ob.data.materials.append(accent)
    # Cyan appears only as a restrained distal gradient band, not a stack of spikes.
    for poly in ob.data.polygons:
        ring_index=poly.index//sides
        if ring_index>=rings-3: poly.material_index=1
    groups={}
    for i,bn in enumerate(bone_names):
        groups.setdefault(bn,[]).extend(range(i*sides,(i+1)*sides))
    for bn,indices in groups.items():
        vg=ob.vertex_groups.new(name=bn); vg.add(indices,1.0,"REPLACE")
    mod=ob.modifiers.new("WH_Plume_Armature_Deform","ARMATURE"); mod.object=arm
    ob.parent=arm
    for poly in ob.data.polygons: poly.use_smooth=True
    return ob

def create_human_armature(coll):
    B=[
    ("root",(0,0,0),(0,0,.2),None),
    ("pelvis",(0,0,.82),(0,0,1.02),"root"),
    ("spine",(0,0,1.02),(0,0,1.28),"pelvis"),
    ("chest",(0,0,1.22),(0,0,1.43),"spine"),
    ("neck",(0,-.01,1.42),(0,-.02,1.54),"chest"),
    ("head",(0,-.02,1.52),(0,-.03,1.78),"neck"),
    ("upper_arm.L",(-.22,0,1.38),(-.39,-.01,1.18),"chest"),
    ("forearm.L",(-.39,-.01,1.18),(-.46,-.04,.99),"upper_arm.L"),
    ("hand.L",(-.46,-.04,.99),(-.48,-.08,.9),"forearm.L"),
    ("upper_arm.R",(.22,0,1.38),(.39,-.01,1.18),"chest"),
    ("forearm.R",(.39,-.01,1.18),(.46,-.04,.99),"upper_arm.R"),
    ("hand.R",(.46,-.04,.99),(.48,-.08,.9),"forearm.R"),
    ("thigh.L",(-.13,0,.91),(-.14,0,.5),"pelvis"),
    ("shin.L",(-.14,0,.5),(-.14,-.02,.13),"thigh.L"),
    ("foot.L",(-.14,-.02,.13),(-.14,-.23,.09),"shin.L"),
    ("thigh.R",(.13,0,.91),(.14,0,.5),"pelvis"),
    ("shin.R",(.14,0,.5),(.14,-.02,.13),"thigh.R"),
    ("foot.R",(.14,-.02,.13),(.14,-.23,.09),"shin.R"),
    ("cape_root",(0,.12,1.42),(0,.18,1.12),"chest"),
    ("cape_mid",(0,.18,1.12),(0,.24,.8),"cape_root"),
    ("cape_tip",(0,.24,.8),(0,.3,.58),"cape_mid")]
    return add_armature("WH_Trainer_Rig",coll,B)

def build_trainer():
    coll=collection("WH_V2_TRAINER")
    arm=create_human_armature(coll)
    # Tailored torso: continuous elliptical garment shell instead of stacked round primitives.
    def trainer_torso_weights(v):
        z=v.z
        if z<.98: return {"pelvis":1.0}
        if z<1.13:
            t=(z-.98)/.15; return {"pelvis":1.0-t,"spine":t}
        if z<1.39:
            t=(z-1.13)/.26; return {"spine":1.0-t,"chest":t}
        t=min(1.0,max(0.0,(z-1.39)/.10)); return {"chest":1.0-t,"neck":t}
    trainer_torso=loft_torso("Trainer_Tunic_Torso",
       [(.84,.23,.16),(.92,.27,.18),(1.02,.285,.19),(1.14,.31,.20),
        (1.28,.35,.215),(1.38,.34,.19),(1.45,.24,.15),(1.49,.13,.11)],
       M["cream"],coll,arm,trainer_torso_weights)
    def trainer_cloth_paint(v):
        chest=smooth01((v.z-1.08)/.38)
        noise=(sin(v.x*37+v.z*17)+sin(v.y*41-v.z*13))*.008
        lower=(.46,.34,.22); upper=(.79,.71,.58)
        return tuple(lower[i]*(1-chest)+upper[i]*chest+noise for i in range(3))
    paint_vertex_colors(trainer_torso,M["cream"],"WH_MAT_Trainer_Tunic_HandPaint","WH_Paint",trainer_cloth_paint)
    ellipsoid("Trainer_Linen_Yoke",(0,-.145,1.36),(.285,.062,.105),M["linen"],coll,arm,"chest",seg=28,rings=16)
    ellipsoid("Trainer_Neck",(0,-.015,1.49),(.115,.12,.15),M["skin"],coll,arm,"neck")
    ellipsoid("Trainer_Head",(0,-.035,1.66),(.207,.185,.245),M["skin"],coll,arm,"head",seg=32,rings=24)
    # Face toward -Y.
    for side in (-1,1):
        ellipsoid("Trainer_Eye_Sclera",(side*.082,-.224,1.69),(.045,.025,.055),M["white"],coll,arm,"head",seg=20,rings=12)
        ellipsoid("Trainer_Eye_Iris",(side*.082,-.246,1.69),(.024,.012,.032),M["hair"],coll,arm,"head",seg=16,rings=10)
        ellipsoid("Trainer_Eye_Glint",(side*.075,-.257,1.705),(.009,.006,.012),M["white"],coll,arm,"head",seg=12,rings=8)
        ellipsoid("Trainer_Brow",(side*.084,-.228,1.76),(.055,.018,.018),M["hair"],coll,arm,"head",rotation=(0,side*.12,0))
        ellipsoid("Trainer_Ear",(side*.218,-.012,1.65),(.055,.07,.085),M["skin"],coll,arm,"head")
    ellipsoid("Trainer_Nose",(0,-.24,1.635),(.035,.025,.03),M["skin"],coll,arm,"head")
    # Hair cap plus tapered swept locks; no bead-like hair clumps.
    ellipsoid("Trainer_Hair_Cap",(0,.005,1.83),(.215,.195,.145),M["hair"],coll,arm,"head")
    for i in range(11):
        x=-.19+(i%6)*.075
        z=1.84+random.uniform(-.018,.035)
        y=-.10+random.uniform(-.02,.08)
        tipx=x+random.uniform(-.045,.045)
        tipz=1.96+random.uniform(-.015,.05)
        tube_path("Trainer_Hair_Tuft_%02d"%i,
          [(x,y,z),(x*.92+tipx*.08,y-.075,z+.07),(tipx,y-.14,tipz)],
          [.055,.038,.003],["head"]*3,M["hair_hi"] if i%3==0 else M["hair"],coll,arm)
    # Continuous sleeves and trouser legs with blended bone weights; small caps remain as tailored accents.
    for side,label in [(-1,"L"),(1,"R")]:
        def sleeve_weights(v):
            if v.z>1.18: return {"upper_arm."+label:1.0}
            t=clamp01((1.18-v.z)/.22); return {"upper_arm."+label:1.0-t,"forearm."+label:t}
        organic_union("Trainer_Sleeve_"+label,[
          ((side*.30,-.005,1.31),(.105,.13,.17)),
          ((side*.37,-.02,1.18),(.09,.105,.17)),
          ((side*.435,-.035,1.04),(.075,.09,.14))
        ],M["linen"],coll,arm,sleeve_weights,voxel=.022)
        ellipsoid("Trainer_Shoulder_Mantle_"+label,(side*.29,-.01,1.36),(.09,.11,.085),M["teal"],coll,arm,"upper_arm."+label)
        ellipsoid("Trainer_Glove_"+label,(side*.47,-.07,.94),(.072,.067,.068),M["leather"],coll,arm,"hand."+label)
        def trouser_weights(v):
            if v.z>.51: return {"thigh."+label:1.0}
            t=clamp01((.51-v.z)/.20); return {"thigh."+label:1.0-t,"shin."+label:t}
        organic_union("Trainer_Trouser_Leg_"+label,[
          ((side*.13,.0,.68),(.12,.14,.26)),
          ((side*.14,-.015,.34),(.082,.105,.22))
        ],M["pants"],coll,arm,trouser_weights,voxel=.022)
        ellipsoid("Trainer_Boot_"+label,(side*.14,-.105,.105),(.095,.185,.105),M["boot"],coll,arm,"foot."+label)
        ellipsoid("Trainer_Boot_Cuff_"+label,(side*.14,-.005,.20),(.095,.105,.065),M["leather_light"],coll,arm,"shin."+label)
        ellipsoid("Trainer_Boot_Buckle_"+label,(side*.14,-.122,.21),(.043,.018,.030),M["bronze"],coll,arm,"shin."+label,seg=12,rings=8)
        # Small stitch/strap details give the explorer outfit a functional read.
        tube_path("Trainer_Glove_Cuff_"+label,[(side*.44,-.052,1.02),(side*.465,-.062,.99),(side*.48,-.07,.965)],
          [.025,.025,.02],["forearm."+label]*3,M["leather_light"],coll,arm)
    # Belt and equipment.
    ellipsoid("Trainer_Belt",(0,-.205,.99),(.32,.045,.055),M["leather"],coll,arm,"pelvis")
    ellipsoid("Trainer_Buckle",(0,-.25,.99),(.075,.025,.06),M["bronze"],coll,arm,"pelvis")
    ellipsoid("Trainer_Buckle_Gem",(0,-.278,.99),(.028,.012,.029),M["gem"],coll,arm,"pelvis",seg=12,rings=8)
    ellipsoid("Trainer_Pouch_L",(-.25,-.12,.93),(.105,.085,.10),M["leather"],coll,arm,"pelvis")
    ellipsoid("Trainer_Pouch_R",(.25,-.12,.93),(.105,.085,.10),M["leather"],coll,arm,"pelvis")
    # Backpack visible from rear.
    ellipsoid("Trainer_Backpack",(0,.235,1.22),(.24,.15,.30),M["leather"],coll,arm,"spine")
    ellipsoid("Trainer_Backpack_Flap",(0,.23,1.43),(.21,.16,.10),M["leather_light"],coll,arm,"chest")
    cylinder_between("Trainer_ScrollTube",(.16,.22,1.35),(.16,.22,1.64),.045,.045,M["cream"],coll,arm,"chest",10)
    ellipsoid("Trainer_ScrollCap",(.16,.22,1.65),(.06,.06,.025),M["bronze"],coll,arm,"chest")
    # Pelerine plane behind body, skinned to cape chain; decorative inset.
    verts=[(-.28,.19,1.43),(.28,.19,1.43),(.48,.24,.72),(.28,.28,.64),(-.28,.28,.64),(-.48,.24,.72)]
    cape=mesh_obj("Trainer_Teal_Cape",verts,[(0,1,2,3,4,5)],M["teal"],coll,arm,"cape_mid",False)
    sol=cape.modifiers.new("Cape_Thickness","SOLIDIFY"); sol.thickness=.025
    bev=cape.modifiers.new("Cape_Soft_Edge","BEVEL"); bev.width=.02; bev.segments=2
    # Cape edge piping as static bronze narrow strips weighted to cape.
    for side in (-1,1):
        leaf_mesh("Trainer_Cape_Edge",(side*.28,.205,1.42),(side*.47,.255,.72),.018,M["gold"],coll,arm,"cape_mid")
    # Hood draped around neck.
    ellipsoid("Trainer_Hood_Back",(0,.08,1.48),(.22,.18,.16),M["teal"],coll,arm,"chest")
    # Compass emblem on back shoulder area.
    ellipsoid("Trainer_Back_Compass",(0,.395,1.37),(.105,.018,.105),M["bronze"],coll,arm,"chest")
    ellipsoid("Trainer_Back_Compass_Core",(0,.416,1.37),(.052,.012,.052),M["gem"],coll,arm,"chest")
    return coll,arm

def create_zephyra_armature(coll):
    B=[
    ("root",(0,0,0),(0,0,.18),None),
    ("pelvis",(0,.55,.92),(0,.55,1.10),"root"),
    ("spine",(0,.28,1.02),(0,-.10,1.10),"pelvis"),
    ("chest",(0,-.10,1.08),(0,-.48,1.15),"spine"),
    ("neck",(0,-.48,1.16),(0,-.79,1.24),"chest"),
    ("head",(0,-.78,1.24),(0,-1.08,1.32),"neck"),
    ("ear.L",(-.18,-.88,1.42),(-.27,-.92,1.80),"head"),
    ("ear.R",(.18,-.88,1.42),(.27,-.92,1.80),"head"),
    ("fin.L",(-.34,.0,1.18),(-.78,.18,1.44),"chest"),
    ("fin.R",(.34,.0,1.18),(.78,.18,1.44),"chest"),
    ("front_upper.L",(-.30,-.36,.86),(-.34,-.40,.48),"chest"),
    ("front_lower.L",(-.34,-.40,.48),(-.35,-.46,.19),"front_upper.L"),
    ("front_paw.L",(-.35,-.46,.19),(-.35,-.60,.12),"front_lower.L"),
    ("front_upper.R",(.30,-.36,.86),(.34,-.40,.48),"chest"),
    ("front_lower.R",(.34,-.40,.48),(.35,-.46,.19),"front_upper.R"),
    ("front_paw.R",(.35,-.46,.19),(.35,-.60,.12),"front_lower.R"),
    ("hind_upper.L",(-.31,.58,.86),(-.35,.62,.48),"pelvis"),
    ("hind_lower.L",(-.35,.62,.48),(-.35,.53,.19),"hind_upper.L"),
    ("hind_paw.L",(-.35,.53,.19),(-.35,.38,.12),"hind_lower.L"),
    ("hind_upper.R",(.31,.58,.86),(.35,.62,.48),"pelvis"),
    ("hind_lower.R",(.35,.62,.48),(.35,.53,.19),"hind_upper.R"),
    ("hind_paw.R",(.35,.53,.19),(.35,.38,.12),"hind_lower.R"),
    ]
    for side,sign in [("L",-1),("R",1)]:
        B.append(("tail_%s_01"%side,(sign*.22,.72,1.02),(sign*.30,1.12,1.14),"pelvis"))
        B.append(("tail_%s_02"%side,(sign*.30,1.12,1.14),(sign*.48,1.52,1.35),"tail_%s_01"%side))
        B.append(("tail_%s_03"%side,(sign*.48,1.52,1.35),(sign*.65,1.92,1.55),"tail_%s_02"%side))
    B.extend([
    ("tail_center_01",(0,.78,1.04),(0,1.22,1.20),"pelvis"),
    ("tail_center_02",(0,1.22,1.20),(0,1.70,1.45),"tail_center_01"),
    ("tail_center_03",(0,1.70,1.45),(0,2.20,1.70),"tail_center_02")])
    return add_armature("WH_Zephyra_Rig",coll,B)

def build_zephyra():
    coll=collection("WH_V2_ZEPHYRA")
    arm=create_zephyra_armature(coll)
    # Fuse torso, chest, haunches, neck and skull into one smooth organic silhouette.
    def zephyra_body_weights(v):
        y=v.y
        if y<-.78: return {"head":1.0}
        if y<-.58:
            t=(y+.78)/.20; return {"head":t,"neck":1.0-t}
        if y<-.34:
            t=(y+.58)/.24; return {"neck":1.0-t,"chest":t}
        if y<-.02:
            t=(y+.34)/.32; return {"chest":1.0-t,"spine":t}
        if y<.40:
            t=(y+.02)/.42; return {"spine":1.0-t,"pelvis":t}
        return {"pelvis":1.0}
    zephyra_body=organic_union("Zephyra_Organic_Body",[
      ((0,.12,1.02),(.395,.80,.315)),
      ((0,-.35,1.06),(.365,.46,.335)),
      ((-.21,.55,.98),(.265,.34,.30)),
      ((.21,.55,.98),(.265,.34,.30)),
      ((0,-.64,1.20),(.285,.34,.30)),
      ((0,-.91,1.31),(.325,.31,.285))
    ],M["fur"],coll,arm,zephyra_body_weights,voxel=.030)
    def zephyra_fur_paint(v):
        belly=smooth01((1.03-v.z)/.32)
        face=smooth01((-v.y-.58)/.42)*.42
        dorsal=smooth01((v.z-1.05)/.48)*.10
        base=(.55,.39,.22); light=(.86,.77,.61)
        n=(sin(v.x*29+v.y*17)+sin(v.z*23-v.y*11))*.009
        c=[base[i]*(1-belly*.58-face)+light[i]*(belly*.58+face)+dorsal*(.14,.08,.025)[i] for i in range(3)]
        return tuple(max(0,min(1,q+n)) for q in c)
    paint_vertex_colors(zephyra_body,M["fur"],"WH_MAT_Zephyra_HandPainted_Fur","WH_Paint",zephyra_fur_paint)
    ellipsoid("Zephyra_Chest_Bib",(0,-.70,1.00),(.27,.045,.22),M["fur_light"],coll,arm,"chest",seg=28,rings=18)
    ellipsoid("Zephyra_Face_Cream",(0,-1.155,1.22),(.235,.045,.14),M["fur_light"],coll,arm,"head",seg=28,rings=18)
    ellipsoid("Zephyra_Forehead_Mask",(0,-1.225,1.36),(.27,.045,.095),M["mask"],coll,arm,"head",seg=28,rings=16)
    ellipsoid("Zephyra_Muzzle",(0,-1.255,1.205),(.19,.105,.115),M["fur_light"],coll,arm,"head",seg=28,rings=18)
    ellipsoid("Zephyra_Nose",(0,-1.355,1.235),(.055,.032,.040),M["mask"],coll,arm,"head",seg=16,rings=12)
    ellipsoid("Zephyra_Chin",(0,-1.20,1.145),(.14,.085,.055),M["fur_light"],coll,arm,"head",seg=20,rings=12)
    # Eyes layered for readable expression.
    for side,label in [(-1,"L"),(1,"R")]:
        ellipsoid("Zephyra_EyeSocket_"+label,(side*.205,-1.245,1.345),(.083,.030,.073),M["mask"],coll,arm,"head",seg=24,rings=16)
        ellipsoid("Zephyra_Iris_"+label,(side*.205,-1.271,1.345),(.050,.018,.055),M["eye"],coll,arm,"head",seg=24,rings=14)
        ellipsoid("Zephyra_Pupil_"+label,(side*.205,-1.287,1.345),(.020,.009,.039),M["black"],coll,arm,"head",seg=18,rings=12)
        ellipsoid("Zephyra_Glint_"+label,(side*.219,-1.297,1.368),(.012,.006,.013),M["white"],coll,arm,"head",seg=12,rings=8)
        # cheek ruff
        ellipsoid("Zephyra_Cheek_"+label,(side*.30,-.98,1.18),(.11,.135,.12),M["fur"],coll,arm,"head")
        leaf_mesh("Zephyra_Ear_"+label,(side*.16,-.88,1.48),(side*.27,-.96,1.91),.13,M["fur_warm"],coll,arm,"ear."+label)
        leaf_mesh("Zephyra_Ear_Inner_"+label,(side*.17,-1.005,1.52),(side*.25,-1.045,1.82),.055,M["teal_fur"],coll,arm,"ear."+label)
        # Each leg is fused from overlapping anatomical volumes into one continuous weighted limb.
        fy=-.42; hy=.57
        def front_leg_weights(v):
            z=v.z
            if z>.58: return {"front_upper."+label:1.0}
            if z>.28:
                t=(.58-z)/.30; return {"front_upper."+label:1.0-t,"front_lower."+label:t}
            if z>.16:
                t=(.28-z)/.12; return {"front_lower."+label:1.0-t,"front_paw."+label:t}
            return {"front_paw."+label:1.0}
        organic_union("Zephyra_Front_Leg_"+label,[
          ((side*.31,fy,.68),(.125,.16,.25)),
          ((side*.34,fy-.025,.38),(.095,.125,.22)),
          ((side*.35,fy-.13,.14),(.13,.18,.10))
        ],M["fur_light"],coll,arm,front_leg_weights,voxel=.024)
        def hind_leg_weights(v):
            z=v.z
            if z>.58: return {"hind_upper."+label:1.0}
            if z>.28:
                t=(.58-z)/.30; return {"hind_upper."+label:1.0-t,"hind_lower."+label:t}
            if z>.16:
                t=(.28-z)/.12; return {"hind_lower."+label:1.0-t,"hind_paw."+label:t}
            return {"hind_paw."+label:1.0}
        organic_union("Zephyra_Hind_Leg_"+label,[
          ((side*.31,hy,.68),(.15,.22,.25)),
          ((side*.35,hy+.025,.38),(.105,.13,.21)),
          ((side*.35,hy-.10,.14),(.135,.18,.10))
        ],M["fur"],coll,arm,hind_leg_weights,voxel=.024)
        # claws at the toe tips
        for j in (-1,0,1):
            ellipsoid("Zephyra_Claw_"+label,(side*.35+j*.065,fy-.28,.105),(.025,.055,.025),M["claw"],coll,arm,"front_paw."+label,seg=10,rings=6)
    # Mane tufts form a layered neck silhouette.
    for i in range(7):
        x=(-1 if i%2 else 1)*random.uniform(.18,.36)
        y=-.48+random.uniform(-.15,.25); z=1.22+random.uniform(-.05,.12)
        leaf_mesh("Zephyra_Mane_Tuft_%02d"%i,(x,y,z),(x*1.25,y-.18,z+random.uniform(.06,.22)),.09,M["fur_light"] if i%2 else M["fur"],coll,arm,"neck")
    # Glider fins are shaped, tapered blades with thickness, a curved leading edge and a cyan vein.
    for side,label in [(-1,"L"),(1,"R")]:
        fin_points=[
          (side*.31,-.02,1.22),
          (side*.48,.02,1.28),
          (side*.68,.14,1.38),
          (side*.88,.28,1.49),
          (side*1.04,.40,1.58)
        ]
        wing_blade("Zephyra_Glider_Fin_"+label,fin_points,
          [.035,.12,.17,.105,.006],[.018,.042,.047,.028,.004],
          M["teal_fur"],coll,arm,"fin."+label,accent=M["cyan"])
        tube_path("Zephyra_Glider_Fin_Vein_"+label,
          [(side*.36,-.035,1.24),(side*.53,.0,1.31),(side*.71,.11,1.40),(side*.91,.27,1.51)],
          [.018,.015,.011,.004],["fin."+label]*4,M["cyan"],coll,arm)
    # Three independently skinned feather-plume tails: broad, layered and swept backward.
    tail_defs=[
      ("left",
       [(-.22,.73,1.02),(-.28,.91,1.04),(-.39,1.13,1.10),(-.52,1.38,1.18),(-.67,1.62,1.29),(-.82,1.82,1.40),(-.92,1.98,1.47)],
       [.045,.105,.17,.205,.19,.115,.004],
       [.035,.075,.095,.105,.09,.055,.003],
       ["tail_L_01","tail_L_01","tail_L_02","tail_L_02","tail_L_03","tail_L_03","tail_L_03"]),
      ("center",
       [(0,.78,1.04),(0,.98,1.08),(0,1.22,1.15),(0,1.49,1.25),(0,1.76,1.36),(0,2.02,1.45),(0,2.22,1.50)],
       [.05,.12,.19,.235,.22,.13,.004],
       [.035,.08,.105,.12,.10,.06,.003],
       ["tail_center_01","tail_center_01","tail_center_02","tail_center_02","tail_center_03","tail_center_03","tail_center_03"]),
      ("right",
       [(.22,.73,1.02),(.28,.91,1.04),(.39,1.13,1.10),(.52,1.38,1.18),(.67,1.62,1.29),(.82,1.82,1.40),(.92,1.98,1.47)],
       [.045,.105,.17,.205,.19,.115,.004],
       [.035,.075,.095,.105,.09,.055,.003],
       ["tail_R_01","tail_R_01","tail_R_02","tail_R_02","tail_R_03","tail_R_03","tail_R_03"])
    ]
    for name,pts,widths,thicknesses,bones in tail_defs:
        plume_mesh("Zephyra_Tail_Plume_"+name,pts,widths,thicknesses,
          M["fur_warm"],M["cyan"],coll,arm,bones)
    # Forehead crystal and collar mark.
    ellipsoid("Zephyra_Wind_Crystal",(0,-1.12,1.53),(.075,.075,.115),M["cyan"],coll,arm,"head",rotation=(.25,0,0),seg=16,rings=12)
    ellipsoid("Zephyra_Chest_Gem",(0,-.77,1.02),(.06,.035,.075),M["cyan"],coll,arm,"chest",seg=16,rings=12)
    return coll,arm

def add_clip(arm, name, frames, rotations):
    ad=arm.animation_data_create()
    action=bpy.data.actions.new(name)
    arm.animation_data.action=action
    for frame in frames:
        for pb in arm.pose.bones:
            pb.rotation_mode="XYZ"
            pb.rotation_euler=rotations.get(pb.name,(0,0,0)) if frame==frames[1] else (0,0,0)
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=pb.name)
    action.frame_range=(frames[0],frames[-1])
    track=ad.nla_tracks.new(); track.name=name
    strip=track.strips.new(name,frames[0],action); strip.name=name
    strip.blend_type="REPLACE"; strip.extrapolation="NOTHING"
    ad.action=None
    return action

def animate_trainer(arm):
    clips=[
    ("WH_Trainer_Idle",{ "spine":(.015,0,.01),"head":(0,0,.025),"cape_mid":(.035,0,0)}),
    ("WH_Trainer_Walk",{ "pelvis":(.04,0,0),"upper_arm.L":(.32,0,0),"upper_arm.R":(-.32,0,0),"thigh.L":(-.42,0,0),"thigh.R":(.42,0,0),"cape_mid":(.12,0,0)}),
    ("WH_Trainer_Sprint",{ "spine":(.12,0,0),"upper_arm.L":(.72,0,0),"upper_arm.R":(-.72,0,0),"thigh.L":(-.68,0,0),"thigh.R":(.68,0,0),"cape_mid":(.30,0,0)}),
    ("WH_Trainer_Bond",{ "chest":(.06,0,0),"head":(.08,0,-.12),"upper_arm.R":(-.55,0,-.25),"forearm.R":(-.25,0,0),"cape_mid":(-.08,0,0)})]
    for n,rot in clips: add_clip(arm,n,[1,13,25],rot)

def animate_zephyra(arm):
    clips=[
    ("WH_Zephyra_Idle",{"spine":(.015,0,0),"head":(0,.03,0),"ear.L":(.05,0,.04),"ear.R":(-.05,0,-.04),"tail_center_02":(.03,0,.08),"tail_L_02":(-.02,0,.06),"tail_R_02":(.02,0,-.06)}),
    ("WH_Zephyra_Walk",{"spine":(.06,0,0),"front_upper.L":(.28,0,0),"front_upper.R":(-.28,0,0),"hind_upper.L":(-.25,0,0),"hind_upper.R":(.25,0,0),"tail_center_02":(.08,0,0)}),
    ("WH_Zephyra_Sprint",{"spine":(.14,0,0),"neck":(-.08,0,0),"front_upper.L":(.58,0,0),"front_upper.R":(-.58,0,0),"hind_upper.L":(-.62,0,0),"hind_upper.R":(.62,0,0),"tail_center_02":(.18,0,0),"tail_L_02":(.12,0,.08),"tail_R_02":(.12,0,-.08)}),
    ("WH_Zephyra_Glide",{"spine":(-.10,0,0),"fin.L":(0,.0,-.65),"fin.R":(0,.0,.65),"front_upper.L":(-.18,0,0),"front_upper.R":(-.18,0,0),"tail_center_02":(.08,0,0)}),
    ("WH_Zephyra_Bond",{"head":(.12,0,-.08),"ear.L":(-.18,0,.12),"ear.R":(-.18,0,-.12),"tail_center_02":(.05,0,.35),"tail_L_02":(.02,0,.28),"tail_R_02":(.02,0,-.28)}),
    ("WH_Zephyra_DangerSense",{"spine":(.12,0,0),"head":(-.12,0,0),"ear.L":(0,0,.30),"ear.R":(0,0,-.30),"tail_center_02":(-.12,0,0),"tail_L_02":(-.1,0,.12),"tail_R_02":(-.1,0,-.12)})]
    for n,rot in clips: add_clip(arm,n,[1,13,25],rot)

def look_at(obj,target):
    direction=Vector(target)-obj.location
    obj.rotation_euler=direction.to_track_quat("-Z","Y").to_euler()

def setup_render():
    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x=1400; scene.render.resolution_y=1400; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"
    scene.render.film_transparent=False
    scene.render.engine="BLENDER_EEVEE_NEXT" if hasattr(scene,"eevee") is False else scene.render.engine
    scene.view_settings.view_transform="AgX" if "AgX" in bpy.context.scene.view_settings.bl_rna.properties["view_transform"].enum_items.keys() else "Standard"
    world=bpy.data.worlds.new("WH_Character_Studio_World") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world=world; world.use_nodes=True
    bg=world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value=(.055,.075,.11,1); bg.inputs["Strength"].default_value=.45
    # Matte studio floor.
    floor_mat=mat("WH_Studio_Floor",(.075,.095,.12),.92)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.035))
    floor=bpy.context.object; floor.name="WH_Studio_Floor"; floor.data.materials.append(floor_mat)
    # lighting
    def area(name,loc,power,color,size,target):
        d=bpy.data.lights.new(name,"AREA"); d.energy=power; d.color=color; d.shape="DISK"; d.size=size
        o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc; look_at(o,target); return o
    area("WH_Key_Warm",(4,-5,6),650,(1.0,.82,.66),5,(0,0,1))
    area("WH_Fill_Cool",(-4,-3,3.5),320,(.58,.78,1.0),4,(0,0,1))
    area("WH_Rim", (1,3,5),700,(.38,.78,1.0),3,(0,0,1))
    cd=bpy.data.cameras.new("WH_Studio_Camera"); cam=bpy.data.objects.new("WH_Studio_Camera",cd); scene.collection.objects.link(cam); scene.camera=cam
    cd.lens=52
    return cam,floor

def parse_glb(path):
    b=Path(path).read_bytes()
    if len(b)<20 or b[:4]!=b"glTF": raise RuntimeError("Invalid GLB header: "+str(path))
    version,length=struct.unpack_from("<II",b,4)
    if version!=2 or length!=len(b): raise RuntimeError("GLB header length/version mismatch")
    jlen,jtype=struct.unpack_from("<II",b,12)
    if jtype!=0x4E4F534A: raise RuntimeError("GLB JSON chunk missing")
    d=json.loads(b[20:20+jlen].decode("utf-8").rstrip(" \\t\\r\\n\\0"))
    skinned=sum(1 for m in d.get("meshes",[]) for p in m.get("primitives",[]) if "JOINTS_0" in p.get("attributes",{}) and "WEIGHTS_0" in p.get("attributes",{}))
    vertex_colored=sum(1 for m in d.get("meshes",[]) for p in m.get("primitives",[]) if "COLOR_0" in p.get("attributes",{}))
    joints=max([len(x.get("joints",[])) for x in d.get("skins",[])] or [0])
    return {"bytes":len(b),"version":version,"meshes":len(d.get("meshes",[])),"nodes":len(d.get("nodes",[])),"materials":len(d.get("materials",[])),"skins":len(d.get("skins",[])),"skin_joints":joints,"skinned_primitives":skinned,"vertex_color_primitives":vertex_colored,"animations":[x.get("name","") for x in d.get("animations",[])],"images":len(d.get("images",[])),"textures":len(d.get("textures",[]))}

def export_character(arm, coll, name, expected):
    # Blender's glTF exporter can collect NLA strips from every armature in a scene,
    # even when use_selection=True. Remove other rigs' strips temporarily, then restore them.
    removed=[]
    for other in list(bpy.context.scene.objects):
        if other.type=="ARMATURE" and other is not arm and other.animation_data:
            ad=other.animation_data
            specs=[]
            for track in list(ad.nla_tracks):
                strip_specs=[]
                for strip in list(track.strips):
                    strip_specs.append({
                        "name":strip.name,
                        "action":strip.action,
                        "frame_start":strip.frame_start,
                        "action_frame_start":strip.action_frame_start,
                        "action_frame_end":strip.action_frame_end,
                        "scale":strip.scale,
                        "repeat":strip.repeat,
                        "blend_type":strip.blend_type,
                        "extrapolation":strip.extrapolation,
                        "influence":strip.influence
                    })
                specs.append({"name":track.name,"strips":strip_specs})
                ad.nla_tracks.remove(track)
            removed.append((other,specs))

    try:
        bpy.ops.object.select_all(action="DESELECT")
        for ob in coll.objects:
            if ob.type=="MESH" or ob.type=="ARMATURE": ob.select_set(True)
        arm.select_set(True); bpy.context.view_layer.objects.active=arm
        path=OUT/(name+".glb")
        props=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
        kwargs={"filepath":str(path),"export_format":"GLB","use_selection":True}
        options={
            "export_animations":True,
            "export_skins":True,
            "export_nla_strips":True,
            "export_animation_mode":"NLA_TRACKS",
            "export_apply":False,
            "export_yup":True
        }
        for k,v in options.items():
            if k in props: kwargs[k]=v
        bpy.ops.export_scene.gltf(**kwargs)
    finally:
        # Restore the other rig's exact action strips for its own subsequent export and .blend.
        for other,specs in removed:
            ad=other.animation_data_create()
            for track_spec in specs:
                track=ad.nla_tracks.new(); track.name=track_spec["name"]
                for ss in track_spec["strips"]:
                    if not ss["action"]: continue
                    strip=track.strips.new(ss["name"],int(round(ss["frame_start"])),ss["action"])
                    strip.action_frame_start=ss["action_frame_start"]
                    strip.action_frame_end=ss["action_frame_end"]
                    strip.scale=ss["scale"]
                    strip.repeat=ss["repeat"]
                    strip.blend_type=ss["blend_type"]
                    strip.extrapolation=ss["extrapolation"]
                    strip.influence=ss["influence"]

    info=parse_glb(path)
    missing=[x for x in expected if x not in info["animations"]]
    unexpected=[x for x in info["animations"] if x not in expected]
    if info["skins"]<1: REPORT["errors"].append(name+": no glTF skin exported")
    if info.get("skinned_primitives",0)<5: REPORT["errors"].append(name+": missing JOINTS_0 / WEIGHTS_0 attributes")
    if info.get("vertex_color_primitives",0)<1: REPORT["warnings"].append(name+": no COLOR_0 vertex paint data exported")
    if missing: REPORT["errors"].append(name+": missing animation clips "+", ".join(missing))
    if unexpected: REPORT["errors"].append(name+": unexpected foreign animation clips "+", ".join(unexpected))
    if info["meshes"]<5: REPORT["warnings"].append(name+": unexpectedly low mesh count")
    REPORT["characters"][name]=info
    return path

def render_views(coll, focus, prefix, cam):
    scene=bpy.context.scene
    # Hide all character collections except current one.
    for c in scene.collection.children:
        if c.name.startswith("WH_V2_"): c.hide_render=(c!=coll)
    cam.data.lens=60
    targets={"front":(0,-4.8,1.12),"three_quarter":(3.6,-4.7,2.05),"side":(4.9,-.35,1.25),"back":(0,4.8,1.25)}
    for suffix,(x,y,z) in targets.items():
        cam.location=(x,y,z); look_at(cam,focus)
        scene.render.filepath=str(OUT/(prefix+"_"+suffix+".png"))
        bpy.ops.render.render(write_still=True)
        REPORT["outputs"][prefix+"_"+suffix+".png"]={"bytes":(OUT/(prefix+"_"+suffix+".png")).stat().st_size}


def render_pose_previews(coll, arm, prefix, focus, cam):
    """Render the middle key pose of every NLA clip with all other clips muted."""
    scene=bpy.context.scene
    for c in scene.collection.children:
        if c.name.startswith("WH_V2_"): c.hide_render=(c!=coll)
    old_pct=scene.render.resolution_percentage
    old_frame=scene.frame_current
    old_lens=cam.data.lens
    states=[(track,track.mute) for track in arm.animation_data.nla_tracks]
    scene.render.resolution_percentage=70
    cam.data.lens=60
    cam.location=(3.5,-4.8,2.05); look_at(cam,focus)
    for selected_track,_ in states:
        for track,_state in states:
            track.mute=(track is not selected_track)
        scene.frame_set(13)
        bpy.context.view_layer.update()
        suffix=selected_track.name.replace("WH_"+("Trainer_" if prefix=="trainer" else "Zephyra_"),"").lower()
        filename=prefix+"_pose_"+suffix+".png"
        scene.render.filepath=str(OUT/filename)
        bpy.ops.render.render(write_still=True)
        REPORT["outputs"][filename]={"bytes":(OUT/filename).stat().st_size,"pose_track":selected_track.name,"frame":13}
    for track,state in states: track.mute=state
    scene.frame_set(old_frame)
    scene.render.resolution_percentage=old_pct
    cam.data.lens=old_lens
    bpy.context.view_layer.update()

def main():
    # Clear default scene.
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name!="Collection": bpy.data.collections.remove(c)
    trainer_coll,trainer_arm=build_trainer()
    zephyra_coll,zephyra_arm=build_zephyra()
    animate_trainer(trainer_arm); animate_zephyra(zephyra_arm)
    cam,floor=setup_render()
    # Hide floor in GLB exports by not selecting it; export collection only.
    tglb=export_character(trainer_arm,trainer_coll,"WH_Trainer_V2",EXPECTED["trainer"])
    zglb=export_character(zephyra_arm,zephyra_coll,"WH_Zephyra_V2",EXPECTED["zephyra"])
    render_views(trainer_coll,(0,0,1.0),"trainer",cam)
    render_pose_previews(trainer_coll,trainer_arm,"trainer",(0,0,1.0),cam)
    render_views(zephyra_coll,(0,.25,1.0),"zephyra",cam)
    render_pose_previews(zephyra_coll,zephyra_arm,"zephyra",(0,.25,1.0),cam)
    # Restore both collections for a combined hero scene and save editable blend.
    for c in (trainer_coll,zephyra_coll): c.hide_render=False
    # Separate the two characters for the hero review render; individual GLBs remain origin-centred.
    trainer_arm.location.x=-1.30
    zephyra_arm.location.x=1.20
    scene=bpy.context.scene
    scene.render.resolution_x=1800; scene.render.resolution_y=1200; scene.render.resolution_percentage=85
    cam.data.type="ORTHO"
    cam.data.ortho_scale=5.15
    cam.location=(0.0,-9.5,3.05); look_at(cam,(0.0,0.25,1.05))
    scene.render.filepath=str(OUT/"trainer_zephyra_hero_review.png")
    bpy.ops.render.render(write_still=True)
    REPORT["outputs"]["trainer_zephyra_hero_review.png"]={"bytes":(OUT/"trainer_zephyra_hero_review.png").stat().st_size}
    blend=OUT/"WILDHAVEN_Trainer_Zephyra_V2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    REPORT["outputs"]["WILDHAVEN_Trainer_Zephyra_V2.blend"]={"bytes":blend.stat().st_size}
    REPORT["outputs"]["WH_Trainer_V2.glb"]={"bytes":tglb.stat().st_size}
    REPORT["outputs"]["WH_Zephyra_V2.glb"]={"bytes":zglb.stat().st_size}
    REPORT["expected_animations"]=EXPECTED
    REPORT["status"]="created" if not REPORT["errors"] else "created_with_errors"
    (OUT/"wildhaven_visual_master_v2_manifest.json").write_text(json.dumps(REPORT,indent=2,ensure_ascii=False),encoding="utf-8")
    print("WILDHAVEN_V2_MANIFEST="+json.dumps(REPORT,ensure_ascii=False))
    if REPORT["errors"]: raise RuntimeError("V2 asset validation failed: "+str(REPORT["errors"]))

try:
    main()
except Exception as e:
    REPORT["status"]="failed"; REPORT["errors"].append(str(e)); REPORT["traceback"]=traceback.format_exc()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"wildhaven_visual_master_v2_manifest.json").write_text(json.dumps(REPORT,indent=2,ensure_ascii=False),encoding="utf-8")
    print(REPORT["traceback"])
    raise
