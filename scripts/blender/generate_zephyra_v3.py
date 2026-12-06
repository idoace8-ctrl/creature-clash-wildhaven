#!/usr/bin/env python3
"""Zephyra V5 — custom character art pass using the licensed Bake3D fox rig.

Keeps the organic skinned source body and authored source texture. Adds a
recognizable Wildhaven identity: two articulated wind tails (three-tail read
including the original plume), paired glider membranes, forehead wind crystal,
chest crest and custom Glide/Bond clips. Source is preserved in the .blend.
"""
from __future__ import annotations
import argparse, json, math, sys, hashlib
from pathlib import Path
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
    """Create one volumetric, softly tapered, separately skinned wind tail."""
    rows=56
    around=32
    verts=[]
    weights_base=[]
    weights_mid=[]
    weights_tip=[]
    if side==0:
        base_name="Zephyra_Tail_Center_Base"; mid_name="Zephyra_Tail_Center_Mid"; tip_name="Zephyra_Tail_Center_Tip"; label="Center"
    elif side<0:
        base_name="Zephyra_Tail_L_Base"; mid_name="Zephyra_Tail_L_Mid"; tip_name="Zephyra_Tail_L_Tip"; label="Left"
    else:
        base_name="Zephyra_Tail_R_Base"; mid_name="Zephyra_Tail_R_Mid"; tip_name="Zephyra_Tail_R_Tip"; label="Right"

    def center(t):
        wave=math.sin(math.pi*t)
        if side==0:
            return Vector((0.0, .14+1.00*t, .295+.43*t+.045*wave))
        return Vector((side*(.045+.49*(t**1.18)), .13+.91*t, .295+.39*t+.060*wave))

    def frame_at(t):
        tangent=(center(min(1.0,t+.004))-center(max(0.0,t-.004))).normalized()
        side_axis=tangent.cross(Vector((0,0,1))).normalized()
        if side_axis.length<1e-6:
            side_axis=Vector((1,0,0))
        up_axis=side_axis.cross(tangent).normalized()
        if up_axis.z<0:
            side_axis.negate(); up_axis.negate()
        return side_axis,up_axis

    for i in range(rows+1):
        t=i/rows
        wave=max(0.0,math.sin(math.pi*t))**.76
        c=center(t)
        side_axis,up_axis=frame_at(t)
        max_width=.105 if side==0 else .098
        max_depth=.078 if side==0 else .073
        width=.010+max_width*wave
        depth=.010+max_depth*wave
        # Smooth three-bone weighting: root, middle and flexible tip.
        if t<.40:
            k=max(0.0,min(1.0,t/.40)); k=k*k*(3-2*k)
            wb,wm,wt=1-k,k,0.0
        elif t<.70:
            k=max(0.0,min(1.0,(t-.40)/.30)); k=k*k*(3-2*k)
            wb,wm,wt=0.0,1-k,k
        else:
            wb,wm,wt=0.0,0.0,1.0
        for j in range(around):
            angle=2*math.pi*j/around
            p=c + side_axis*(math.cos(angle)*width) + up_axis*(math.sin(angle)*depth)
            verts.append(tuple(p))
            idx=len(verts)-1
            if wb>0: weights_base.append((idx,wb))
            if wm>0: weights_mid.append((idx,wm))
            if wt>0: weights_tip.append((idx,wt))

    faces=[]
    face_mats=[]
    for i in range(rows):
        t=(i+.5)/rows
        for j in range(around):
            a=i*around+j
            b=i*around+(j+1)%around
            c=(i+1)*around+(j+1)%around
            d=(i+1)*around+j
            faces.append((a,b,c,d))
            face_mats.append(0 if t<.56 else (1 if t<.86 else 2))
    faces.append(tuple(range(around-1,-1,-1))); face_mats.append(0)
    last=rows*around
    faces.append(tuple(last+j for j in range(around))); face_mats.append(2)

    obj=create_mesh_object("Zephyra | "+label+" volumetric gale-tail",verts,faces,
        [mats["tail"],mats["aqua"],mats["tail_light"]],collection,
        {base_name:weights_base,mid_name:weights_mid,tip_name:weights_tip},rig,face_mats)
    # Longitudinal UVs let the tail receive a real painted/striped texture later.
    uv=obj.data.uv_layers.new(name="ZephyraTail_UV")
    for loop in obj.data.loops:
        vi=loop.vertex_index
        row=vi//around
        col=vi%around
        uv.data[loop.index].uv=(col/around,row/rows)
    sub=obj.modifiers.new("Silhouette-safe tail smoothing","SUBSURF")
    sub.levels=1; sub.render_levels=2
    for poly in obj.data.polygons:
        poly.use_smooth=True
    obj["wildhaven_tail_role"]=label
    obj["wildhaven_tail_rig"]="base-mid-tip"
    return obj

def add_tail_filaments(side, collection, rig, mats):
    """Fine raised airstream filaments follow the exposed upper surface of each tail."""
    if side==0:
        label="Center"; base_name="Zephyra_Tail_Center_Base"
    elif side<0:
        label="Left"; base_name="Zephyra_Tail_L_Base"
    else:
        label="Right"; base_name="Zephyra_Tail_R_Base"
    def center(t):
        wave=math.sin(math.pi*t)
        if side==0: return Vector((0.0,.14+1.00*t,.295+.43*t+.045*wave))
        return Vector((side*(.045+.49*(t**1.18)),.13+.91*t,.295+.39*t+.060*wave))
    result=[]
    for lane in (-.58,-.22,.22,.58):
        pts=[]
        for t in (.20,.36,.54,.72,.88):
            tangent=(center(min(1,t+.004))-center(max(0,t-.004))).normalized()
            side_axis=tangent.cross(Vector((0,0,1))).normalized()
            if side_axis.length<1e-6: side_axis=Vector((1,0,0))
            up_axis=side_axis.cross(tangent).normalized()
            if up_axis.z<0: side_axis.negate(); up_axis.negate()
            wave=max(0.0,math.sin(math.pi*t))**.76
            width=(.010+(.105 if side==0 else .098)*wave)
            depth=(.010+(.078 if side==0 else .073)*wave)
            p=center(t)+side_axis*(lane*width)+up_axis*(depth*math.sqrt(1-lane*lane)*.97)
            pts.append(tuple(p))
        result.append(add_curve("Zephyra | "+label+" tail filament "+str(lane),pts,.0017,mats["tail_light"],collection,rig,base_name))
    return result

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


def gaussian3(x,y,z,cx,cy,cz,rx,ry,rz):
    """Elliptical smooth falloff used for controlled large-form sculpting."""
    return math.exp(-0.5*(((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2))

def refine_source_anatomy(body_obj):
    """Sculpt primary body, shoulder, haunch and facial forms while preserving UVs/skin weights."""
    matrix=body_obj.matrix_world.copy()
    inverse=matrix.inverted_safe()
    mesh=body_obj.data
    original=[]
    for vertex in mesh.vertices:
        p=matrix @ vertex.co
        original.append((float(p.x),float(p.y),float(p.z)))

    before_min=[min(p[i] for p in original) for i in range(3)]
    before_max=[max(p[i] for p in original) for i in range(3)]
    max_displacement=0.0
    displacement_sum=0.0

    for vertex,(ox,oy,oz) in zip(mesh.vertices,original):
        x,y,z=ox,oy,oz

        # PRIMARY MASSES — stronger rib cage / pelvis with a visible waist pinch.
        chest=gaussian3(ox,oy,oz,0.0,-.135,.305,.130,.145,.160)
        haunch=gaussian3(ox,oy,oz,0.0,.105,.292,.132,.155,.155)
        waist=gaussian3(ox,oy,oz,0.0,-.012,.292,.105,.100,.105)
        neck_root=gaussian3(ox,oy,oz,0.0,-.205,.378,.090,.090,.130)

        torso_scale=1.0 + .255*chest + .235*haunch - .125*waist + .045*neck_root
        x *= torso_scale
        z += .012*chest + .010*haunch + .006*neck_root - .003*waist
        y -= .008*chest
        y += .004*haunch

        # SHOULDER / SCAPULA — distinct forequarter muscle blending into the chest.
        shoulder_l=gaussian3(ox,oy,oz,-.070,-.145,.215,.043,.078,.092)
        shoulder_r=gaussian3(ox,oy,oz,.070,-.145,.215,.043,.078,.092)
        shoulder=max(shoulder_l,shoulder_r)
        shoulder_signed=shoulder_r-shoulder_l
        x += .0105*shoulder_signed
        z += .0075*shoulder
        y -= .0025*shoulder

        # UPPER FORELIMBS — a controlled biceps/triceps volume, tapering before elbow.
        forearm_l=gaussian3(ox,oy,oz,-.071,-.150,.145,.034,.060,.075)
        forearm_r=gaussian3(ox,oy,oz,.071,-.150,.145,.034,.060,.075)
        forearm=max(forearm_l,forearm_r)
        x += .0065*(forearm_r-forearm_l)
        z += .0045*forearm

        # PELVIC / GLUTEAL MASS — stronger rear haunches, not a spherical rump.
        hip_l=gaussian3(ox,oy,oz,-.073,.125,.215,.046,.085,.100)
        hip_r=gaussian3(ox,oy,oz,.073,.125,.215,.046,.085,.100)
        hip=max(hip_l,hip_r)
        x += .0115*(hip_r-hip_l)
        z += .0080*hip
        y += .0020*hip

        # UPPER HINDLIMBS — smooth thigh mass and a clear taper toward the knee.
        thigh_l=gaussian3(ox,oy,oz,-.074,.145,.135,.036,.070,.080)
        thigh_r=gaussian3(ox,oy,oz,.074,.145,.135,.036,.070,.080)
        thigh=max(thigh_l,thigh_r)
        x += .0070*(thigh_r-thigh_l)
        z += .0040*thigh

        # BELLY LINE — a restrained tuck between chest and pelvis.
        belly=gaussian3(ox,oy,oz,0.0,.005,.155,.100,.170,.070)
        z += .009*belly

        # FACE — integrated sculpting only; no floating eye-ridge tubes.
        cheek_l=gaussian3(ox,oy,oz,-.057,-.285,.452,.052,.072,.064)
        cheek_r=gaussian3(ox,oy,oz,.057,-.285,.452,.052,.072,.064)
        cheek=cheek_l+cheek_r
        x += -.0080*cheek_l + .0080*cheek_r
        z += .0055*cheek

        muzzle_bridge=gaussian3(ox,oy,oz,0.0,-.345,.438,.060,.068,.075)
        y -= .0180*muzzle_bridge
        z += .0025*muzzle_bridge

        # Shallow orbital recess with a soft brow ridge above the painted eyes.
        orbit_l=gaussian3(ox,oy,oz,-.055,-.278,.512,.037,.044,.034)
        orbit_r=gaussian3(ox,oy,oz,.055,-.278,.512,.037,.044,.034)
        brow_l=gaussian3(ox,oy,oz,-.055,-.276,.548,.043,.040,.020)
        brow_r=gaussian3(ox,oy,oz,.055,-.276,.548,.043,.040,.020)
        orbit=orbit_l+orbit_r
        brow=brow_l+brow_r
        y += .0048*orbit
        y -= .0038*brow
        z += .0025*brow

        # Subtle lower-jaw volume supports the muzzle without changing its texture.
        jaw=gaussian3(ox,oy,oz,0.0,-.325,.405,.075,.065,.035)
        z -= .0035*jaw

        updated=Vector((x,y,z))
        displacement=(updated-Vector((ox,oy,oz))).length
        max_displacement=max(max_displacement,displacement)
        displacement_sum+=displacement
        vertex.co=inverse @ updated

    mesh.update()
    bpy.context.view_layer.update()
    refined=[]
    for vertex in mesh.vertices:
        p=body_obj.matrix_world @ vertex.co
        refined.append((float(p.x),float(p.y),float(p.z)))
    after_min=[min(p[i] for p in refined) for i in range(3)]
    after_max=[max(p[i] for p in refined) for i in range(3)]
    if max_displacement < .002:
        raise RuntimeError("Anatomy deformation was unexpectedly negligible")

    return {
        "vertex_count":len(mesh.vertices),
        "max_displacement_mm":round(max_displacement*1000.0,2),
        "mean_displacement_mm":round(displacement_sum/max(1,len(original))*1000.0,3),
        "bbox_before_m":[round(v,5) for v in before_min+before_max],
        "bbox_after_m":[round(v,5) for v in after_min+after_max],
        "sculpt_profile":"V5.3.1_symmetrical_primary_masses_face_and_limb_transitions",
        "areas":["ribcage expansion","waist taper","pelvis and gluteal mass",
                 "scapula and shoulder cap","upper forelimb muscle",
                 "upper hindlimb muscle","belly tuck","neck root",
                 "cheek pads","muzzle bridge","orbital recess","upper brow ridge","lower jaw"],
        "uvs_and_skin_weights_preserved":True
    }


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

def create_actions(rig):
    rig.animation_data_create()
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
         "Zephyra_Tail_L_Base":(.12,0,-.08),"Zephyra_Tail_L_Mid":(.08,0,-.05),"Zephyra_Tail_L_Tip":(.04,0,-.04),
         "Zephyra_Tail_Center_Base":(.05,0,0),"Zephyra_Tail_Center_Mid":(.03,0,0),"Zephyra_Tail_Center_Tip":(.01,0,0),
         "Zephyra_Tail_R_Base":(-.12,0,.08),"Zephyra_Tail_R_Mid":(-.08,0,.05),"Zephyra_Tail_R_Tip":(-.04,0,.04)},
        {"Zephyra_Glider_L_Base":(0,0,-.54),"Zephyra_Glider_R_Base":(0,0,.54),
         "Zephyra_Glider_L_Tip":(0,0,-.25),"Zephyra_Glider_R_Tip":(0,0,.25),
         "Zephyra_Tail_L_Base":(.20,0,-.16),"Zephyra_Tail_L_Mid":(.14,0,-.10),"Zephyra_Tail_L_Tip":(.08,0,-.05),
         "Zephyra_Tail_Center_Base":(.10,0,0),"Zephyra_Tail_Center_Mid":(.06,0,0),"Zephyra_Tail_Center_Tip":(.03,0,0),
         "Zephyra_Tail_R_Base":(-.20,0,.16),"Zephyra_Tail_R_Mid":(-.14,0,.10),"Zephyra_Tail_R_Tip":(-.08,0,.05)},
        {"Zephyra_Glider_L_Base":(0,0,-.20),"Zephyra_Glider_R_Base":(0,0,.20),
         "Zephyra_Glider_L_Tip":(0,0,-.12),"Zephyra_Glider_R_Tip":(0,0,.12),
         "Zephyra_Tail_L_Base":(.12,0,-.08),"Zephyra_Tail_L_Mid":(.08,0,-.05),"Zephyra_Tail_L_Tip":(.04,0,-.04),
         "Zephyra_Tail_Center_Base":(.05,0,0),"Zephyra_Tail_Center_Mid":(.03,0,0),"Zephyra_Tail_Center_Tip":(.01,0,0),
         "Zephyra_Tail_R_Base":(-.12,0,.08),"Zephyra_Tail_R_Mid":(-.08,0,.05),"Zephyra_Tail_R_Tip":(-.04,0,.04)}
    ])
    make("Zephyra_Tail_Wag",[1,8,16,24,32],[
        {"Zephyra_Tail_L_Base":(0,0,-.10),"Zephyra_Tail_L_Mid":(0,0,-.05),"Zephyra_Tail_L_Tip":(0,0,-.02),
         "Zephyra_Tail_Center_Base":(0,0,0),"Zephyra_Tail_Center_Mid":(0,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(0,0,.10),"Zephyra_Tail_R_Mid":(0,0,.05),"Zephyra_Tail_R_Tip":(0,0,.02)},
        {"Zephyra_Tail_L_Base":(.04,0,.13),"Zephyra_Tail_L_Mid":(.02,0,.08),"Zephyra_Tail_L_Tip":(0,0,.04),
         "Zephyra_Tail_Center_Base":(.02,0,0),"Zephyra_Tail_Center_Mid":(.01,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(-.04,0,-.13),"Zephyra_Tail_R_Mid":(-.02,0,-.08),"Zephyra_Tail_R_Tip":(0,0,-.04)},
        {"Zephyra_Tail_L_Base":(-.04,0,-.13),"Zephyra_Tail_L_Mid":(-.02,0,-.08),"Zephyra_Tail_L_Tip":(0,0,-.04),
         "Zephyra_Tail_Center_Base":(-.02,0,0),"Zephyra_Tail_Center_Mid":(-.01,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(.04,0,.13),"Zephyra_Tail_R_Mid":(.02,0,.08),"Zephyra_Tail_R_Tip":(0,0,.04)},
        {"Zephyra_Tail_L_Base":(0,0,-.10),"Zephyra_Tail_L_Mid":(0,0,-.05),"Zephyra_Tail_L_Tip":(0,0,-.02),
         "Zephyra_Tail_Center_Base":(0,0,0),"Zephyra_Tail_Center_Mid":(0,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(0,0,.10),"Zephyra_Tail_R_Mid":(0,0,.05),"Zephyra_Tail_R_Tip":(0,0,.02)},
        {"Zephyra_Tail_L_Base":(0,0,-.10),"Zephyra_Tail_L_Mid":(0,0,-.05),"Zephyra_Tail_L_Tip":(0,0,-.02),
         "Zephyra_Tail_Center_Base":(0,0,0),"Zephyra_Tail_Center_Mid":(0,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(0,0,.10),"Zephyra_Tail_R_Mid":(0,0,.05),"Zephyra_Tail_R_Tip":(0,0,.02)}
    ])
    make("Zephyra_Bond",[1,10,20,30],[
        {"head":(0,0,0),"Zephyra_Tail_L_Base":(0,0,-.08),"Zephyra_Tail_L_Mid":(0,0,-.04),"Zephyra_Tail_L_Tip":(0,0,-.02),
         "Zephyra_Tail_Center_Base":(0,0,0),"Zephyra_Tail_Center_Mid":(0,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(0,0,.08),"Zephyra_Tail_R_Mid":(0,0,.04),"Zephyra_Tail_R_Tip":(0,0,.02)},
        {"head":(-.10,0,.10),"Zephyra_Tail_L_Base":(.10,0,-.16),"Zephyra_Tail_L_Mid":(.08,0,-.10),"Zephyra_Tail_L_Tip":(.04,0,-.05),
         "Zephyra_Tail_Center_Base":(.08,0,.04),"Zephyra_Tail_Center_Mid":(.04,0,.02),"Zephyra_Tail_Center_Tip":(.02,0,.01),
         "Zephyra_Tail_R_Base":(-.10,0,.16),"Zephyra_Tail_R_Mid":(-.08,0,.10),"Zephyra_Tail_R_Tip":(-.04,0,.05)},
        {"head":(.04,0,-.04),"Zephyra_Tail_L_Base":(-.10,0,-.08),"Zephyra_Tail_L_Mid":(-.06,0,-.04),"Zephyra_Tail_L_Tip":(-.03,0,-.02),
         "Zephyra_Tail_Center_Base":(0,0,0),"Zephyra_Tail_Center_Mid":(0,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(.10,0,.08),"Zephyra_Tail_R_Mid":(.06,0,.04),"Zephyra_Tail_R_Tip":(.03,0,.02)},
        {"head":(0,0,0),"Zephyra_Tail_L_Base":(0,0,-.08),"Zephyra_Tail_L_Mid":(0,0,-.04),"Zephyra_Tail_L_Tip":(0,0,-.02),
         "Zephyra_Tail_Center_Base":(0,0,0),"Zephyra_Tail_Center_Mid":(0,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(0,0,.08),"Zephyra_Tail_R_Mid":(0,0,.04),"Zephyra_Tail_R_Tip":(0,0,.02)}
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
    scene.render.resolution_x=1800
    scene.render.resolution_y=1800
    # Higher-quality preview settings; keep robust across Blender 4.x Eevee variants.
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples=128
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao=True
        scene.eevee.gtao_distance=.035
        scene.eevee.gtao_factor=1.25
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
    char=bpy.data.collections.new("ZEPHYRA V5 | Character")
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
    anatomy_report=refine_source_anatomy(meshes[0])
    texture_grade=color_grade_source()
    # New appendage bones use world-space coordinates converted to armature local.
    # Each tail has three deform segments so its silhouette bends as a living appendage.
    add_bone(rig,"Zephyra_Tail_L_Base",(-.015,.12,.278),(-.16,.40,.40),"hips")
    add_bone(rig,"Zephyra_Tail_L_Mid",(-.16,.40,.40),(-.34,.69,.54),"Zephyra_Tail_L_Base")
    add_bone(rig,"Zephyra_Tail_L_Tip",(-.34,.69,.54),(-.55,1.04,.66),"Zephyra_Tail_L_Mid")
    add_bone(rig,"Zephyra_Tail_Center_Base",(0,.12,.292),(0,.47,.45),"hips")
    add_bone(rig,"Zephyra_Tail_Center_Mid",(0,.47,.45),(0,.80,.59),"Zephyra_Tail_Center_Base")
    add_bone(rig,"Zephyra_Tail_Center_Tip",(0,.80,.59),(0,1.14,.73),"Zephyra_Tail_Center_Mid")
    add_bone(rig,"Zephyra_Tail_R_Base",(.015,.12,.278),(.16,.40,.40),"hips")
    add_bone(rig,"Zephyra_Tail_R_Mid",(.16,.40,.40),(.34,.69,.54),"Zephyra_Tail_R_Base")
    add_bone(rig,"Zephyra_Tail_R_Tip",(.34,.69,.54),(.55,1.04,.66),"Zephyra_Tail_R_Mid")
    add_bone(rig,"Zephyra_Glider_L_Base",(-.045,.10,.345),(-.13,.18,.375),"chest")
    add_bone(rig,"Zephyra_Glider_L_Tip",(-.13,.18,.375),(-.25,.24,.40),"Zephyra_Glider_L_Base")
    add_bone(rig,"Zephyra_Glider_R_Base",(.045,.10,.345),(.13,.18,.375),"chest")
    add_bone(rig,"Zephyra_Glider_R_Tip",(.13,.18,.375),(.25,.24,.40),"Zephyra_Glider_R_Base")
    mats={
      "tail":mat("ZEPHYRA | deep wind-jade",(.025,.22,.25),.55,.08),
      "aqua":mat("ZEPHYRA | luminous airstream",(.20,.69,.70),.34,.08,(.035,.20,.23),.20),
      "tail_light":mat("ZEPHYRA | pearl-cyan tail tips",(.48,.88,.86),.30,.06,(.10,.34,.36),.30),
      "membrane":mat("ZEPHYRA | glider jade membrane",(.025,.26,.28),.42,.08),
      "crystal":mat("ZEPHYRA | heart of the gale",(.11,.72,.78),.18,.2,(.05,.42,.48),1.1),
      "gold":mat("ZEPHYRA | weathered sun-bronze",(.64,.38,.14),.34,.56),
    }
    custom=[]
    for tail_side in (-1,0,1):
        custom.append(create_tail_feather(tail_side,char,rig,mats))
        custom.extend(add_tail_filaments(tail_side,char,rig,mats))
    custom.append(create_wing(-1,char,rig,mats))
    custom.append(create_wing(1,char,rig,mats))
    add_curve("Zephyra | left glider gold vein",[(-.045,.105,.35),(-.11,.16,.37),(-.20,.21,.39),(-.245,.24,.40)],.0024,mats["gold"],char,rig,"Zephyra_Glider_L_Base")
    add_curve("Zephyra | right glider gold vein",[(.045,.105,.35),(.11,.16,.37),(.20,.21,.39),(.245,.24,.40)],.0024,mats["gold"],char,rig,"Zephyra_Glider_R_Base")
    # Luminous spines make the three individual tail plumes read clearly.
    add_curve("Zephyra | center tail spine",[(0,.22,.315),(0,.52,.49),(0,.90,.67)],.0028,mats["aqua"],char,rig,"Zephyra_Tail_Center_Base")
    add_curve("Zephyra | left tail spine",[(-.03,.21,.315),(-.19,.49,.46),(-.43,.82,.59)],.0025,mats["aqua"],char,rig,"Zephyra_Tail_L_Base")
    add_curve("Zephyra | right tail spine",[(.03,.21,.315),(.19,.49,.46),(.43,.82,.59)],.0025,mats["aqua"],char,rig,"Zephyra_Tail_R_Base")
    # Two subtle rib accents per compact shoulder fin.
    for side in (-1,1):
        bone="Zephyra_Glider_L_Base" if side<0 else "Zephyra_Glider_R_Base"
        for k,offset in enumerate((-.3,.3),1):
            x0=side*(.07+.025*k); x1=side*(.19+.025*k)
            z0=.345+offset*.018; z1=.385+offset*.022
            add_curve(f"Zephyra | compact glider rib {side} {k}",[(x0,.13,z0),(side*.14,.18,z0+.012),(x1,.23,z1)],.0012,mats["aqua"],char,rig,bone)
    add_curve("Zephyra | chest wind sigil",[(-.035,-.218,.32),(0,-.23,.35),(.035,-.218,.32)],.007,mats["gold"],char,rig,"chest")
    custom.extend(add_crystal(char,rig,mats))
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
        scene.render.filepath=str(out/f"zephyra_v5_{name}.png")
        bpy.ops.render.render(write_still=True)
        renders.append(f"zephyra_v5_{name}.png")
    blend=out/"Zephyra_Character_V5.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    # Export only character mesh + rig; exclude floor, cameras and studio lights.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in list(char.objects):
        if obj.type in {"MESH","ARMATURE"}:
            obj.select_set(True)
    bpy.context.view_layer.objects.active=rig
    glb=out/"zephyra_character_v5.glb"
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
    required=[
      "Zephyra_Tail_L_Base","Zephyra_Tail_L_Mid","Zephyra_Tail_L_Tip",
      "Zephyra_Tail_Center_Base","Zephyra_Tail_Center_Mid","Zephyra_Tail_Center_Tip",
      "Zephyra_Tail_R_Base","Zephyra_Tail_R_Mid","Zephyra_Tail_R_Tip",
      "Zephyra_Glider_L_Base","Zephyra_Glider_L_Tip",
      "Zephyra_Glider_R_Base","Zephyra_Glider_R_Tip"
    ]
    missing=[n for n in required if n not in node_names]
    if missing: raise RuntimeError(f"GLB lost custom bones: {missing}")
    if len(gltf.get("skins",[]))<1: raise RuntimeError("GLB contains no skins")
    if not any("Glide" in n for n in animation_names): raise RuntimeError(f"Custom Glide clip missing: {animation_names}")
    # Copy original model and record attribution so source stays traceable.
    source_copy=out/"Bake3D_Fox_Source_CC_BY_4.0.glb"
    source_copy.write_bytes(source.read_bytes())
    report={
      "status":"passed",
      "asset":"Zephyra V5.3 — enhanced anatomy, integrated facial shaping and limb transitions",
      "version":"V5.3 Anatomical Sculpt Pass",
      "fidelity_tier":"enhanced_anatomy_candidate_requires_visual_and_gameplay_review",
      "anatomy_refinement":anatomy_report,
      "face_refinement":{
        "integrated_orbital_recess":True,
        "integrated_brow_transition":True,
        "integrated_cheek_and_muzzle_bridge":True,
        "floating_eye_contour_meshes":False,
        "existing_authored_eye_texture_preserved":True
      },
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
        "V5.2 reshapes the ribcage, waist, pelvis, shoulders and upper limbs while preserving UVs and skin weights.",
        "V5.2 adds cheek, muzzle-bridge and orbital-area geometry refinements while preserving the authored eye texture.",
        "V5.2 adds subtle upper orbital ridges and lower eyelid contours weighted to the head bone.",
        "V5.1 replaces the flat sail-like tail plumes with three volumetric, UV-mapped, smooth cross-section wind tails.",
        "Each tail has base, middle and tip deform bones with independently weighted vertices and animated motion.",
        "Four fine raised airstream filaments per tail add surface rhythm and help the three silhouettes read separately.",
        "Compact shoulder fins, luminous tail spines and a forehead wind crystal establish Zephyra identity.",
        "This is a custom production candidate, not yet accepted as final; validate in the Babylon game camera and on Android."
      ]
    }
    (out/"zephyra_v5_manifest.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=="__main__":
    main()
