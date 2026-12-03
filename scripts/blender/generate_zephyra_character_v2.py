#!/usr/bin/env python3
"""Wildhaven Zephyra Character V2 production candidate.

Creates an editable Blender source, a skinned GLB with named actions,
studio/gameplay/concept renders, and a machine-readable validation manifest.
This is a production candidate, not an approved final character until art review.
"""
from __future__ import annotations
import bpy, math, json, struct, sys, random
from pathlib import Path
from mathutils import Vector

random.seed(731204)
OUT = None
ARM = None
BONE_SEGMENTS = {}
COLL = None
MAT = {}

def args():
    import argparse
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir", required=True)
    p.add_argument("--render-size", type=int, default=1024)
    return p.parse_args(argv)

def material(name, color, roughness=0.75, metallic=0.0, emission=None, emission_strength=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=roughness
    bs.inputs["Metallic"].default_value=metallic
    if emission:
        if "Emission Color" in bs.inputs: bs.inputs["Emission Color"].default_value=(*emission,1)
        elif "Emission" in bs.inputs: bs.inputs["Emission"].default_value=(*emission,1)
        if "Emission Strength" in bs.inputs: bs.inputs["Emission Strength"].default_value=emission_strength
    return m

def make_materials():
    global MAT
    MAT={
      "fur_sand":material("WH_ZEP_Fur_Sand",(0.62,0.43,0.24),.84),
      "fur_cream":material("WH_ZEP_Fur_Cream",(0.86,0.74,0.55),.88),
      "fur_warm":material("WH_ZEP_Fur_Cinnamon",(0.38,0.19,0.095),.86),
      "fur_shadow":material("WH_ZEP_Fur_Shadow",(0.22,0.13,0.10),.9),
      "mask":material("WH_ZEP_Face_Mask",(0.035,0.055,0.105),.58),
      "ear_inner":material("WH_ZEP_Ear_Inner",(0.66,0.31,0.25),.82),
      "teal":material("WH_ZEP_Wind_Teal",(0.025,0.34,0.34),.46,.08),
      "cyan":material("WH_ZEP_Wind_Cyan",(0.16,0.68,0.67),.32,.08),
      "ice":material("WH_ZEP_Crystal_Ice",(0.35,0.82,0.82),.2,.15,(0.13,0.54,0.56),.55),
      "gold":material("WH_ZEP_Accent_Gold",(0.73,0.47,0.19),.42,.28),
      "eye":material("WH_ZEP_Eye_Aqua",(0.015,0.37,0.43),.16,.05,(0.01,0.13,0.16),.22),
      "pupil":material("WH_ZEP_Pupil",(0.008,0.015,0.026),.12),
      "glint":material("WH_ZEP_Eye_Glint",(0.96,0.99,0.95),.1,0,(0.65,0.75,0.7),.45),
      "nose":material("WH_ZEP_Nose",(0.055,0.035,0.042),.55),
      "claw":material("WH_ZEP_Claw",(0.12,0.12,0.13),.48),
      "mouth":material("WH_ZEP_Mouth",(0.12,0.045,0.035),.78),
    }

def collection(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c

def link_obj(obj, coll= None):
    c=coll or COLL
    for old in list(obj.users_collection): old.objects.unlink(obj)
    c.objects.link(obj)
    return obj

def add_uv(name, loc, scale, mat, segments=32, rings=20, coll=None, bone=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(mat); link_obj(o,coll)
    if bone: bind_rigid(o,bone)
    return o

def add_ico(name, loc, scale, mat, sub=2, bone=None, coll=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.append(mat); link_obj(o,coll)
    if bone: bind_rigid(o,bone)
    return o

def add_mesh(name, verts, faces, mat, coll=None):
    me=bpy.data.meshes.new(name+"_Mesh"); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    o=bpy.data.objects.new(name,me); (coll or COLL).objects.link(o)
    for p in me.polygons:p.use_smooth=True
    return o



def make_painted_texture(mat_key, base, amp=0.035, seed=1):
    """Small packed hand-painted-style mottling texture for the mobile character atlases."""
    size=256
    rng=random.Random(seed)
    pixels=[]
    # Directional soft streaks + fine mottling; deliberately subtle, not noisy camouflage.
    for y in range(size):
      v=y/(size-1)
      for x in range(size):
        u=x/(size-1)
        broad=0.55*math.sin(u*math.tau*5.0+0.7*math.sin(v*math.tau*2.0))
        fine=0.25*math.sin(u*math.tau*17.0+v*math.tau*4.0)
        grain=(rng.random()-0.5)*0.22
        n=(broad+fine+grain)*amp
        # A faint warm/cool hand-brushed variation across the UV field.
        brush=amp*0.25*math.sin(v*math.tau*3.0)
        pixels.extend((
          max(0,min(1,base[0]+n+brush)),
          max(0,min(1,base[1]+n*0.72)),
          max(0,min(1,base[2]+n*0.55-brush*0.35)),
          1.0
        ))
    img=bpy.data.images.new("WH_ZEP_TEX_"+mat_key.upper(),width=size,height=size,alpha=False)
    img.colorspace_settings.name="sRGB"
    img.pixels.foreach_set(pixels)
    img.pack()
    mat=MAT[mat_key]
    nodes=mat.node_tree.nodes; bs=nodes.get("Principled BSDF")
    tex=nodes.new("ShaderNodeTexImage"); tex.name="WH_Painted_"+mat_key; tex.label="Subtle hand-painted base colour"; tex.image=img
    tex.interpolation="Linear"
    mat.node_tree.links.new(tex.outputs["Color"],bs.inputs["Base Color"])
    return img


def apply_uv_and_textures():
    # Packed base-colour maps add controlled material variation without external files.
    texture_specs={
      "fur_sand":((.62,.43,.24),.045,11),
      "fur_cream":((.86,.74,.55),.028,12),
      "fur_warm":((.38,.19,.095),.035,13),
      "teal":((.025,.34,.34),.035,14),
      "cyan":((.16,.68,.67),.025,15),
      "ice":((.35,.82,.82),.02,16),
    }
    for key,(base,amp,seed) in texture_specs.items():
      make_painted_texture(key,base,amp,seed)
    # Every mesh receives a real UV map before GLB export.
    for obj in [o for o in COLL.objects if o.type=="MESH"]:
      if obj.data.uv_layers and len(obj.data.uv_layers)>0: continue
      bpy.ops.object.select_all(action="DESELECT")
      obj.select_set(True); bpy.context.view_layer.objects.active=obj
      bpy.ops.object.mode_set(mode="EDIT")
      bpy.ops.mesh.select_all(action="SELECT")
      bpy.ops.uv.smart_project(island_margin=0.018,angle_limit=1.15192)
      bpy.ops.object.mode_set(mode="OBJECT")

def add_metabody():
    mb=bpy.data.metaballs.new("WH_ZEP_OrganicBody_Meta"); mb.resolution=.075; mb.render_resolution=.055; mb.threshold=.62
    ob=bpy.data.objects.new("WH_ZEP_OrganicBody_Source",mb); COLL.objects.link(ob)
    # Fused main torso, chest, rump, neck, head, muzzle, shoulders, limbs and paws.
    parts=[
      ((0,-.10,.84),(.66,.98,.48)),
      ((0,-.65,.82),(.64,.62,.46)),
      ((0,.47,.88),(.60,.58,.49)),
      ((0,.72,1.04),(.39,.43,.43)),
      ((0,.98,1.22),(.39,.43,.37)),
      ((0,1.30,1.11),(.31,.36,.235)),
      ((0,1.12,1.08),(.30,.30,.22)),, 
      ((0,1.13,.98),(.22,.24,.15)),
    ]
    for side in (-1,1):
      # Shoulder / front leg and thigh / hind leg chains.
      parts += [
       ((side*.42,.46,.67),(.24,.31,.34)),
       ((side*.43,.49,.36),(.16,.19,.30)),
       ((side*.43,.62,.16),(.19,.24,.13)),
       ((side*.44,-.66,.66),(.26,.34,.34)),
       ((side*.45,-.70,.35),(.17,.19,.28)),
       ((side*.45,-.57,.15),(.20,.28,.13)),
      ]
    for co, size in parts:
      e=mb.elements.new(); e.type="ELLIPSOID"; e.co=co; e.radius=1
      e.size_x=size[0]; e.size_y=size[1]; e.size_z=size[2]
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    body=bpy.context.object; body.name="WH_ZEP_Body_Organic_Skin"; body.data.name="WH_ZEP_Body_Organic_Skin_Mesh"
    body.data.materials.append(MAT["fur_sand"])
    for p in body.data.polygons:p.use_smooth=True
    # A light smoothing pass removes metaball faceting but preserves silhouette.
    sm=body.modifiers.new("Organic_Surface_Smooth","SMOOTH"); sm.factor=1.15; sm.iterations=3
    bpy.context.view_layer.objects.active=body; bpy.ops.object.modifier_apply(modifier=sm.name)
    return body

def point_segment_distance(p,a,b):
    ab=b-a; denom=ab.length_squared
    if denom<1e-8:return (p-a).length
    t=max(0,min(1,(p-a).dot(ab)/denom))
    return (p-(a+ab*t)).length

def bone_definitions():
    BONE_SEGMENTS.clear()
    defs={}
    def B(n,h,t,parent): defs[n]=(Vector(h),Vector(t),parent)
    B("root",(0,0,.08),(0,0,.46),None)
    B("pelvis",(0,-.58,.72),(0,-.22,.82),"root")
    B("spine_01",(0,-.22,.82),(0,.12,.86),"pelvis")
    B("spine_02",(0,.12,.86),(0,.43,.91),"spine_01")
    B("chest",(0,.43,.91),(0,.69,1.0),"spine_02")
    B("neck",(0,.69,1.0),(0,.91,1.16),"chest")
    B("head",(0,.91,1.16),(0,1.24,1.25),"neck")
    for side,s in [(-1,"l"),(1,"r")]:
      B("foreleg_upper_"+s,(side*.42,.45,.69),(side*.43,.50,.37),"chest")
      B("foreleg_lower_"+s,(side*.43,.50,.37),(side*.43,.61,.17),"foreleg_upper_"+s)
      B("paw_front_"+s,(side*.43,.61,.17),(side*.43,.74,.12),"foreleg_lower_"+s)
      B("hindleg_upper_"+s,(side*.44,-.66,.68),(side*.45,-.70,.36),"pelvis")
      B("hindleg_lower_"+s,(side*.45,-.70,.36),(side*.45,-.57,.16),"hindleg_upper_"+s)
      B("paw_hind_"+s,(side*.45,-.57,.16),(side*.45,-.42,.12),"hindleg_lower_"+s)
      B("ear_"+s+"_base",(side*.18,1.00,1.43),(side*.22,.98,1.72),"head")
      B("ear_"+s+"_tip",(side*.22,.98,1.72),(side*.32,.88,2.02),"ear_"+s+"_base")
      B("glider_"+s+"_root",(side*.40,.20,1.10),(side*.72,-.05,1.15),"chest")
      B("glider_"+s+"_mid",(side*.72,-.05,1.15),(side*1.02,-.38,1.18),"glider_"+s+"_root")
      B("glider_"+s+"_tip",(side*1.02,-.38,1.18),(side*1.18,-.56,1.24),"glider_"+s+"_mid")
    for name, xoff, zoff in [("center",0,.0),("left",-.22,-.05),("right",.22,-.05)]:
      prefix="tail_"+name
      B(prefix+"_01",(xoff,-1.05,.90+zoff),(xoff*1.12,-1.45,1.12+zoff), "pelvis")
      B(prefix+"_02",(xoff*1.12,-1.45,1.12+zoff),(xoff*1.32,-1.88,1.42+zoff),prefix+"_01")
      B(prefix+"_03",(xoff*1.32,-1.88,1.42+zoff),(xoff*1.5,-2.24,1.73+zoff),prefix+"_02")
    B("jaw",(0,1.1,1.03),(0,1.35,1.0),"head")
    BONE_SEGMENTS.update({k:(v[0],v[1]) for k,v in defs.items()})
    return defs

def create_armature(defs):
    global ARM
    data=bpy.data.armatures.new("WH_ZEP_Rig_Data")
    ARM=bpy.data.objects.new("Zephyra_Rig",data); COLL.objects.link(ARM)
    bpy.context.view_layer.objects.active=ARM; ARM.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    eb={}
    for n,(h,t,parent) in defs.items():
      b=data.edit_bones.new(n); b.head=h; b.tail=t; b.use_deform=True; eb[n]=b
    for n,(h,t,parent) in defs.items():
      if parent: eb[n].parent=eb[parent]; eb[n].use_connect=False
    bpy.ops.object.mode_set(mode="OBJECT"); ARM.select_set(False)
    return ARM

BODY_BONES=["pelvis","spine_01","spine_02","chest","neck","head",
            "foreleg_upper_l","foreleg_lower_l","paw_front_l","foreleg_upper_r","foreleg_lower_r","paw_front_r",
            "hindleg_upper_l","hindleg_lower_l","paw_hind_l","hindleg_upper_r","hindleg_lower_r","paw_hind_r"]
def bind_mesh(obj, bones=None):
    bones=bones or list(BONE_SEGMENTS.keys())
    groups={n:obj.vertex_groups.new(name=n) for n in bones}
    for v in obj.data.vertices:
      p=obj.matrix_world @ v.co
      ds=[]
      for n in bones:
        a,b=BONE_SEGMENTS[n]; d=point_segment_distance(p,a,b)
        ds.append((d,n))
      ds.sort()
      chosen=ds[:2]
      # Gaussian-like inverse distance blend; all weights are normalized.
      inv=[1.0/max(.035,d)**2 for d,n in chosen]; total=sum(inv)
      for (d,n),w in zip(chosen,inv): groups[n].add([v.index],w/total,"REPLACE")
    mod=obj.modifiers.new("WH_ZEP_Armature","ARMATURE"); mod.object=ARM; mod.use_vertex_groups=True
    obj.parent=ARM
    return obj

def bind_rigid(obj,bone):
    g=obj.vertex_groups.new(name=bone)
    g.add(list(range(len(obj.data.vertices))),1.0,"REPLACE")
    m=obj.modifiers.new("WH_ZEP_Armature","ARMATURE"); m.object=ARM
    obj.parent=ARM
    return obj

def create_curve_tube(name, points, radii, mat, bones, radial=12):
    pts=[Vector(p) for p in points]; verts=[]; faces=[]; rings=[]
    for i,p in enumerate(pts):
      tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
      ref=Vector((0,0,1))
      if abs(tangent.dot(ref))>.94: ref=Vector((1,0,0))
      side=tangent.cross(ref).normalized(); up=tangent.cross(side).normalized()
      r=radii[i] if isinstance(radii,(list,tuple)) else radii
      for j in range(radial):
        a=math.tau*j/radial
        q=p+side*(math.cos(a)*r)+up*(math.sin(a)*r*.82)
        verts.append(tuple(q))
    for i in range(len(pts)-1):
      for j in range(radial):
        a=i*radial+j; b=i*radial+(j+1)%radial
        faces.append((a,b,b+radial,a+radial))
    faces.append(tuple(range(radial-1,-1,-1)))
    faces.append(tuple((len(pts)-1)*radial+j for j in range(radial)))
    o=add_mesh(name,verts,faces,mat)
    if bones: bind_mesh(o,bones)
    return o

def make_tail(name, side, zoff, length, mats):
    x=side*.26
    pts=[
      (x,-1.00,.92+zoff),
      (x*1.28,-1.28,.97+zoff),
      (x*1.55,-1.60,1.04+zoff),
      (x*1.85,-1.91,1.13+zoff),
      (x*2.15,-2.18,1.23+zoff),
      (x*2.40,-2.42,1.34+zoff),
    ]
    pts=[(px,-1.0+(py+1.0)*length,pz) for px,py,pz in pts]
    radii=[.17,.19,.17,.13,.085,.018]
    prefix="tail_"+name
    o=create_curve_tube("WH_ZEP_Tail_"+name,pts,radii,MAT["fur_warm"],[prefix+"_01",prefix+"_02",prefix+"_03"],14)
    # A tapered teal plume laid over the last tail segment, visually distinct from fur root.
    tipPts=[pts[2],pts[3],pts[4],(pts[5][0],pts[5][1]-.08,pts[5][2]+.025)]
    tip=create_curve_tube("WH_ZEP_Tail_WindPlume_"+name,tipPts,[.11,.13,.085,.006],MAT["teal"],[prefix+"_02",prefix+"_03"],12)
    create_leaf("WH_ZEP_Tail_Feather_"+name,pts[3],(pts[5][0],pts[5][1]-.10,pts[5][2]+.10),.12,MAT["cyan"],[prefix+"_02",prefix+"_03"],.012)
    # Short bright edge feather at the tip.
    add_ico("WH_ZEP_Tail_Glint_"+name,tipPts[-1],(.045,.07,.055),MAT["ice"],2,prefix+"_03")
    return [o,tip]

def create_leaf(name, base, tip, width, mat, bone, thickness=.035):
    a=Vector(base); b=Vector(tip); axis=(b-a).normalized()
    ref=Vector((0,1,0))
    if abs(axis.dot(ref))>.92: ref=Vector((1,0,0))
    side=axis.cross(ref).normalized(); normal=axis.cross(side).normalized()
    verts=[]; faces=[]; rows=12; cols=7
    for i in range(rows):
      t=i/(rows-1); center=a.lerp(b,t)+normal*math.sin(math.pi*t)*width*.12
      half=max(.005,width*(math.sin(math.pi*t)**.72))
      for j in range(cols):
        u=(j/(cols-1))*2-1
        verts.append(tuple(center+side*(u*half)+normal*(math.sin((u+1)*math.pi/2)*thickness)))
    for i in range(rows-1):
      for j in range(cols-1):
        q=i*cols+j; faces.append((q,q+1,q+1+cols,q+cols))
    o=add_mesh(name,verts,faces,mat)
    if isinstance(bone,(list,tuple)): bind_mesh(o,list(bone))
    else: bind_rigid(o,bone)
    solid=o.modifiers.new("Membrane_Thickness","SOLIDIFY"); solid.thickness=.018
    return o

def create_glider(side, s):
    root=(side*.38,.20,1.08)
    mid=(side*.62,-.02,1.13)
    tip=(side*.94,-.38,1.20)
    sweep=[root,mid,tip]
    # One leaf-like main membrane + a second narrow trailing vane.
    bp="glider_"+s.lower()
    create_leaf("WH_ZEP_Glider_Membrane_"+s,root,tip,.15,MAT["cyan"],[bp+"_root",bp+"_mid",bp+"_tip"],.020)
    create_curve_tube("WH_ZEP_Glider_Rim_"+s,[root,mid,tip],[.020,.014,.004],MAT["gold"],[bp+"_root",bp+"_mid",bp+"_tip"],8)
    # Two fine trailing vanes create an aerodynamic feather-fan silhouette.
    for i in range(2):
      b=(side*(.43+i*.08),.13-i*.07,1.10+i*.02)
      t=(side*(.64+i*.09),-.10-i*.08,1.15+i*.02)
      create_leaf("WH_ZEP_Glider_Feather_"+s+str(i),b,t,.045,MAT["teal"],bp+"_mid",.012)

def create_ears(side,s):
    bp="ear_"+s.lower()
    base=(side*.18,1.00,1.43); mid=(side*.22,.98,1.68); tip=(side*.31,.90,1.94)
    # The outer shell is a broad leaf-shaped ear, not a thin cone.
    create_leaf("WH_ZEP_Ear_Outer_"+s,base,tip,.19,MAT["fur_warm"],[bp+"_base",bp+"_tip"],.038)
    # Inner ear inset follows the same curvature and stays visible from front/three-quarter.
    create_leaf("WH_ZEP_Ear_Inner_"+s,(side*.205,1.085,1.52),(side*.285,.965,1.84),.085,MAT["ear_inner"],bp+"_tip",.014)
    create_curve_tube("WH_ZEP_Ear_Rim_"+s,[base,mid,tip],[.026,.018,.004],MAT["fur_cream"],[bp+"_base",bp+"_tip"],8)
    add_ico("WH_ZEP_Ear_LightMark_"+s,(side*.265,.93,1.82),(.018,.024,.075),MAT["ice"],2,bp+"_tip")

def create_face():
    # The front of the creature is +Y. Eye sockets sit on the forward-facing surface.
    for side,s in [(-1,"L"),(1,"R")]:
      add_uv("WH_ZEP_EyeSocket_"+s,(side*.285,1.205,1.315),(.118,.052,.094),MAT["mask"],32,20,COLL,"head")
      add_uv("WH_ZEP_Eyeball_"+s,(side*.292,1.238,1.315),(.070,.032,.066),MAT["eye"],32,20,COLL,"head")
      add_uv("WH_ZEP_Pupil_"+s,(side*.294,1.264,1.313),(.030,.015,.044),MAT["pupil"],24,16,COLL,"head")
      add_uv("WH_ZEP_Catchlight_"+s,(side*.278,1.278,1.340),(.014,.008,.016),MAT["glint"],16,10,COLL,"head")
      # Brow follows the upper cheek line; it is not a floating eyebrow sphere.
      create_curve_tube("WH_ZEP_Brow_"+s,[(side*.39,1.18,1.39),(side*.29,1.225,1.405),(side*.19,1.20,1.39)],[.026,.032,.018],MAT["fur_warm"],["head"],10)
      # Cheek ruff layers follow the head.
      for i in range(2):
        create_leaf("WH_ZEP_CheekRuff_"+s+str(i),(side*(.31+i*.045),1.16-i*.045,1.16-i*.055),
                    (side*(.43+i*.05),1.10-i*.055,1.10-i*.06),.075-i*.012,MAT["fur_cream"] if i==0 else MAT["fur_warm"],"head",.018)
    add_uv("WH_ZEP_Nose",(0,1.49,1.115),(.075,.045,.055),MAT["nose"],24,16,COLL,"head")
    create_curve_tube("WH_ZEP_Mouth_Line",[(0,1.455,1.045),(-.075,1.45,1.015),(0,1.455,1.005),(.075,1.45,1.015)],[.010,.009,.009,.010],MAT["mouth"],["jaw"],8)
    add_ico("WH_ZEP_Forehead_Crystal",(0,1.315,1.515),(.075,.085,.115),MAT["ice"],2,"head")
    # Four tiny crystal facets frame the central stone.
    for side in (-1,1):
      add_ico("WH_ZEP_Crystal_Facet",(side*.11,1.27,1.52),(.035,.065,.08),MAT["gold"],1,"head")
    # Brow tufts and forehead fur.
    for side in (-1,1):
      create_leaf("WH_ZEP_Brow_Tuft",(side*.08,1.20,1.48),(side*.18,1.17,1.56),.07,MAT["fur_cream"],"head",.02)

def add_fur_clumps():
    # Controlled medium-scale fur forms; no noisy spikes over the entire body.
    clumps=[
      ((-.25,.62,1.10),(-.39,.78,1.24),.10,"neck"),
      ((.25,.62,1.10),(.39,.78,1.24),.10,"neck"),
      ((-.40,.32,1.02),(-.55,.22,1.14),.095,"chest"),
      ((.40,.32,1.02),(.55,.22,1.14),.095,"chest"),
      ((-.40,-.42,1.02),(-.55,-.55,1.12),.10,"spine_01"),
      ((.40,-.42,1.02),(.55,-.55,1.12),.10,"spine_01"),
    ]
    for i,(a,b,w,bone) in enumerate(clumps):
      create_curve_tube("WH_ZEP_FurClump_%02d"%i,[a,b],[w,w*.05],MAT["fur_cream"],[bone],8)

def create_body():
    body=add_metabody()
    bind_mesh(body,BODY_BONES)
    # Warm mask gradient is represented as fitted, skinned surface accents.
    add_uv("WH_ZEP_Chest_Bib",(0,.72,.72),(.30,.10,.29),MAT["fur_cream"],32,20,COLL,"chest")
    return body

def create_bones_and_rig():
    defs=bone_definitions()
    create_armature(defs)

def key_pose(action_name, poses, end_frame=32):
    action=bpy.data.actions.new(action_name)
    ARM.animation_data_create(); ARM.animation_data.action=action
    for bone_name,frames in poses.items():
      pb=ARM.pose.bones.get(bone_name)
      if not pb: continue
      pb.rotation_mode="XYZ"
      for frame,rot in frames:
        pb.rotation_euler=rot
        pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bone_name)
    # Explicit action range and interpolation.
    # Action frame range is derived from its keyframes by Blender; do not assign it.
    for fc in action.fcurves:
      for kp in fc.keyframe_points:
        kp.interpolation="BEZIER"
    return action

def create_animations():
    # Values are deliberately subtle; runtime testing will tune speed and amplitude.
    key_pose("Idle_Calm",{
      "spine_01":[(1,(0,0,0)),(16,(.025,0,0)),(32,(0,0,0))],
      "neck":[(1,(0,0,0)),(16,(-.025,0,.012)),(32,(0,0,0))],
      "head":[(1,(0,0,0)),(16,(.012,0,-.035)),(32,(0,0,0))],
      "ear_l_base":[(1,(0,0,0)),(10,(.03,0,-.04)),(22,(0,0,0)),(32,(0,0,0))],
      "ear_r_base":[(1,(0,0,0)),(17,(-.02,0,.03)),(32,(0,0,0))],
      "tail_center_02":[(1,(0,0,0)),(16,(.035,0,0)),(32,(0,0,0))],
      "tail_left_02":[(1,(0,0,0)),(16,(0,.025,0)),(32,(0,0,0))],
      "tail_right_02":[(1,(0,0,0)),(16,(0,-.025,0)),(32,(0,0,0))],
    },32)
    key_pose("Idle_Curious",{
      "neck":[(1,(0,0,0)),(12,(.08,0,0)),(24,(.08,0,0)),(40,(0,0,0))],
      "head":[(1,(0,0,0)),(12,(0,0,-.16)),(24,(0,0,.10)),(40,(0,0,0))],
      "ear_l_base":[(1,(0,0,0)),(12,(0,0,-.12)),(40,(0,0,0))],
      "ear_r_base":[(1,(0,0,0)),(12,(0,0,-.08)),(40,(0,0,0))],
      "tail_center_02":[(1,(0,0,0)),(20,(.10,0,0)),(40,(0,0,0))],
    },40)
    key_pose("Walk",{
      "foreleg_upper_l":[(1,(.24,0,0)),(9,(-.24,0,0)),(17,(.24,0,0))],
      "foreleg_upper_r":[(1,(-.24,0,0)),(9,(.24,0,0)),(17,(-.24,0,0))],
      "hindleg_upper_l":[(1,(-.26,0,0)),(9,(.26,0,0)),(17,(-.26,0,0))],
      "hindleg_upper_r":[(1,(.26,0,0)),(9,(-.26,0,0)),(17,(.26,0,0))],
      "spine_01":[(1,(0,0,0)),(9,(.03,0,0)),(17,(0,0,0))],
      "tail_center_01":[(1,(0,0,0)),(9,(0,.06,0)),(17,(0,0,0))],
    },17)
    key_pose("Trot",{
      "foreleg_upper_l":[(1,(.38,0,0)),(8,(-.38,0,0)),(16,(.38,0,0))],
      "foreleg_upper_r":[(1,(-.38,0,0)),(8,(.38,0,0)),(16,(-.38,0,0))],
      "hindleg_upper_l":[(1,(-.40,0,0)),(8,(.40,0,0)),(16,(-.40,0,0))],
      "hindleg_upper_r":[(1,(.40,0,0)),(8,(-.40,0,0)),(16,(.40,0,0))],
      "tail_center_02":[(1,(0,0,0)),(8,(.11,0,0)),(16,(0,0,0))],
      "tail_left_02":[(1,(0,0,0)),(8,(.0,.07,0)),(16,(0,0,0))],
      "tail_right_02":[(1,(0,0,0)),(8,(0,-.07,0)),(16,(0,0,0))],
    },16)
    key_pose("Sprint",{
      "spine_01":[(1,(.10,0,0)),(8,(.02,0,0)),(16,(.10,0,0))],
      "foreleg_upper_l":[(1,(.56,0,0)),(8,(-.56,0,0)),(16,(.56,0,0))],
      "foreleg_upper_r":[(1,(-.56,0,0)),(8,(.56,0,0)),(16,(-.56,0,0))],
      "hindleg_upper_l":[(1,(-.62,0,0)),(8,(.62,0,0)),(16,(-.62,0,0))],
      "hindleg_upper_r":[(1,(.62,0,0)),(8,(-.62,0,0)),(16,(.62,0,0))],
      "glider_l_root":[(1,(0,0,0)),(8,(0,0,-.18)),(16,(0,0,0))],
      "glider_r_root":[(1,(0,0,0)),(8,(0,0,.18)),(16,(0,0,0))],
      "tail_center_01":[(1,(.10,0,0)),(8,(-.06,0,0)),(16,(.10,0,0))],
    },16)
    key_pose("Glide_Start",{
      "glider_l_root":[(1,(0,0,0)),(18,(0,0,-.42)),(30,(0,0,-.42))],
      "glider_r_root":[(1,(0,0,0)),(18,(0,0,.42)),(30,(0,0,.42))],
      "glider_l_mid":[(1,(0,0,0)),(22,(0,0,-.25)),(30,(0,0,-.25))],
      "glider_r_mid":[(1,(0,0,0)),(22,(0,0,.25)),(30,(0,0,.25))],
      "spine_01":[(1,(0,0,0)),(22,(.08,0,0)),(30,(.08,0,0))],
      "tail_center_02":[(1,(0,0,0)),(18,(.12,0,0)),(30,(.12,0,0))],
    },30)
    key_pose("Glide_Loop",{
      "glider_l_root":[(1,(0,0,-.35)),(16,(0,0,-.43)),(32,(0,0,-.35))],
      "glider_r_root":[(1,(0,0,.35)),(16,(0,0,.43)),(32,(0,0,.35))],
      "tail_center_02":[(1,(.04,0,0)),(16,(-.04,0,0)),(32,(.04,0,0))],
      "tail_left_02":[(1,(.02,0,0)),(16,(-.03,0,0)),(32,(.02,0,0))],
      "tail_right_02":[(1,(-.02,0,0)),(16,(.03,0,0)),(32,(-.02,0,0))],
    },32)
    key_pose("Glide_Land",{
      "glider_l_root":[(1,(0,0,-.42)),(20,(0,0,-.18)),(32,(0,0,0))],
      "glider_r_root":[(1,(0,0,.42)),(20,(0,0,.18)),(32,(0,0,0))],
      "spine_01":[(1,(.05,0,0)),(20,(-.12,0,0)),(32,(0,0,0))],
      "tail_center_01":[(1,(0,0,0)),(20,(.10,0,0)),(32,(0,0,0))],
    },32)
    key_pose("Bond_Approach",{
      "neck":[(1,(0,0,0)),(16,(.08,0,0)),(32,(.08,0,0))],
      "head":[(1,(0,0,0)),(16,(0,0,-.10)),(32,(0,0,-.10))],
      "tail_center_01":[(1,(0,0,0)),(20,(.13,0,0)),(32,(.13,0,0))],
      "ear_l_base":[(1,(0,0,0)),(16,(0,0,-.12)),(32,(0,0,-.12))],
      "ear_r_base":[(1,(0,0,0)),(16,(0,0,.12)),(32,(0,0,.12))],
    },32)
    key_pose("Bond_Bow",{
      "spine_01":[(1,(0,0,0)),(16,(.14,0,0)),(32,(0,0,0))],
      "neck":[(1,(0,0,0)),(16,(-.18,0,0)),(32,(0,0,0))],
      "head":[(1,(0,0,0)),(16,(.12,0,0)),(32,(0,0,0))],
      "tail_center_02":[(1,(0,0,0)),(16,(.18,0,0)),(32,(0,0,0))],
    },32)
    key_pose("Danger_Sense",{
      "spine_01":[(1,(0,0,0)),(8,(-.08,0,0)),(24,(-.08,0,0))],
      "neck":[(1,(0,0,0)),(8,(.10,0,0)),(24,(.10,0,0))],
      "ear_l_base":[(1,(0,0,0)),(8,(0,0,-.10)),(24,(0,0,-.10))],
      "ear_r_base":[(1,(0,0,0)),(8,(0,0,.10)),(24,(0,0,.10))],
      "tail_center_01":[(1,(0,0,0)),(8,(-.12,0,0)),(24,(-.12,0,0))],
    },24)
    key_pose("Hit_Recover",{
      "spine_01":[(1,(0,0,0)),(5,(.22,0,0)),(16,(-.05,0,0)),(28,(0,0,0))],
      "head":[(1,(0,0,0)),(5,(-.12,0,0)),(16,(.04,0,0)),(28,(0,0,0))],
      "tail_center_01":[(1,(0,0,0)),(5,(.16,0,0)),(28,(0,0,0))],
    },28)

def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()

def add_studio():
    # Neutral dark-teal studio, soft floor and broad softboxes.
    world=bpy.data.worlds.new("WH_ZEP_Studio_World") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world=world; world.use_nodes=True
    bg=world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value=(.045,.065,.085,1); bg.inputs["Strength"].default_value=.28
    floorMat=material("WH_Studio_Floor",(.075,.105,.12),.9)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,.035))
    floor=bpy.context.object; floor.name="WH_Studio_Floor"; floor.data.materials.append(floorMat)
    # Lights.
    for name,loc,power,size,color in [
      ("Key", (4,1,5),620,4.0,(1.0,.78,.57)),
      ("Fill",(-4,2,3),340,3.5,(.44,.75,1.0)),
      ("Rim",(0,-4,4),680,3.0,(.32,.9,.9)),
      ("Front",(0,5,2.5),230,2.5,(1.0,.9,.78)),
    ]:
      ld=bpy.data.lights.new("WH_Studio_"+name,"AREA"); lo=bpy.data.objects.new("WH_Studio_"+name,ld); bpy.context.scene.collection.objects.link(lo)
      lo.location=loc; ld.energy=power; ld.shape="DISK"; ld.size=size; ld.color=color; aim(lo,(0,0,1))
    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [i.identifier for i in scene.render.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
    scene.render.resolution_x=1024; scene.render.resolution_y=1024; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX" if "AgX" in [x.name for x in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    scene.view_settings.exposure=-0.55
    scene.view_settings.look="AgX - Medium High Contrast" if "AgX - Medium High Contrast" in [x.name for x in scene.view_settings.bl_rna.properties["look"].enum_items] else "Medium High Contrast"
    # Active camera is assigned by render_view after the studio is prepared.

def render_view(name, loc, target, out, ortho=4.8, silhouette=False, size=None):
    scene=bpy.context.scene
    cd=bpy.data.cameras.new("Camera_"+name); cam=bpy.data.objects.new("Camera_"+name,cd); scene.collection.objects.link(cam)
    cam.location=loc; aim(cam,target); cam.data.type="ORTHO"; cam.data.ortho_scale=ortho; scene.camera=cam
    if silhouette:
      # Override all character meshes with a pure dark material for silhouette readability.
      black=material("WH_ZEP_Silhouette_Black",(.008,.012,.017),1)
      for ob in COLL.objects:
        if ob.type=="MESH":
          ob.data.materials.clear(); ob.data.materials.append(black)
    if size:
      scene.render.resolution_x=size; scene.render.resolution_y=size
    scene.render.filepath=str(out); bpy.ops.render.render(write_still=True)
    if silhouette:
      for ob in COLL.objects:
        if ob.type=="MESH":
          ob.data.materials.clear()
          for m in ob.get("_wh_original_materials",[]): ob.data.materials.append(bpy.data.materials.get(m))
    return cam

def build():
    global COLL
    # Reset scene; keep only scene datablocks created by this generator.
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
      if c.name=="Collection": continue
      bpy.data.collections.remove(c)
    root=bpy.data.collections.get("Collection")
    if root:
      for o in list(root.objects): root.objects.unlink(o)
    COLL=collection("WILDHAVEN | ZEPHYRA V2 CHARACTER")
    make_materials()
    create_bones_and_rig()
    create_body()
    create_face()
    add_fur_clumps()
    for side,s,zoff,length in [(0,"center",0,1.0),(-1,"left",-.04,.90),(1,"right",-.04,.92)]:
      make_tail(s,side,zoff,length,MAT)
    create_ears(-1,"L"); create_ears(1,"R")
    create_glider(-1,"L"); create_glider(1,"R")
    create_animations()
    apply_uv_and_textures()
    # Ensure all character mesh geometry is linked under one named art collection.
    for ob in list(bpy.context.scene.objects):
      if ob.type in {"MESH","ARMATURE"} and ob.name.startswith("WH_ZEP_") or ob.name=="Zephyra_Rig":
        if COLL not in ob.users_collection: COLL.objects.link(ob)
    return COLL

def validate_and_export(outdir):
    scene=bpy.context.scene
    # Keep source scene fully editable.
    add_studio()
    blend=outdir/"WILDHAVEN_ZEPHYRA_CHARACTER_V2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    # Export only character collection meshes and armature.
    bpy.ops.object.select_all(action="DESELECT")
    exportables=[]
    for ob in COLL.objects:
      if ob.type in {"MESH","ARMATURE"}:
        ob.select_set(True); exportables.append(ob)
    ARM.select_set(True)
    bpy.context.view_layer.objects.active=ARM
    glb=outdir/"zephyra_character_v2.glb"
    result=bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True,
        export_animations=True, export_animation_mode="ACTIONS", export_skins=True, export_apply=True,
        export_texcoords=True, export_normals=True, export_materials="EXPORT",
        export_image_format="AUTO", export_cameras=False, export_lights=False,
        export_extras=True, export_yup=True)
    if "FINISHED" not in result: raise RuntimeError("glTF export did not finish: "+str(result))
    if not glb.exists() or glb.stat().st_size<50000: raise RuntimeError("GLB export missing or unexpectedly small")
    # Parse GLB container and core glTF contracts.
    data=glb.read_bytes()
    if data[:4]!=b"glTF": raise RuntimeError("Invalid GLB magic")
    jlen,jtype=struct.unpack_from("<I4s",data,12)
    if jtype!=b"JSON": raise RuntimeError("Missing JSON chunk")
    doc=json.loads(data[20:20+jlen].decode("utf-8").rstrip(" \\t\\r\\n\\0"))
    skin_count=len(doc.get("skins",[])); anims=[a.get("name","") for a in doc.get("animations",[])]
    nodes=doc.get("nodes",[]); meshes=doc.get("meshes",[]); mats=doc.get("materials",[])
    # Check every skin joint index references a node, and all animation channels are valid.
    for sk in doc.get("skins",[]):
      for joint in sk.get("joints",[]):
        if joint<0 or joint>=len(nodes): raise RuntimeError("Skin joint index out of range")
    for an in doc.get("animations",[]):
      for ch in an.get("channels",[]):
        ni=ch.get("target",{}).get("node",-1)
        if ni<0 or ni>=len(nodes): raise RuntimeError("Animation channel target out of range")
    required=["Idle_Calm","Idle_Curious","Walk","Trot","Sprint","Glide_Start","Glide_Loop","Glide_Land","Bond_Approach","Bond_Bow","Danger_Sense","Hit_Recover"]
    missing=[x for x in required if x not in anims]
    if skin_count<1: raise RuntimeError("Export contains no glTF skin")
    if missing: raise RuntimeError("Missing animation actions: "+", ".join(missing))
    if not any(n.get("name")=="Zephyra_Rig" for n in nodes): raise RuntimeError("Zephyra_Rig not exported")
    manifest={
      "status":"created","asset":"Zephyra","version":"2.0-candidate","blender_version":bpy.app.version_string,
      "source_blend":blend.name,"glb":glb.name,"glb_bytes":glb.stat().st_size,
      "nodes":len(nodes),"meshes":len(meshes),"materials":len(mats),"skins":skin_count,
      "animations":anims,"required_animation_count":len(required),"triangle_count":sum((doc.get("accessors",[])[p["indices"]]["count"]//3 if "indices" in p else doc.get("accessors",[])[p["attributes"]["POSITION"]]["count"]//3) for m in meshes for p in m.get("primitives",[])), 
      "textures":len(doc.get("textures",[])),"images":len(doc.get("images",[])),
      "body_vertex_count":sum(len(o.data.vertices) for o in COLL.objects if o.type=="MESH"),
      "notes":["Stylized production candidate generated from blended organic forms and custom rig; requires art review and Babylon runtime validation."],
    }
    (outdir/"zephyra_character_v2_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    return manifest

def previews(outdir,size):
    # Character front is toward +Y. Hero view sees face; gameplay view sees back silhouette.
    render_view("hero_three_quarter",(3.6,4.8,2.35),(0,0,1.02),outdir/"zephyra_hero_three_quarter.png",4.7,size=size)
    render_view("front",(0,5.7,1.45),(0,0,1.05),outdir/"zephyra_front.png",4.5,size=size)
    render_view("side",(5.8,0,1.4),(0,0,1.05),outdir/"zephyra_side.png",4.7,size=size)
    render_view("gameplay_back_three_quarter",(3.6,-5.5,2.2),(0,0,1.0),outdir/"zephyra_gameplay_back_three_quarter.png",5.2,size=size)
    # Silhouette: render material override via temporary material slots; easier create separate black material override.
    scene=bpy.context.scene
    original=scene.view_settings.view_transform
    scene.view_settings.view_transform="Standard"
    old=[]
    black=material("WH_ZEP_Silhouette_Override",(.005,.008,.012),1)
    for ob in COLL.objects:
      if ob.type=="MESH":
        mats=[m.name if m else "" for m in ob.data.materials]; old.append((ob,mats))
        ob.data.materials.clear(); ob.data.materials.append(black)
    render_view("silhouette",(3.6,4.8,2.35),(0,0,1.02),outdir/"zephyra_silhouette.png",4.7,size=size)
    for ob,mnames in old:
      ob.data.materials.clear()
      for n in mnames:
        if n and bpy.data.materials.get(n): ob.data.materials.append(bpy.data.materials[n])
    scene.view_settings.view_transform=original
    # Restore render camera to hero; keep source scene with hero camera.
    return True

def main():
    global OUT
    a=args(); OUT=Path(a.output_dir).resolve(); OUT.mkdir(parents=True,exist_ok=True)
    build()
    manifest=validate_and_export(OUT)
    previews(OUT,a.render_size)
    # Save again after adding studio cameras/lights so the .blend is re-renderable.
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"WILDHAVEN_ZEPHYRA_CHARACTER_V2.blend"))
    manifest["previews"]=[
      "zephyra_hero_three_quarter.png","zephyra_front.png","zephyra_side.png",
      "zephyra_gameplay_back_three_quarter.png","zephyra_silhouette.png"
    ]
    (OUT/"zephyra_character_v2_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print("WILDHAVEN_ZEPHYRA_V2_MANIFEST="+json.dumps(manifest))
    print("WILDHAVEN_ZEPHYRA_V2_DONE")
if __name__=="__main__": main()
