#!/usr/bin/env python3
"""Zephyra V7 — final HD acceptance candidate.

Combines the V5.4 articulated wind-feather wings and three tails, V5.5 fur maps
and signature accessories, and V6 mesh/UV/PBR surface systems. Preserves the
licensed skinned Bake3D fox source, UVs and animation rig.
"""
from __future__ import annotations
import argparse, json, math, sys, hashlib
import numpy as np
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
    # Keep the authored colour as explicit metadata: Blender's viewport
    # diffuse_color can be overwritten by imported node graphs and is not a
    # reliable source when recovering a blank linked texture.
    m["wildhaven_authored_base_color"]=[float(channel) for channel in color]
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
    """Create a distinct, rounded fox plume with a softly tapered silhouette."""
    rows=56
    around=28
    verts=[]
    weights_base=[]
    weights_mid=[]
    weights_tip=[]
    if side==0:
        base_name="Zephyra_Tail_Center_Base"; mid_name="Zephyra_Tail_Center_Mid"; tip_name="Zephyra_Tail_Center_Tip"; label="Center"
        max_width,max_depth=.078,.060
    elif side<0:
        base_name="Zephyra_Tail_L_Base"; mid_name="Zephyra_Tail_L_Mid"; tip_name="Zephyra_Tail_L_Tip"; label="Left"
        max_width,max_depth=.064,.050
    else:
        base_name="Zephyra_Tail_R_Base"; mid_name="Zephyra_Tail_R_Mid"; tip_name="Zephyra_Tail_R_Tip"; label="Right"
        max_width,max_depth=.064,.050

    def center(t):
        wave=math.sin(math.pi*t)
        if side==0:
            return Vector((0.0,.105+.72*t,.292+.265*t+.035*wave))
        return Vector((side*(.035+.31*(t**1.15)),.105+.68*t,.292+.245*t+.040*wave))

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
        wave=max(0.0,math.sin(math.pi*t))**.70
        c=center(t)
        side_axis,up_axis=frame_at(t)
        width=.006+max_width*wave*(1.0-.12*t)
        depth=.006+max_depth*wave*(1.0-.10*t)
        if t<.40:
            k=max(0.0,min(1.0,t/.40)); k=k*k*(3-2*k)
            wb,wm,wt=1-k,k,0.0
        elif t<.72:
            k=max(0.0,min(1.0,(t-.40)/.32)); k=k*k*(3-2*k)
            wb,wm,wt=0.0,1-k,k
        else:
            wb,wm,wt=0.0,0.0,1.0
        for j in range(around):
            angle=2*math.pi*j/around
            p=c+side_axis*(math.cos(angle)*width)+up_axis*(math.sin(angle)*depth)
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
            face_mats.append(0 if t<.60 else (1 if t<.88 else 2))
    faces.append(tuple(range(around-1,-1,-1))); face_mats.append(0)
    last=rows*around
    faces.append(tuple(last+j for j in range(around))); face_mats.append(2)

    obj=create_mesh_object("Zephyra | "+label+" rounded gale-tail",verts,faces,
        [mats["tail"],mats["aqua"],mats["tail_light"]],collection,
        {base_name:weights_base,mid_name:weights_mid,tip_name:weights_tip},rig,face_mats)
    uv=obj.data.uv_layers.new(name="ZephyraTail_UV")
    for loop in obj.data.loops:
        vi=loop.vertex_index
        row=vi//around
        col=vi%around
        uv.data[loop.index].uv=(col/around,row/rows)
    sub=obj.modifiers.new("Tail silhouette smoothing","SUBSURF")
    sub.levels=1; sub.render_levels=2
    for poly in obj.data.polygons:
        poly.use_smooth=True
    obj["wildhaven_tail_role"]=label
    obj["wildhaven_tail_rig"]="base-mid-tip"
    obj["wildhaven_tail_style"]="rounded fox plume, not a flat sail"
    return obj

def add_tail_filaments(side, collection, rig, mats):
    """Two restrained inlaid airstream lines follow each tail's organic volume."""
    if side==0:
        label="Center"; base_name="Zephyra_Tail_Center_Base"
    elif side<0:
        label="Left"; base_name="Zephyra_Tail_L_Base"
    else:
        label="Right"; base_name="Zephyra_Tail_R_Base"
    def center(t):
        wave=math.sin(math.pi*t)
        if side==0: return Vector((0.0,.105+.72*t,.292+.265*t+.035*wave))
        return Vector((side*(.035+.31*(t**1.15)),.105+.68*t,.292+.245*t+.040*wave))
    result=[]
    for lane in (-.38,.38):
        pts=[]
        for t in (.18,.34,.52,.70,.86):
            tangent=(center(min(1,t+.004))-center(max(0,t-.004))).normalized()
            side_axis=tangent.cross(Vector((0,0,1))).normalized()
            if side_axis.length<1e-6: side_axis=Vector((1,0,0))
            up_axis=side_axis.cross(tangent).normalized()
            if up_axis.z<0: side_axis.negate(); up_axis.negate()
            wave=max(0.0,math.sin(math.pi*t))**.70
            width=(.006+(.078 if side==0 else .064)*wave)
            depth=(.006+(.060 if side==0 else .050)*wave)
            p=center(t)+side_axis*(lane*width)+up_axis*(depth*math.sqrt(1-lane*lane)*.92)
            pts.append(tuple(p))
        result.append(add_curve("Zephyra | "+label+" windline "+str(lane),pts,.0013,mats["tail_light"],collection,rig,base_name))
    return result

def create_wing(side, collection, rig, mats):
    """Build a broad, articulated fan wing with separate volumetric wind-feathers."""
    prefix="L" if side<0 else "R"
    base_name="Zephyra_Glider_"+prefix+"_Base"
    mid_name="Zephyra_Glider_"+prefix+"_Mid"
    tip_name="Zephyra_Glider_"+prefix+"_Tip"
    verts=[]
    faces=[]
    face_mats=[]
    weights_base=[]
    weights_mid=[]
    weights_tip=[]

    def span_weights(u):
        if u<.43:
            k=max(0.0,min(1.0,u/.43)); k=k*k*(3-2*k)
            return 1-k,k,0.0
        if u<.78:
            k=max(0.0,min(1.0,(u-.43)/.35)); k=k*k*(3-2*k)
            return 0.0,1-k,k
        return 0.0,0.0,1.0

    def add_weighted_vertex(co,u):
        idx=len(verts)
        verts.append(tuple(co))
        wb,wm,wt=span_weights(max(0.0,min(1.0,u)))
        if wb>0: weights_base.append((idx,wb))
        if wm>0: weights_mid.append((idx,wm))
        if wt>0: weights_tip.append((idx,wt))
        return idx

    # Smooth aerodynamic membrane: a curved leading edge and a broad trailing edge.
    span_steps,chord_steps=26,14
    membrane_start=len(verts)
    for i in range(span_steps+1):
        u=i/span_steps
        x=side*(.055+.62*u)
        lead_y=-.055+.16*u
        lead_z=.405+.315*u
        chord=.025+.205*(max(0.0,math.sin(math.pi*u))**.82)
        for j in range(chord_steps+1):
            v=j/chord_steps
            y=lead_y+chord*v
            z=lead_z+.030*math.sin(math.pi*u)*math.sin(math.pi*v)+.018*v
            add_weighted_vertex((x,y,z),u)
    for i in range(span_steps):
        for j in range(chord_steps):
            a=membrane_start+i*(chord_steps+1)+j
            b=a+1
            c=a+(chord_steps+1)+1
            d=a+(chord_steps+1)
            faces.append((a,b,c,d))
            face_mats.append(0 if j<4 else (1 if j<10 else 2))

    def add_feather(start,end,width,root_u,tip_u,material_bias=0):
        direction=(end-start).normalized()
        width_axis=direction.cross(Vector((0,0,1))).normalized()
        if width_axis.length<1e-6:
            width_axis=Vector((0,1,0))
        depth_axis=direction.cross(width_axis).normalized()
        rows,around=12,8
        first=len(verts)
        for i in range(rows+1):
            t=i/rows
            center=start.lerp(end,t)+Vector((0,.018*math.sin(math.pi*t),.012*math.sin(math.pi*t)))
            profile=.0045+width*(math.sin(math.pi*t)**.78)*(1.0-.12*t)
            depth=profile*.17
            u=root_u+(tip_u-root_u)*t
            for j in range(around):
                angle=2*math.pi*j/around
                co=center+width_axis*(math.cos(angle)*profile)+depth_axis*(math.sin(angle)*depth)
                add_weighted_vertex(co,u)
        for i in range(rows):
            t=(i+.5)/rows
            mat_id=0 if t<.20 else (1 if t<.72 else 2)
            if material_bias:
                mat_id=min(2,mat_id+material_bias)
            for j in range(around):
                a=first+i*around+j
                b=first+i*around+(j+1)%around
                c=first+(i+1)*around+(j+1)%around
                d=first+(i+1)*around+j
                faces.append((a,b,c,d))
                face_mats.append(mat_id)

    # Primary flight feathers: fan outward and back, giving a strong readable wing tip.
    for i in range(10):
        t=i/9
        root_u=.22+.067*i
        tip_u=min(.99,root_u+.11+.045*t)
        root_x=side*(.055+.62*root_u)
        root_y=-.055+.16*root_u+.025
        root_z=.405+.315*root_u
        tip_x=side*(.055+.62*tip_u+.045)
        tip_y=.18+.17*t
        tip_z=.405+.315*tip_u+.085+.055*t
        add_feather(Vector((root_x,root_y,root_z)),
                    Vector((tip_x,tip_y,tip_z)),
                    .027+.009*math.sin(math.pi*t),root_u,tip_u,0)

    # Secondary feathers fill the inner span and blend the wing root into the membrane.
    for i in range(8):
        t=i/7
        root_u=.08+.093*i
        tip_u=min(.94,root_u+.095)
        root_x=side*(.055+.62*root_u)
        root_y=-.055+.16*root_u+.115
        root_z=.405+.315*root_u+.012
        tip_x=side*(.055+.62*tip_u+.018)
        tip_y=root_y+.145+.025*t
        tip_z=root_z+.025+.035*t
        add_feather(Vector((root_x,root_y,root_z)),
                    Vector((tip_x,tip_y,tip_z)),
                    .022+.005*math.sin(math.pi*t),root_u,tip_u,1)

    obj=create_mesh_object("Zephyra | "+("Left" if side<0 else "Right")+" layered wind-feather wing",
        verts,faces,[mats["wing_base"],mats["wing_aqua"],mats["wing_tip"]],collection,
        {base_name:weights_base,mid_name:weights_mid,tip_name:weights_tip},rig,face_mats)
    for poly in obj.data.polygons:
        poly.use_smooth=True
    obj["wildhaven_wing_style"]="layered aerodynamic wind-feathers"
    obj["wildhaven_feather_count"]=18
    obj["wildhaven_wing_rig"]="base-mid-tip"
    obj["wildhaven_wing_side"]="left" if side<0 else "right"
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
    """A faceted Heart of the Gale gemstone with a bezel, prongs and two side shards."""
    verts=[]
    faces=[]
    material_ids=[]
    weights={"head":[]}
    center=Vector((0,-.258,.523))

    def add_gem(c,scale,primary=True):
        rings=[
            (-.82,.22,.25),
            (-.48,.72,.68),
            (-.06,1.00,.86),
            (.47,.74,.70),
            (.82,.12,.18)
        ]
        seg=8
        first=len(verts)
        bottom=len(verts)
        verts.append(tuple(c+Vector((0,0,-scale[2]*.98))))
        for zf,rx,ry in rings:
            for j in range(seg):
                a=2*math.pi*j/seg
                p=c+Vector((math.cos(a)*scale[0]*rx,math.sin(a)*scale[1]*ry,scale[2]*zf))
                verts.append(tuple(p))
        top=len(verts)
        verts.append(tuple(c+Vector((0,0,scale[2]*.98))))
        for j in range(seg):
            faces.append((bottom,first+1+(j+1)%seg,first+1+j))
            material_ids.append(2 if j%3==0 else 0)
        for ring in range(len(rings)-1):
            a0=first+1+ring*seg
            b0=first+1+(ring+1)*seg
            for j in range(seg):
                a=a0+j; b=a0+(j+1)%seg
                c1=b0+(j+1)%seg; d=b0+j
                # Split each girdle quad into gemstone facets with alternating cool values.
                faces.append((a,b,d)); material_ids.append(1 if (j+ring)%3==0 else 0)
                faces.append((b,c1,d)); material_ids.append(2 if (j+ring)%4==0 else 0)
        last=first+1+(len(rings)-1)*seg
        for j in range(seg):
            faces.append((last+j,last+(j+1)%seg,top))
            material_ids.append(1 if j%2==0 else 0)
        for idx in range(bottom,top+1):
            weights["head"].append((idx,1.0))

    add_gem(center,(.024,.014,.044),True)
    add_gem(center+Vector((-.034,-.002,.004)),(.008,.006,.016),False)
    add_gem(center+Vector((.034,-.002,.004)),(.008,.006,.016),False)
    gem=create_mesh_object("Zephyra | Heart of the Gale faceted crystal",verts,faces,
        [mats["crystal"],mats["crystal_light"],mats["crystal_dark"]],
        collection,weights,rig,material_ids)
    for poly in gem.data.polygons:
        poly.use_smooth=False
    gem["wildhaven_detail"]="faceted triple crystal, head weighted"

    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.mesh.primitive_torus_add(major_radius=.030,minor_radius=.0035,
        major_segments=40,minor_segments=10,location=(0,-.251,.513),
        rotation=(math.radians(90),0,0))
    bezel=bpy.context.object
    bezel.name="Zephyra | crystal gold bezel"
    bezel.data.materials.append(mats["gold"])
    target_collection_ptr=collection.as_pointer()
    for c in list(bezel.users_collection):
        if c.as_pointer()!=target_collection_ptr:
            c.objects.unlink(bezel)
    # primitive_torus_add uses the active layer collection. It normally already
    # belongs to the character collection, so only link if it truly has no link.
    if not any(c.as_pointer()==target_collection_ptr for c in bezel.users_collection):
        collection.objects.link(bezel)
    vg=bezel.vertex_groups.new(name="head")
    vg.add(list(range(len(bezel.data.vertices))),1,"REPLACE")
    mod=bezel.modifiers.new("Zephyra | head follow","ARMATURE"); mod.object=rig
    for poly in bezel.data.polygons: poly.use_smooth=True

    # Four small gold claws catch the crystal without looking like a bulky setting.
    prong_points=[
        [(-.022,-.255,.495),(-.019,-.260,.505),(-.014,-.260,.512)],
        [(.022,-.255,.495),(.019,-.260,.505),(.014,-.260,.512)],
        [(-.020,-.255,.540),(-.018,-.260,.535),(-.014,-.260,.532)],
        [(.020,-.255,.540),(.018,-.260,.535),(.014,-.260,.532)]
    ]
    prongs=[]
    for i,pts in enumerate(prong_points):
        prongs.append(add_curve("Zephyra | crystal prong "+str(i+1),pts,.0018,mats["gold"],collection,rig,"head"))
    return [gem,bezel,*prongs]


def gaussian3(x,y,z,cx,cy,cz,rx,ry,rz):
    """Elliptical falloff for non-destructive, localized anatomical sculpting."""
    return math.exp(-0.5*(((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2))

def smooth01(value):
    value=max(0.0,min(1.0,value))
    return value*value*(3.0-2.0*value)

def refine_source_anatomy(body_obj):
    """Refine Zephyra toward a believable athletic fox silhouette and integrated face."""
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

        # PRIMARY FOX MASSES: deep but athletic chest, tucked waist, rounded croup.
        chest=gaussian3(ox,oy,oz,0.0,-.135,.305,.130,.145,.160)
        haunch=gaussian3(ox,oy,oz,0.0,.105,.292,.132,.155,.155)
        waist=gaussian3(ox,oy,oz,0.0,-.012,.292,.102,.100,.105)
        neck_root=gaussian3(ox,oy,oz,0.0,-.205,.378,.090,.090,.130)
        torso_scale=1.0+.235*chest+.185*haunch-.145*waist+.045*neck_root
        x*=torso_scale
        z+=.013*chest+.010*haunch+.006*neck_root-.003*waist
        y-=.012*chest
        y+=.010*haunch

        # SCAPULA / SHOULDER CAPS blend into the rib cage rather than forming round balls.
        shoulder_l=gaussian3(ox,oy,oz,-.070,-.145,.215,.043,.078,.092)
        shoulder_r=gaussian3(ox,oy,oz,.070,-.145,.215,.043,.078,.092)
        shoulder=max(shoulder_l,shoulder_r)
        x+=.012*(shoulder_r-shoulder_l)
        z+=.0085*shoulder
        y-=.0035*shoulder

        # Upper forelimb muscle taper.
        fore_l=gaussian3(ox,oy,oz,-.071,-.150,.145,.034,.060,.075)
        fore_r=gaussian3(ox,oy,oz,.071,-.150,.145,.034,.060,.075)
        fore=max(fore_l,fore_r)
        x+=.0075*(fore_r-fore_l)
        z+=.0050*fore

        # PELVIS / GLUTEAL MASS and upper hindlimb transition.
        hip_l=gaussian3(ox,oy,oz,-.073,.125,.215,.046,.085,.100)
        hip_r=gaussian3(ox,oy,oz,.073,.125,.215,.046,.085,.100)
        hip=max(hip_l,hip_r)
        x+=.013*(hip_r-hip_l)
        z+=.0090*hip
        y+=.0030*hip

        thigh_l=gaussian3(ox,oy,oz,-.074,.145,.135,.036,.070,.080)
        thigh_r=gaussian3(ox,oy,oz,.074,.145,.135,.036,.070,.080)
        thigh=max(thigh_l,thigh_r)
        x+=.0075*(thigh_r-thigh_l)
        z+=.0045*thigh

        # Longer fox-like lower limbs: lift the upper part of each limb while keeping paws grounded.
        limb_l=gaussian3(ox,oy,oz,-.070,-.150,.145,.032,.095,.155)
        limb_r=gaussian3(ox,oy,oz,.070,-.150,.145,.032,.095,.155)
        hind_l=gaussian3(ox,oy,oz,-.074,.145,.140,.034,.105,.160)
        hind_r=gaussian3(ox,oy,oz,.074,.145,.140,.034,.105,.160)
        lower_mask=max(limb_l,limb_r,hind_l,hind_r)*smooth01((oz-.015)/.205)
        z+=.020*lower_mask
        x*=1.0-.045*lower_mask

        # Belly line stays tucked between the deep chest and croup.
        belly=gaussian3(ox,oy,oz,0.0,.005,.155,.100,.170,.070)
        z+=.009*belly

        # FACE: longer tapered muzzle, fuller cheek pads and sculpted eye sockets.
        cheek_l=gaussian3(ox,oy,oz,-.057,-.285,.452,.052,.072,.064)
        cheek_r=gaussian3(ox,oy,oz,.057,-.285,.452,.052,.072,.064)
        cheek=cheek_l+cheek_r
        x+=-.009*cheek_l+.009*cheek_r
        z+=.006*cheek

        muzzle=gaussian3(ox,oy,oz,0.0,-.345,.438,.060,.068,.075)
        y-=.024*muzzle
        x*=1.0-.075*muzzle
        z+=.003*muzzle

        orbit_l=gaussian3(ox,oy,oz,-.055,-.278,.512,.037,.044,.034)
        orbit_r=gaussian3(ox,oy,oz,.055,-.278,.512,.037,.044,.034)
        brow_l=gaussian3(ox,oy,oz,-.055,-.276,.548,.043,.040,.020)
        brow_r=gaussian3(ox,oy,oz,.055,-.276,.548,.043,.040,.020)
        orbit=orbit_l+orbit_r
        brow=brow_l+brow_r
        y+=.0060*orbit
        y-=.0045*brow
        z+=.0030*brow

        jaw=gaussian3(ox,oy,oz,0.0,-.325,.405,.075,.065,.035)
        z-=.0035*jaw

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
    if max_displacement<.002:
        raise RuntimeError("Anatomy deformation was unexpectedly negligible")
    return {
        "vertex_count":len(mesh.vertices),
        "max_displacement_mm":round(max_displacement*1000.0,2),
        "mean_displacement_mm":round(displacement_sum/max(1,len(original))*1000.0,3),
        "bbox_before_m":[round(v,5) for v in before_min+before_max],
        "bbox_after_m":[round(v,5) for v in after_min+after_max],
        "sculpt_profile":"V5.4_athletic_fox_anatomy_and_integrated_face",
        "areas":["athletic ribcage","fox waist taper","pelvis and croup","scapula shoulder transition",
                 "upper forelimb","longer tapered lower limbs","upper hindlimb","neck root",
                 "cheek pads","tapered muzzle bridge","orbital recess","brow transition","lower jaw"],
        "uvs_and_skin_weights_preserved":True
    }


def extract_source_albedo(source_glb, output_dir):
    """Extract the actual glTF baseColor image bytes and load them as a real Blender image."""
    import struct
    import tempfile
    raw=Path(source_glb).read_bytes()
    if raw[:4]!=b"glTF":
        raise RuntimeError("Bake3D source is not a GLB")
    json_length=struct.unpack_from("<I",raw,12)[0]
    doc=json.loads(raw[20:20+json_length].decode("utf-8").rstrip(" \x00\t\r\n"))
    bin_header=20+json_length
    if raw[bin_header+4:bin_header+8]!=b"BIN\x00":
        raise RuntimeError("Bake3D source GLB has no embedded BIN chunk")
    bin_length=struct.unpack_from("<I",raw,bin_header)[0]
    binary=raw[bin_header+8:bin_header+8+bin_length]
    texture_index=None
    for material in doc.get("materials",[]):
        pbr=material.get("pbrMetallicRoughness",{})
        if pbr.get("baseColorTexture"):
            texture_index=pbr["baseColorTexture"]["index"]
            break
    if texture_index is None:
        raise RuntimeError("Bake3D source has no baseColorTexture")
    source_index=doc["textures"][texture_index].get("source")
    if source_index is None:
        raise RuntimeError("Bake3D base colour texture has no image source")
    image_def=doc["images"][source_index]
    if "bufferView" not in image_def:
        raise RuntimeError("Bake3D base colour image is not embedded in the GLB")
    view=doc["bufferViews"][image_def["bufferView"]]
    begin=int(view.get("byteOffset",0))
    end=begin+int(view["byteLength"])
    image_bytes=binary[begin:end]
    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        image_extension=".png"
        source_format="image/png"
    elif image_bytes.startswith(b"\xff\xd8\xff"):
        image_extension=".jpg"
        source_format="image/jpeg"
    else:
        raise RuntimeError("Bake3D base colour image uses an unsupported embedded format: "+str(image_def.get("mimeType")))
    output_dir=Path(output_dir)
    output_dir.mkdir(parents=True,exist_ok=True)
    image_path=output_dir/("Bake3D_Source_BaseColor"+image_extension)
    image_path.write_bytes(image_bytes)
    image=bpy.data.images.load(str(image_path),check_existing=False)
    image.colorspace_settings.name="sRGB"
    image.reload()
    image.pack()
    pixels=np.empty(int(image.size[0])*int(image.size[1])*4,dtype=np.float32)
    image.pixels.foreach_get(pixels)
    rgba=pixels.reshape((int(image.size[1]),int(image.size[0]),4))
    rgb=rgba[:,:,:3]
    mean=rgb.mean(axis=(0,1))
    spread=float(rgb.std())
    if float(mean.mean())<.12 or spread<.06:
        raise RuntimeError(f"Recovered Bake3D albedo appears blank: mean={mean.tolist()} std={spread:.4f}")
    return image,{
        "image_name":image.name,
        "width":int(image.size[0]),
        "height":int(image.size[1]),
        "mean_rgb":[round(float(v),4) for v in mean],
        "pixel_std":round(spread,4),
        "recovered_from_glb_buffer_view":True,
        "source_mime_type":source_format
    }


def bind_source_albedo(body_obj, image):
    """Attach the recovered source albedo directly to the skinned fox Principled Base Color."""
    changed=[]
    for material in body_obj.data.materials:
        if material is None:
            continue
        material.use_nodes=True
        nodes=material.node_tree.nodes
        links=material.node_tree.links
        bs=nodes.get("Principled BSDF") or next(
            (node for node in nodes if node.bl_idname=="ShaderNodeBsdfPrincipled"),None)
        if bs is None:
            continue
        if material.name.lower() not in {"fox","material"}:
            continue
        for link in list(bs.inputs["Base Color"].links):
            links.remove(link)
        tex=next((node for node in nodes
                  if node.bl_idname=="ShaderNodeTexImage"
                  and node.name=="Wildhaven Authored Fox Albedo"),None)
        if tex is None:
            tex=nodes.new("ShaderNodeTexImage")
            tex.name="Wildhaven Authored Fox Albedo"
            tex.label="Recovered Bake3D 2K authored coat"
            tex.location=(-620,260)
        tex.image=image
        tex.image.colorspace_settings.name="sRGB"
        links.new(tex.outputs["Color"],bs.inputs["Base Color"])
        changed.append(material.name)
    if not changed:
        raise RuntimeError("No Bake3D fox Principled material accepted the recovered source albedo")
    return changed


def color_grade_source():
    """Keep the extracted source albedo directly connected; colour grading is baked into pixels."""
    checked=[]
    for material in bpy.data.materials:
        if material.name.lower() not in {"fox","material"} or not material.use_nodes:
            continue
        bs=material.node_tree.nodes.get("Principled BSDF")
        if bs is None:
            continue
        linked=next((link.from_node for link in bs.inputs["Base Color"].links
                     if link.from_node.bl_idname=="ShaderNodeTexImage"
                     and link.from_node.image is not None),None)
        if linked is None:
            raise RuntimeError("Authored fox Base Color is not directly image-backed")
        pixels=np.empty(int(linked.image.size[0])*int(linked.image.size[1])*4,dtype=np.float32)
        linked.image.pixels.foreach_get(pixels)
        if float(pixels[:].mean())<.10:
            raise RuntimeError("Authored fox source image is unexpectedly blank before fur baking")
        checked.append(material.name)
    return checked


def create_fur_material_maps(output_dir):
    """Bake subtle directional coat fibres into exportable albedo, normal and roughness images."""
    import numpy as np
    report={"status":"skipped","maps":[],"source_materials":[]}
    output_dir=Path(output_dir)
    for material in bpy.data.materials:
        if material.name.lower() not in {"fox","material"} or not material.use_nodes:
            continue
        nodes=material.node_tree.nodes
        links=material.node_tree.links
        bs=nodes.get("Principled BSDF")
        if not bs:
            continue
        source_node=next((link.from_node for link in list(bs.inputs["Base Color"].links)
                           if link.from_node.bl_idname=="ShaderNodeTexImage"
                           and link.from_node.image is not None),None)
        source_image=source_node.image if source_node is not None else None
        if source_node is None or source_image is None:
            continue
        source_image.reload()
        source_pixels_probe=np.empty(int(source_image.size[0])*int(source_image.size[1])*4,dtype=np.float32)
        source_image.pixels.foreach_get(source_pixels_probe)
        source_rgb_probe=source_pixels_probe.reshape((int(source_image.size[1]),int(source_image.size[0]),4))[:,:,:3]
        if float(source_rgb_probe.mean())<.10 or float(source_rgb_probe.std())<.05:
            raise RuntimeError(f"Source albedo pixels are blank for {material.name}: mean={float(source_rgb_probe.mean()):.4f}, std={float(source_rgb_probe.std()):.4f}")
        width,height=map(int,source_image.size)
        if width<32 or height<32:
            continue

        source_pixels=np.empty(width*height*4,dtype=np.float32)
        source_image.pixels.foreach_get(source_pixels)
        source_pixels=source_pixels.reshape((height,width,4))
        u=np.linspace(0.0,1.0,width,endpoint=False,dtype=np.float32)
        v=np.linspace(0.0,1.0,height,endpoint=False,dtype=np.float32)
        U,V=np.meshgrid(u,v)

        # Directional micro-strands: multiple irregular frequencies avoid a uniform barcode pattern.
        phase=2.0*math.pi*(V*212.0
            +.82*np.sin(2.0*math.pi*(U*11.0+.025*np.sin(V*2.0*math.pi*7.0)))
            +.19*np.sin(2.0*math.pi*(U*37.0+V*3.0)))
        fine=np.sin(phase)
        fine2=np.sin(phase*2.07+1.1*np.sin(U*2.0*math.pi*19.0))
        broad=np.sin(2.0*math.pi*(U*17.0+V*9.0))*np.sin(2.0*math.pi*(V*13.0))
        grain=np.clip(.72*fine+.22*fine2+.06*broad,-1.0,1.0)

        # Keep the authored coat colours; only add low-amplitude strand luminance and warmth.
        rgb=source_pixels[:,:,:3].copy()
        luminance=np.clip(rgb.mean(axis=2,keepdims=True),0.0,1.0)
        modulation=1.0+.017*grain+.004*broad
        warm=np.zeros_like(rgb)
        warm[:,:,0]=.0025*(1.0-luminance[:,:,0])
        warm[:,:,1]=.0006*(1.0-luminance[:,:,0])
        graded=np.clip(rgb*modulation[:,:,None]+warm,0.0,1.0)
        albedo_rgba=np.ones((height,width,4),dtype=np.float32)
        albedo_rgba[:,:,:3]=graded

        # A restrained tangent-space normal map makes the short fibres catch soft side light.
        height_field=.50+.020*fine+.006*fine2+.002*broad
        dy,dx=np.gradient(height_field)
        nx=-dx*10.0
        ny=-dy*10.0
        nz=np.ones_like(nx)
        norm=np.sqrt(nx*nx+ny*ny+nz*nz)
        normal_rgba=np.ones((height,width,4),dtype=np.float32)
        normal_rgba[:,:,0]=.5+.5*(nx/norm)
        normal_rgba[:,:,1]=.5+.5*(ny/norm)
        normal_rgba[:,:,2]=.5+.5*(nz/norm)

        rough_value=np.clip(.76+.045*grain+.018*broad,.68,.86)
        rough_rgba=np.ones((height,width,4),dtype=np.float32)
        rough_rgba[:,:,:3]=rough_value[:,:,None]

        def image_from_rgba(name,array,color_space,filename):
            # Write a standards-compliant RGBA PNG directly; Blender's headless
            # generated-image save path produced black files on the CI runner.
            import struct
            import zlib
            array=np.ascontiguousarray(array,dtype=np.float32)
            if array.shape!=(height,width,4):
                raise RuntimeError(f"Expected RGBA texture data for {filename}, got {array.shape}")
            if not np.isfinite(array).all():
                raise RuntimeError("Texture array contains non-finite values: "+filename)
            input_rgb=np.clip(array[:,:,:3],0.0,1.0)
            input_mean=float(input_rgb.mean())
            input_std=float(input_rgb.std())
            if float(input_rgb.max())<.02 or input_std<.0002:
                raise RuntimeError(f"Texture array is blank before PNG write: {filename}, mean={input_mean:.4f}, std={input_std:.4f}")

            rgba8=np.rint(np.clip(array,0.0,1.0)*255.0).astype(np.uint8)
            def png_chunk(kind,payload):
                return (struct.pack(">I",len(payload))+kind+payload+
                        struct.pack(">I",zlib.crc32(kind+payload)&0xffffffff))
            raw_rows=b"".join(b"\x00"+rgba8[row].tobytes() for row in range(height))
            png=(b"\x89PNG\r\n\x1a\n"+
                 png_chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,6,0,0,0))+
                 png_chunk(b"IDAT",zlib.compress(raw_rows,6))+
                 png_chunk(b"IEND",b""))
            png_path=output_dir/filename
            png_path.write_bytes(png)
            if not png_path.is_file() or png_path.stat().st_size<1024 or not png_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
                raise RuntimeError("Generated texture PNG is invalid: "+str(png_path))

            reloaded=bpy.data.images.load(str(png_path),check_existing=False)
            reloaded.name=name+" | FileBacked"
            reloaded.colorspace_settings.name=color_space
            pixels=np.empty(width*height*4,dtype=np.float32)
            reloaded.pixels.foreach_get(pixels)
            rgb=pixels.reshape((height,width,4))[:,:,:3]
            file_max=float(rgb.max())
            file_std=float(rgb.std())
            if file_max<.02 or file_std<.0002:
                raise RuntimeError(f"Generated texture PNG has blank pixels: {filename}, input_mean={input_mean:.4f}, input_std={input_std:.4f}, file_max={file_max:.4f}, file_std={file_std:.4f}")
            reloaded.pack()
            return reloaded

        albedo=image_from_rgba("ZEPHYRA | 2K fibre graded coat",albedo_rgba,"sRGB","zephyra_fur_albedo_2k.png")
        normal=image_from_rgba("ZEPHYRA | baked short-fibre normal",normal_rgba,"Non-Color","zephyra_fur_normal_2k.png")
        rough=image_from_rgba("ZEPHYRA | coat roughness variation",rough_rgba,"Non-Color","zephyra_fur_roughness_2k.png")
        source_node.image=albedo

        normal_tex=nodes.new("ShaderNodeTexImage")
        normal_tex.name="Zephyra Fur Normal 2K"
        normal_tex.label="Baked fur fibre normal | 2K"
        normal_tex.image=normal
        normal_tex.location=(source_node.location.x+240,source_node.location.y-260)
        normal_tex.image.colorspace_settings.name="Non-Color"
        normal_map=nodes.new("ShaderNodeNormalMap")
        normal_map.name="Zephyra Fur Normal Strength"
        normal_map.inputs["Strength"].default_value=.32
        normal_map.location=(source_node.location.x+470,source_node.location.y-260)
        links.new(normal_tex.outputs["Color"],normal_map.inputs["Color"])
        for link in list(bs.inputs["Normal"].links):
            links.remove(link)
        links.new(normal_map.outputs["Normal"],bs.inputs["Normal"])

        rough_tex=nodes.new("ShaderNodeTexImage")
        rough_tex.name="Zephyra Coat Roughness 2K"
        rough_tex.label="Baked coat roughness | 2K"
        rough_tex.image=rough
        rough_tex.location=(source_node.location.x+240,source_node.location.y-470)
        rough_tex.image.colorspace_settings.name="Non-Color"
        for link in list(bs.inputs["Roughness"].links):
            links.remove(link)
        links.new(rough_tex.outputs["Color"],bs.inputs["Roughness"])
        if "Sheen Weight" in bs.inputs:
            bs.inputs["Sheen Weight"].default_value=.22
        elif "Sheen" in bs.inputs:
            bs.inputs["Sheen"].default_value=.22
        if "Coat Weight" in bs.inputs:
            bs.inputs["Coat Weight"].default_value=.06
        report["status"]="passed"
        report["source_materials"].append(material.name)
        report["maps"].extend([
            {"file":"zephyra_fur_albedo_2k.png","width":width,"height":height,"purpose":"original albedo plus directional fur micro-strands"},
            {"file":"zephyra_fur_normal_2k.png","width":width,"height":height,"purpose":"baked tangent-space micro-fibre relief"},
            {"file":"zephyra_fur_roughness_2k.png","width":width,"height":height,"purpose":"soft coat roughness variation"}
        ])
    if report["status"]!="passed":
        raise RuntimeError("Could not find the authored Bake3D fox image material to generate fur maps")
    return report


def add_fur_clumps(body_obj,collection,rig,mats,seed=24017):
    """Scatter a light, skinned layer of short fur locks on cheek, ruff, shoulder, haunch and legs."""
    import random
    random.seed(seed)
    mesh=body_obj.data
    group_names={group.index:group.name for group in body_obj.vertex_groups}
    tri_cache=[]
    for poly in mesh.polygons:
        ids=list(poly.vertices)
        if len(ids)<3:
            continue
        a=mesh.vertices[ids[0]].co.copy()
        for j in range(1,len(ids)-1):
            id_trip=(ids[0],ids[j],ids[j+1])
            p0=mesh.vertices[id_trip[0]].co.copy()
            p1=mesh.vertices[id_trip[1]].co.copy()
            p2=mesh.vertices[id_trip[2]].co.copy()
            area=(p1-p0).cross(p2-p0).length*.5
            if area<1e-10:
                continue
            center=(p0+p1+p2)/3.0
            normal=poly.normal.copy()
            tri_cache.append((id_trip,p0,p1,p2,center,normal,area))

    regions=[
        {"name":"cheek","count":34,"mat":0,"length":(.012,.022),"width":(.0020,.0031),
         "flow":(0,.85,-.18),"test":lambda c:.025<abs(c.x)<.125 and -.40<c.y<-.24 and .37<c.z<.56},
        {"name":"chest_ruff","count":105,"mat":0,"length":(.020,.036),"width":(.0028,.0040),
         "flow":(0,.25,-1.0),"test":lambda c:abs(c.x)<.145 and -.29<c.y<-.07 and .17<c.z<.45},
        {"name":"shoulder","count":62,"mat":1,"length":(.015,.028),"width":(.0024,.0035),
         "flow":(0,.82,-.25),"test":lambda c:.045<abs(c.x)<.145 and -.24<c.y<-.035 and .12<c.z<.34},
        {"name":"haunch","count":58,"mat":1,"length":(.018,.032),"width":(.0025,.0037),
         "flow":(0,.88,-.12),"test":lambda c:.045<abs(c.x)<.145 and .035<c.y<.30 and .13<c.z<.38},
        {"name":"leg_fringe","count":38,"mat":2,"length":(.010,.020),"width":(.0018,.0028),
         "flow":(0,-.08,-1.0),"test":lambda c:.022<abs(c.x)<.13 and .015<c.z<.18 and -.28<c.y<.30}
    ]
    verts=[]
    faces=[]
    material_ids=[]
    weight_entries={}
    counts={}

    for region in regions:
        candidates=[item for item in tri_cache if region["test"](item[4])]
        if not candidates:
            counts[region["name"]]=0
            continue
        candidate_weights=[item[6] for item in candidates]
        made=0
        for _ in range(region["count"]):
            ids,p0,p1,p2,center,normal,area=random.choices(candidates,weights=candidate_weights,k=1)[0]
            r1=math.sqrt(random.random())
            r2=random.random()
            bary=(1.0-r1,r1*(1.0-r2),r1*r2)
            root=p0*bary[0]+p1*bary[1]+p2*bary[2]
            n=normal.normalized() if normal.length>1e-8 else Vector((0,0,1))
            flow=Vector(region["flow"])
            flow-=n*flow.dot(n)
            if flow.length<1e-7:
                flow=Vector((1,0,0))-n*n.x
            if flow.length<1e-7:
                flow=Vector((0,1,0))-n*n.y
            flow.normalize()
            width_axis=flow.cross(n).normalized()
            if width_axis.length<1e-7:
                continue
            length=random.uniform(*region["length"])
            width=random.uniform(*region["width"])
            root+=n*.0012
            mid=root+flow*(length*.52)+n*(length*.055)
            tip=root+flow*length+n*(length*.12)+Vector((0,0,-length*.06))
            rings=[(root,width),(mid,width*.55)]
            first=len(verts)
            for c,radius in rings:
                for j in range(4):
                    angle=math.pi*.5*j
                    p=c+width_axis*(math.cos(angle)*radius)+n*(math.sin(angle)*radius*.48)
                    verts.append(tuple(p))
            tip_idx=len(verts)
            verts.append(tuple(tip))
            base=first
            middle=first+4
            for j in range(4):
                faces.append((base+j,base+(j+1)%4,middle+(j+1)%4,middle+j))
                material_ids.append(region["mat"])
                faces.append((middle+j,middle+(j+1)%4,tip_idx))
                material_ids.append(region["mat"])

            # Transfer the source surface's four strongest vertex-group influences to each lock.
            influences={}
            for source_index,blend_weight in zip(ids,bary):
                source_vertex=mesh.vertices[source_index]
                for assignment in source_vertex.groups:
                    name=group_names.get(assignment.group)
                    if name and rig.data.bones.get(name):
                        influences[name]=influences.get(name,0.0)+assignment.weight*blend_weight
            strongest=sorted(influences.items(),key=lambda entry:entry[1],reverse=True)[:4]
            total=sum(value for _,value in strongest)
            if total<=1e-8:
                continue
            lock_vertex_indices=range(first,tip_idx+1)
            for name,value in strongest:
                normalized=value/total
                if normalized>.015:
                    target=weight_entries.setdefault(name,[])
                    target.extend((index,normalized) for index in lock_vertex_indices)
            made+=1
        counts[region["name"]]=made

    if not verts or not faces:
        raise RuntimeError("Fur clump generation produced no geometry")
    fur=create_mesh_object("Zephyra | skinned hero fur clumps",verts,faces,
        [mats["fur_cream"],mats["fur_ginger"],mats["fur_shadow"]],
        collection,weight_entries,rig,material_ids)
    for poly in fur.data.polygons:
        poly.use_smooth=True
    fur["wildhaven_fur_system"]="short layered skinned surface locks"
    fur["wildhaven_fur_lock_count"]=sum(counts.values())
    fur["wildhaven_fur_region_counts"]=json.dumps(counts)
    return fur,{"lock_count":sum(counts.values()),"region_counts":counts,
                "triangle_count":sum(len(item.data.polygons)*2 for item in [fur]),
                "skinned_to_source_bone_weights":True}


def add_inner_ears(collection,rig,mats):
    """Inset warm inner-ear panels aligned to the source ear bones."""
    verts=[]
    faces=[]
    material_ids=[]
    weights={"earL":[],"earR":[]}
    rows=7
    for side,bone_name in [(-1,"earL"),(1,"earR")]:
        bone=rig.data.bones.get(bone_name)
        if bone is None:
            raise RuntimeError("Missing source ear bone "+bone_name)
        root=rig.matrix_world @ bone.head_local
        tip=rig.matrix_world @ bone.tail_local
        axis=(tip-root)
        if axis.length<1e-6:
            raise RuntimeError("Ear bone has zero length: "+bone_name)
        axis.normalize()
        front=Vector((0,-1,0))
        front-=axis*front.dot(axis)
        if front.length<1e-6:
            front=Vector((0,0,1))-axis*axis.z
        front.normalize()
        width_axis=axis.cross(front).normalized()
        start=root.lerp(tip,.12)
        end=root.lerp(tip,.88)
        first=len(verts)
        for i in range(rows):
            t=i/(rows-1)
            center=start.lerp(end,t)+front*.005
            profile=(math.sin(math.pi*t)**.72)
            half_width=min(.018,axis.length*.20)*profile
            for k,across in enumerate((-1.0,0.0,1.0)):
                p=center+width_axis*(across*half_width)
                p+=front*(.0025 if k==1 else 0.0)
                verts.append(tuple(p))
                weights[bone_name].append((len(verts)-1,1.0))
        for i in range(rows-1):
            for k in range(2):
                a=first+i*3+k
                b=a+1
                c=a+4
                d=a+3
                faces.append((a,b,c,d))
                material_ids.append(0 if k==0 else 1)
    panels=create_mesh_object("Zephyra | warm inset inner ears",verts,faces,
        [mats["ear_inner"],mats["ear_highlight"]],collection,weights,rig,material_ids)
    panels["wildhaven_ear_detail"]="curved inset panels weighted to source ear bones"
    return [panels]


def add_paw_claws(collection,rig,mats):
    """Add three small curved horn claws to each source toe, each following its own toe bone."""
    import random
    verts=[]
    faces=[]
    material_ids=[]
    weights={name:[] for name in ("toeL0","toeR0","toeL1","toeR1")}
    claw_count=0
    for bone_name in list(weights):
        bone=rig.data.bones.get(bone_name)
        if bone is None:
            raise RuntimeError("Missing source toe bone "+bone_name)
        head=rig.matrix_world @ bone.head_local
        tail=rig.matrix_world @ bone.tail_local
        direction=tail-head
        if direction.length<1e-6:
            direction=Vector((0,-1,0))
        direction.normalize()
        side_axis=direction.cross(Vector((0,0,1))).normalized()
        if side_axis.length<1e-6:
            side_axis=Vector((1,0,0))
        normal=side_axis.cross(direction).normalized()
        for toe_offset in (-1,0,1):
            base=tail+side_axis*(toe_offset*.0038)+direction*.001
            length=random.uniform(.008,.012)
            radius=.0022
            mid=base+direction*(length*.55)+normal*(length*.10)
            tip=base+direction*length+normal*(length*.22)
            first=len(verts)
            for c,r in ((base,radius),(mid,radius*.58)):
                for j in range(5):
                    angle=2*math.pi*j/5
                    verts.append(tuple(c+side_axis*(math.cos(angle)*r)+normal*(math.sin(angle)*r*.68)))
            tip_idx=len(verts)
            verts.append(tuple(tip))
            for j in range(5):
                faces.append((first+j,first+(j+1)%5,first+5+(j+1)%5,first+5+j))
                material_ids.append(0)
                faces.append((first+5+j,first+5+(j+1)%5,tip_idx))
                material_ids.append(0)
            for vi in range(first,tip_idx+1):
                weights[bone_name].append((vi,1.0))
            claw_count+=1
    claws=create_mesh_object("Zephyra | twelve articulated paw claws",verts,faces,
        [mats["claw"]],collection,weights,rig,material_ids)
    for poly in claws.data.polygons: poly.use_smooth=True
    claws["wildhaven_detail"]="twelve short horn claws, three per paw"
    return claws,{"claw_count":claw_count,"source_toe_bones":list(weights)}


def cleanup_custom_meshes(objects,source_body):
    """Validate generated meshes and normals while leaving the source retopology and UVs untouched."""
    import bmesh
    report=[]
    for obj in objects:
        if obj is None or obj.type!="MESH" or obj==source_body:
            continue
        before_vertices=len(obj.data.vertices)
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        if bm.faces:
            bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-7)
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        wire_edges=[edge for edge in bm.edges if edge.is_wire]
        if wire_edges:
            bmesh.ops.delete(bm,geom=wire_edges,context="EDGES")
        wire_verts=[vertex for vertex in bm.verts if not vertex.link_edges]
        if wire_verts:
            bmesh.ops.delete(bm,geom=wire_verts,context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.validate(verbose=False,clean_customdata=False)
        obj.data.update()
        obj.data.calc_loop_triangles()
        for poly in obj.data.polygons:
            poly.use_smooth=True
        after_vertices=len(obj.data.vertices)
        if after_vertices==0 or len(obj.data.polygons)==0:
            raise RuntimeError("Generated mesh became empty during cleanup: "+obj.name)
        if obj.vertex_groups and not any(len(v.groups)>0 for v in obj.data.vertices):
            raise RuntimeError("Skin weights were lost during topology cleanup: "+obj.name)
        report.append({"name":obj.name,"vertices_before":before_vertices,
                       "vertices_after":after_vertices,"triangles":len(obj.data.loop_triangles),
                       "vertex_groups":len(obj.vertex_groups)})
    return report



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
    # Eight slim guard locks soften the transition between body and legs.
    for side in (-1,1):
        for index in range(4):
            y=-.205 + index*.105
            z=.155 + .012*(index%2)
            made.append(create_fur_tuft(
                f"Zephyra V7 | limb guard tuft {side} {index+1}",
                (side*.072,y,z),(side*.10,.36,-.92),(1,0,0),
                .006,.024,.003,
                mats["fur_light"] if index%2==0 else mats["fur_shadow"],
                collection,rig,"hips"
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
    """Create, disk-roundtrip, verify and pack an export-safe glTF image."""
    import tempfile
    pixels=np.ascontiguousarray(rgba,dtype=np.float32)
    if pixels.shape!=(height,width,4):
        raise ValueError(f"Invalid RGBA shape for {name}: {pixels.shape}")
    expected_mean=float(pixels[:,:,:3].mean())
    if not np.isfinite(pixels).all() or expected_mean<.0001:
        raise ValueError(f"Refusing to create blank/non-finite image {name}: mean={expected_mean:.6f}")

    image=bpy.data.images.new(name,width=width,height=height,alpha=True,float_buffer=False)
    image.colorspace_settings.name="Non-Color" if non_color else "sRGB"
    image.pixels.foreach_set(pixels.reshape(-1))
    image.update()
    safe="".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name)
    texture_dir=Path(tempfile.gettempdir())/"wildhaven_zephyra_v7_textures"
    texture_dir.mkdir(parents=True,exist_ok=True)
    filepath=texture_dir/(safe+".png")
    image.filepath_raw=str(filepath)
    image.file_format="PNG"
    image.save()

    # Use the PNG on disk as the authoritative image source. Blender 4.0 can
    # retain a stale generated-image buffer after Pack; reloading the saved PNG
    # avoids embedding a black packed placeholder.
    if not filepath.exists() or filepath.stat().st_size<128:
        raise RuntimeError(f"Generated texture was not saved: {filepath}")
    saved=bpy.data.images.load(str(filepath),check_existing=False)
    saved.name=name+"_DiskVerified"
    saved.colorspace_settings.name="Non-Color" if non_color else "sRGB"
    verify=np.empty(width*height*4,dtype=np.float32)
    saved.pixels.foreach_get(verify)
    verified=verify.reshape((height,width,4))[:,:,:3]
    verified_mean=float(verified.mean())
    verified_max=float(verified.max())
    if verified_mean<.0001 or verified_max<.001:
        raise RuntimeError(
            f"Saved PNG pixels are blank for {name}: expected={expected_mean:.4f}, "
            f"reloaded_mean={verified_mean:.4f}, reloaded_max={verified_max:.4f}, "
            f"path={filepath}"
        )
    saved.pack()
    packed=np.empty(width*height*4,dtype=np.float32)
    saved.pixels.foreach_get(packed)
    packed_rgb=packed.reshape((height,width,4))[:,:,:3]
    if float(packed_rgb.mean())<.0001 or float(packed_rgb.max())<.001:
        # Keep the disk-backed PNG as the source if packing produces a blank buffer.
        try:
            saved.unpack(method="USE_ORIGINAL")
        except Exception:
            pass
        saved.filepath=str(filepath)
        saved.filepath_raw=str(filepath)
        saved.packed_file=None
        post=np.empty(width*height*4,dtype=np.float32)
        saved.pixels.foreach_get(post)
        post_rgb=post.reshape((height,width,4))[:,:,:3]
        if float(post_rgb.mean())<.0001 or float(post_rgb.max())<.001:
            raise RuntimeError(f"Texture became blank after packing/unpacking: {name}")
    # The original generated datablock is no longer needed; consumers receive
    # the disk-verified image that is safe to embed into a GLB.
    try:
        bpy.data.images.remove(image,do_unlink=True)
    except Exception:
        pass
    return saved

def collect_exported_materials(character_collection):
    """Return only materials referenced by actual mesh faces in the exported character."""
    used={}
    for obj in character_collection.objects:
        if obj.type!="MESH":
            continue
        slots=obj.data.materials
        for polygon in obj.data.polygons:
            slot_index=polygon.material_index
            if 0<=slot_index<len(slots):
                material=slots[slot_index]
                if material is not None:
                    used[material.as_pointer()]=material
    return list(used.values())


def apply_complete_pbr_materials(character_collection):
    """Rebuild every face-used material as an ImageTexture -> Principled glTF PBR graph."""
    height=512
    width=512
    yy,xx=np.mgrid[0:height,0:width].astype(np.float32)

    def linked_image(bs,socket_name):
        pending=[link.from_node for link in list(bs.inputs[socket_name].links)]
        visited=set()
        while pending:
            node=pending.pop()
            if node.as_pointer() in visited:
                continue
            visited.add(node.as_pointer())
            if node.bl_idname=="ShaderNodeTexImage" and node.image is not None:
                return node.image
            for socket in node.inputs:
                pending.extend(link.from_node for link in list(socket.links))
        return None

    def copy_channel(image,channel,target_w,target_h):
        source_w,source_h=map(int,image.size)
        pixels=np.empty(source_w*source_h*4,dtype=np.float32)
        image.pixels.foreach_get(pixels)
        array=pixels.reshape((source_h,source_w,4))[:,:,channel]
        if (source_w,source_h)!=(target_w,target_h):
            yi=np.linspace(0,source_h-1,target_h).astype(np.int32)
            xi=np.linspace(0,source_w-1,target_w).astype(np.int32)
            array=array[np.ix_(yi,xi)]
        return array

    export_materials=collect_exported_materials(character_collection)
    if len(export_materials)<12:
        raise RuntimeError(f"Too few face-used character materials for HD export: {len(export_materials)}")

    # Generated V7 accessory/fur materials have semantic colours. Some imported
    # Blender datablocks may carry a stale black Principled/Image placeholder even
    # when the intended colour is known. Treat this explicit palette as the source
    # of truth and bake a fresh albedo for these named materials.
    semantic_palette={
        "ZEPHYRA | ivory ruff fur locks":(.90,.76,.60),
        "ZEPHYRA | copper guard fur locks":(.67,.25,.095),
        "ZEPHYRA | deep umber leg fur":(.19,.075,.038),
        "ZEPHYRA | warm inner ear":(.58,.20,.17),
        "ZEPHYRA | inner ear light":(.86,.51,.38),
        "ZEPHYRA | polished dark horn claws":(.075,.045,.033),
        "ZEPHYRA | deep wind-jade":(.025,.22,.25),
        "ZEPHYRA | luminous airstream":(.20,.69,.70),
        "ZEPHYRA | pearl-cyan tail tips":(.48,.88,.86),
        "ZEPHYRA | glider jade membrane":(.025,.26,.28),
        "ZEPHYRA | deep wind-feather":(.018,.17,.21),
        "ZEPHYRA | turquoise flight-feather":(.11,.52,.58),
        "ZEPHYRA | pearl-cyan feather tips":(.58,.86,.84),
        "ZEPHYRA | heart of the gale":(.11,.72,.78),
        "ZEPHYRA | crystal facet highlights":(.42,.91,.93),
        "ZEPHYRA | crystal deep facets":(.025,.24,.34),
        "ZEPHYRA | weathered sun-bronze":(.64,.38,.14),
        "ZEPHYRA | warm paw pads":(.25,.095,.055),
    }
    for material in export_materials:
        semantic=semantic_palette.get(material.name.split(".")[0])
        if semantic is not None:
            material["wildhaven_authored_base_color"]=[float(v) for v in semantic]
            material.diffuse_color=(*semantic,1.0)
            material.use_nodes=True
            semantic_bs=material.node_tree.nodes.get("Principled BSDF")
            if semantic_bs is None:
                semantic_bs=next((node for node in material.node_tree.nodes
                                  if node.bl_idname=="ShaderNodeBsdfPrincipled"),None)
            if semantic_bs is not None:
                # Existing blank image is discarded below; set an honest fallback too.
                semantic_bs.inputs["Base Color"].default_value=(*semantic,1.0)

    for material_index,material in enumerate(export_materials):
        material.use_nodes=True
        tree=material.node_tree
        old_nodes=tree.nodes
        old_links=tree.links
        old_bs=old_nodes.get("Principled BSDF")
        if old_bs is None:
            old_bs=next((node for node in old_nodes if node.bl_idname=="ShaderNodeBsdfPrincipled"),None)

        # Preserve the authored fox coat albedo and fur normal where they are
        # explicitly connected. Never accidentally re-use a normal/roughness
        # image as base colour merely because it is the first image node.
        base_image=linked_image(old_bs,"Base Color") if old_bs else None
        normal_image=linked_image(old_bs,"Normal") if old_bs else None
        # This semantic eye-glint material is deliberately a solid amber accent.
        # Ignore any imported blank placeholder image and rebuild its albedo deterministically.
        is_amber_eye_material=material.name.startswith("ZEPHYRA | amber eye glints")
        semantic_key=material.name.split(".")[0]
        if semantic_key in semantic_palette:
            # Always rebuild this semantic accent from its authored palette,
            # rather than inheriting stale/empty linked images from an import.
            base_image=None
            diffuse=np.asarray(semantic_palette[semantic_key],dtype=np.float32)
        if is_amber_eye_material:
            diffuse=np.asarray((.94,.48,.12),dtype=np.float32)
            base_image=None
            if old_bs is not None:
                old_bs.inputs["Base Color"].default_value=(.94,.48,.12,1.0)
        normal_strength=.42
        if old_bs:
            for link in list(old_bs.inputs["Normal"].links):
                if link.from_node.bl_idname=="ShaderNodeNormalMap":
                    normal_strength=float(link.from_node.inputs["Strength"].default_value)
                    break
        rough_image=linked_image(old_bs,"Roughness") if old_bs else None

        diffuse=np.asarray(
            material.get("wildhaven_authored_base_color",material.diffuse_color[:3]),
            dtype=np.float32
        )
        roughness=.48
        metallic=.08
        saved_defaults={}
        if old_bs:
            for socket in old_bs.inputs:
                if socket.name in {"Base Color","Roughness","Metallic","Normal"} or socket.is_linked:
                    continue
                try:
                    value=socket.default_value
                    if hasattr(value,"__len__"):
                        value=tuple(float(v) for v in value)
                    elif isinstance(value,(int,float)):
                        value=float(value)
                    else:
                        continue
                    saved_defaults[socket.name]=value
                except (AttributeError,TypeError,ValueError):
                    pass
            if not old_bs.inputs["Roughness"].is_linked:
                roughness=float(old_bs.inputs["Roughness"].default_value)
            if not old_bs.inputs["Metallic"].is_linked:
                metallic=float(old_bs.inputs["Metallic"].default_value)
            if not old_bs.inputs["Base Color"].is_linked:
                try: diffuse=np.asarray(old_bs.inputs["Base Color"].default_value[:3],dtype=np.float32)
                except Exception: pass

        # The authored colour metadata is the source of truth for generated
        # Zephyra materials. Imported duplicate nodes can retain black/default
        # Principled values, so apply this AFTER reading the old node defaults.
        authored_color=material.get("wildhaven_authored_base_color")
        if authored_color is not None:
            try:
                authored_array=np.asarray(authored_color,dtype=np.float32)[:3]
                if authored_array.size==3 and float(authored_array.mean())>=.02:
                    diffuse=authored_array
            except (TypeError,ValueError):
                pass

        # Apply semantic colours LAST. Some imported datablocks carry an explicit
        # but invalid [0,0,0] metadata value; that stale metadata must not override
        # the known ivory/copper/teal palette for generated Zephyra detail materials.
        if semantic_key in semantic_palette:
            diffuse=np.asarray(semantic_palette[semantic_key],dtype=np.float32)
            base_image=None

        seed=material_index+1
        pattern=(np.sin((xx+seed*7)*.19)*np.cos((yy-seed*11)*.17)*.5+
                 np.sin((xx+yy+seed*13)*.071)*.25)
        pattern=np.clip(pattern,-1,1)

        # A few authored accent materials (notably the amber eye glints) can
        # point at an empty placeholder image. Preserve their authored material
        # colour instead of exporting a black texture or weakening the quality gate.
        if base_image is not None:
            source_w,source_h=map(int,base_image.size)
            source_pixels=np.empty(source_w*source_h*4,dtype=np.float32)
            base_image.pixels.foreach_get(source_pixels)
            source_rgb=source_pixels.reshape((source_h,source_w,4))[:,:,:3]
            if (float(source_rgb.mean())<.008 or float(source_rgb.std())<.0002
                    or float(source_rgb.max())<.02):
                base_image=None

        if base_image is None:
            fallback_color=np.asarray(diffuse,dtype=np.float32)
            if is_amber_eye_material:
                fallback_color=np.asarray((.94,.48,.12),dtype=np.float32)
            # Prefer the authored semantic colour stored by the detail-material
            # factory. Imported datablocks can retain a black placeholder node
            # even when their intended material colour is recorded correctly.
            authored_color=material.get("wildhaven_authored_base_color")
            if authored_color is not None:
                try:
                    authored_array=np.asarray(authored_color,dtype=np.float32)[:3]
                    if authored_array.size==3 and float(authored_array.mean())>=.02:
                        fallback_color=authored_array
                except (TypeError,ValueError):
                    pass
            # The imported sample may contain an orphan duplicate with a stale
            # black viewport colour even after metadata recovery. For this
            # semantically named accent we know the authored colour exactly.
            if material.name.startswith("ZEPHYRA | amber eye glints") and float(fallback_color.mean())<.02:
                fallback_color=np.asarray((.94,.48,.12),dtype=np.float32)
            if float(fallback_color.mean())<.02 and old_bs is not None:
                emission_socket=old_bs.inputs.get("Emission Color") or old_bs.inputs.get("Emission")
                if emission_socket is not None:
                    try:
                        emission_color=np.asarray(emission_socket.default_value[:3],dtype=np.float32)
                        if float(emission_color.mean())>=.02:
                            fallback_color=emission_color
                    except (TypeError,ValueError,AttributeError):
                        pass
            if float(fallback_color.mean())<.02:
                raise RuntimeError(
                    f"Cannot recover a visible Base Color for {material.name}; "
                    "authored base and emission colours are both near black"
                )
            shade=(.94+.07*pattern)[...,None]
            rgb=np.clip(shade*fallback_color[None,None,:],0,1)
            rgba=np.concatenate([rgb,np.ones((height,width,1),dtype=np.float32)],axis=2)
            base_image=generated_image(f"V7_{material.name}_BaseColor_Recovered",rgba,width,height,False)

        # Amber eye-glint datablocks can be imported as duplicate IDs whose
        # linked image reports a valid size but contains only zero pixels. For
        # this single semantic accent, rebuild the albedo unconditionally from
        # its authored warm amber colour so no stale image can override it.
        if material.name.startswith("ZEPHYRA | amber eye glints"):
            amber=np.asarray((.94,.48,.12),dtype=np.float32)
            amber_shade=(.965+.035*pattern)[...,None]
            amber_rgb=np.clip(amber_shade*amber[None,None,:],0.0,1.0)
            amber_rgba=np.concatenate(
                [amber_rgb,np.ones((height,width,1),dtype=np.float32)],axis=2
            )
            base_image=generated_image(
                f"V7_{material.name}_BaseColor_AmberAuthored",
                amber_rgba,width,height,False
            )

        if semantic_key in semantic_palette:
            # Final deterministic image bake for named Zephyra detail materials.
            # This occurs immediately before graph construction so no stale or
            # duplicate imported image can be selected by the exporter.
            palette=np.asarray(semantic_palette[semantic_key],dtype=np.float32)
            semantic_shade=(.955+.045*pattern)[...,None]
            semantic_rgb=np.clip(semantic_shade*palette[None,None,:],0.0,1.0)
            semantic_rgba=np.concatenate(
                [semantic_rgb,np.ones((height,width,1),dtype=np.float32)],axis=2
            )
            base_image=generated_image(
                f"V7_{semantic_key}_SemanticAlbedo",
                semantic_rgba,width,height,False
            )
            immediate=np.asarray(base_image.pixels[:],dtype=np.float32).reshape((height,width,4))[:,:,:3]
            if float(immediate.mean())<.02 or float(immediate.max())<.05:
                raise RuntimeError(
                    f"Semantic albedo generation failed for {material.name}: "
                    f"palette={palette.tolist()}, mean={float(immediate.mean()):.4f}, "
                    f"max={float(immediate.max()):.4f}"
                )

        base_image.colorspace_settings.name="sRGB"
        base_image.pack()

        if rough_image is not None:
            # The hero coat's original 2K roughness map becomes the G channel
            # of a standards-compliant metallic-roughness texture.
            mr_w,mr_h=map(int,rough_image.size)
            rough_values=copy_channel(rough_image,0,mr_w,mr_h)
            mr_pattern=np.resize(pattern,(mr_h,mr_w))
            rough_values=np.clip(rough_values+.015*mr_pattern,.08,1.0)
        else:
            mr_w,mr_h=width,height
            rough_values=np.clip(roughness+.08*pattern,.08,1.0)
        mr=np.zeros((mr_h,mr_w,4),dtype=np.float32)
        mr[:,:,1]=rough_values
        mr[:,:,2]=np.clip(metallic+.025*np.resize(pattern,(mr_h,mr_w)),0.0,1.0)
        mr[:,:,3]=1.0
        mr_image=generated_image(f"V7_{material.name}_MetalRough",mr,mr_w,mr_h,True)

        if normal_image is None:
            normal_map=np.zeros((height,width,4),dtype=np.float32)
            normal_map[:,:,0]=np.clip(.5+.10*np.gradient(pattern,axis=1),0,1)
            normal_map[:,:,1]=np.clip(.5+.10*np.gradient(pattern,axis=0),0,1)
            normal_map[:,:,2]=1.0
            normal_map[:,:,3]=1.0
            normal_image=generated_image(f"V7_{material.name}_Normal",normal_map,width,height,True)
        normal_image.colorspace_settings.name="Non-Color"
        normal_image.pack()

        # Discard unsupported groups/mix nodes and rebuild one predictable glTF
        # material graph. This prevents a valid-looking Blender surface from
        # silently exporting only a baseColorFactor and no baseColorTexture.
        old_nodes.clear()
        output=old_nodes.new("ShaderNodeOutputMaterial")
        output.name="Material Output"
        output.location=(720,80)
        bs=old_nodes.new("ShaderNodeBsdfPrincipled")
        bs.name="Principled BSDF"
        bs.location=(420,80)
        for socket_name,value in saved_defaults.items():
            if socket_name in bs.inputs:
                try: bs.inputs[socket_name].default_value=value
                except (TypeError,ValueError): pass

        base_tex=old_nodes.new("ShaderNodeTexImage")
        base_tex.name="V7 Base Color Texture"
        base_tex.image=base_image
        base_tex.image.colorspace_settings.name="sRGB"
        base_tex.location=(-640,260)
        base_tex.interpolation="Linear"
        mr_tex=old_nodes.new("ShaderNodeTexImage")
        mr_tex.name="V7 Metallic Roughness Texture"
        mr_tex.image=mr_image
        mr_tex.image.colorspace_settings.name="Non-Color"
        mr_tex.location=(-640,20)
        separate=old_nodes.new("ShaderNodeSeparateRGB")
        separate.location=(-360,20)
        normal_tex=old_nodes.new("ShaderNodeTexImage")
        normal_tex.name="V7 Tangent Normal Texture"
        normal_tex.image=normal_image
        normal_tex.image.colorspace_settings.name="Non-Color"
        normal_tex.location=(-640,-220)
        normal=old_nodes.new("ShaderNodeNormalMap")
        normal.location=(-360,-220)
        normal.inputs["Strength"].default_value=normal_strength

        old_links.new(base_tex.outputs["Color"],bs.inputs["Base Color"])
        old_links.new(mr_tex.outputs["Color"],separate.inputs["Image"])
        old_links.new(separate.outputs["G"],bs.inputs["Roughness"])
        old_links.new(separate.outputs["B"],bs.inputs["Metallic"])
        old_links.new(normal_tex.outputs["Color"],normal.inputs["Color"])
        old_links.new(normal.outputs["Normal"],bs.inputs["Normal"])
        old_links.new(bs.outputs["BSDF"],output.inputs["Surface"])

        # Persist the exact image links for debugging and manifest provenance.
        material["wildhaven_pbr_graph"]="baseColorTexture + metallicRoughnessTexture + tangent normalTexture"
        material["wildhaven_base_color_image"]=base_image.name
        material["wildhaven_metal_rough_image"]=mr_image.name
        material["wildhaven_normal_image"]=normal_image.name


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

    folded={
        "Zephyra_Glider_L_Base":(0,0,-.10),"Zephyra_Glider_L_Mid":(0,.04,-.05),"Zephyra_Glider_L_Tip":(0,.02,-.03),
        "Zephyra_Glider_R_Base":(0,0,.10),"Zephyra_Glider_R_Mid":(0,-.04,.05),"Zephyra_Glider_R_Tip":(0,-.02,.03)
    }
    spread={
        "Zephyra_Glider_L_Base":(0,0,-.48),"Zephyra_Glider_L_Mid":(0,.16,-.22),"Zephyra_Glider_L_Tip":(0,.10,-.12),
        "Zephyra_Glider_R_Base":(0,0,.48),"Zephyra_Glider_R_Mid":(0,-.16,.22),"Zephyra_Glider_R_Tip":(0,-.10,.12)
    }
    tail_neutral={
        "Zephyra_Tail_L_Base":(.08,0,-.04),"Zephyra_Tail_L_Mid":(.05,0,-.03),"Zephyra_Tail_L_Tip":(.02,0,-.02),
        "Zephyra_Tail_Center_Base":(.04,0,0),"Zephyra_Tail_Center_Mid":(.02,0,0),"Zephyra_Tail_Center_Tip":(.01,0,0),
        "Zephyra_Tail_R_Base":(-.08,0,.04),"Zephyra_Tail_R_Mid":(-.05,0,.03),"Zephyra_Tail_R_Tip":(-.02,0,.02)
    }
    tail_open={
        "Zephyra_Tail_L_Base":(.18,0,-.15),"Zephyra_Tail_L_Mid":(.13,0,-.10),"Zephyra_Tail_L_Tip":(.07,0,-.06),
        "Zephyra_Tail_Center_Base":(.12,0,0),"Zephyra_Tail_Center_Mid":(.08,0,0),"Zephyra_Tail_Center_Tip":(.04,0,0),
        "Zephyra_Tail_R_Base":(-.18,0,.15),"Zephyra_Tail_R_Mid":(-.13,0,.10),"Zephyra_Tail_R_Tip":(-.07,0,.06)
    }
    make("Zephyra_Glide",[1,12,24],[
        {**folded,**tail_neutral},
        {**spread,**tail_open},
        {**folded,**tail_neutral}
    ])
    make("Zephyra_Legendary_Ascend",[1,10,20,30],[
        {**folded,**tail_neutral,"head":(0,0,0)},
        {**spread,**tail_open,"head":(-.12,0,.08),"neck":(-.04,0,0),
         "thighL0":(.22,0,-.04),"thighR0":(.22,0,.04),"thighL1":(.16,0,-.03),"thighR1":(.16,0,.03)},
        {**spread,**tail_open,"head":(-.08,0,.05),"neck":(-.02,0,0),
         "thighL0":(.15,0,-.02),"thighR0":(.15,0,.02),"thighL1":(.10,0,-.02),"thighR1":(.10,0,.02)},
        {**folded,**tail_neutral,"head":(0,0,0)}
    ])
    make("Zephyra_Tail_Wag",[1,8,16,24,32],[
        tail_neutral,
        {"Zephyra_Tail_L_Base":(.04,0,.13),"Zephyra_Tail_L_Mid":(.02,0,.08),"Zephyra_Tail_L_Tip":(0,0,.04),
         "Zephyra_Tail_Center_Base":(.02,0,0),"Zephyra_Tail_Center_Mid":(.01,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(-.04,0,-.13),"Zephyra_Tail_R_Mid":(-.02,0,-.08),"Zephyra_Tail_R_Tip":(0,0,-.04)},
        {"Zephyra_Tail_L_Base":(-.04,0,-.13),"Zephyra_Tail_L_Mid":(-.02,0,-.08),"Zephyra_Tail_L_Tip":(0,0,-.04),
         "Zephyra_Tail_Center_Base":(-.02,0,0),"Zephyra_Tail_Center_Mid":(-.01,0,0),"Zephyra_Tail_Center_Tip":(0,0,0),
         "Zephyra_Tail_R_Base":(.04,0,.13),"Zephyra_Tail_R_Mid":(.02,0,.08),"Zephyra_Tail_R_Tip":(0,0,.04)},
        tail_neutral,tail_neutral
    ])
    make("Zephyra_Bond",[1,10,20,30],[
        {**folded,**tail_neutral,"head":(0,0,0)},
        {**folded,**tail_open,"head":(-.10,0,.10)},
        {**folded,**tail_neutral,"head":(.04,0,-.04)},
        {**folded,**tail_neutral,"head":(0,0,0)}
    ])
    make("Zephyra_Sprint",[1,5,9,13,17],[
        {"thighL0":(.42,0,-.05),"thighR0":(-.42,0,.05),
         "thighL1":(-.30,0,-.025),"thighR1":(.30,0,.025),
         "spine0":(-.025,0,0),"spine1":(.035,0,0),
         "Zephyra_Tail_Center_Base":(.08,0,0)},
        {"thighL0":(-.42,0,.05),"thighR0":(.42,0,-.05),
         "thighL1":(.30,0,.025),"thighR1":(-.30,0,-.025),
         "spine0":(.035,0,0),"spine1":(-.025,0,0),
         "Zephyra_Tail_Center_Base":(-.08,0,0)},
        {"thighL0":(.42,0,-.05),"thighR0":(-.42,0,.05),
         "thighL1":(-.30,0,-.025),"thighR1":(.30,0,.025),
         "spine0":(-.025,0,0),"spine1":(.035,0,0),
         "Zephyra_Tail_Center_Base":(.08,0,0)},
        {"thighL0":(-.42,0,.05),"thighR0":(.42,0,-.05),
         "thighL1":(.30,0,.025),"thighR1":(-.30,0,-.025),
         "spine0":(.035,0,0),"spine1":(-.025,0,0),
         "Zephyra_Tail_Center_Base":(-.08,0,0)},
        {"thighL0":(.42,0,-.05),"thighR0":(-.42,0,.05),
         "thighL1":(-.30,0,-.025),"thighR1":(.30,0,.025),
         "spine0":(-.025,0,0),"spine1":(.035,0,0),
         "Zephyra_Tail_Center_Base":(.08,0,0)}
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
    scene.render.resolution_x=1280
    scene.render.resolution_y=1280
    # High-quality but practical headless previews; final material work will receive its own render pass.
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples=40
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
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=.58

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
    area("KEY | warm sculpting softbox",target+Vector((1.6,-1.8,2.1))*span,850,2.8,(1.0,.78,.58))
    area("FILL | sky cyan",target+Vector((-1.8,-.8,1.1))*span,680,3.2,(.58,.78,1.0))
    area("RIM | teal edge",target+Vector((.2,1.8,1.6))*span,720,2.0,(.22,.92,.88))
    area("TOP | soft warm",target+Vector((0,0,2.6))*span,420,3.2,(1.0,.92,.78))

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
      "portrait":cam("CAM | Zephyra Portrait",Vector((.48*distance,-.72*distance,.32*height)),84),
      "legendary":cam("CAM | Zephyra Legendary Ascend",Vector((.82*distance,-1.02*distance,.62*height)),78)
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
    source_albedo_image,source_albedo_report=extract_source_albedo(source,out/"source-textures")
    source_albedo_bindings=bind_source_albedo(meshes[0],source_albedo_image)
    texture_grade=color_grade_source()
    fur_texture_report=create_fur_material_maps(out)
    # New appendage bones use world-space coordinates converted to armature local.
    # Each tail has three deform segments so its silhouette bends as a living appendage.
    add_bone(rig,"Zephyra_Tail_L_Base",(-.015,.11,.278),(-.12,.34,.36),"hips")
    add_bone(rig,"Zephyra_Tail_L_Mid",(-.12,.34,.36),(-.25,.56,.45),"Zephyra_Tail_L_Base")
    add_bone(rig,"Zephyra_Tail_L_Tip",(-.25,.56,.45),(-.39,.79,.52),"Zephyra_Tail_L_Mid")
    add_bone(rig,"Zephyra_Tail_Center_Base",(0,.11,.292),(0,.36,.42),"hips")
    add_bone(rig,"Zephyra_Tail_Center_Mid",(0,.36,.42),(0,.60,.50),"Zephyra_Tail_Center_Base")
    add_bone(rig,"Zephyra_Tail_Center_Tip",(0,.60,.50),(0,.84,.58),"Zephyra_Tail_Center_Mid")
    add_bone(rig,"Zephyra_Tail_R_Base",(.015,.11,.278),(.12,.34,.36),"hips")
    add_bone(rig,"Zephyra_Tail_R_Mid",(.12,.34,.36),(.25,.56,.45),"Zephyra_Tail_R_Base")
    add_bone(rig,"Zephyra_Tail_R_Tip",(.25,.56,.45),(.39,.79,.52),"Zephyra_Tail_R_Mid")
    add_bone(rig,"Zephyra_Glider_L_Base",(-.055,-.04,.405),(-.24,.02,.53),"chest")
    add_bone(rig,"Zephyra_Glider_L_Mid",(-.24,.02,.53),(-.48,.10,.68),"Zephyra_Glider_L_Base")
    add_bone(rig,"Zephyra_Glider_L_Tip",(-.48,.10,.68),(-.69,.23,.80),"Zephyra_Glider_L_Mid")
    add_bone(rig,"Zephyra_Glider_R_Base",(.055,-.04,.405),(.24,.02,.53),"chest")
    add_bone(rig,"Zephyra_Glider_R_Mid",(.24,.02,.53),(.48,.10,.68),"Zephyra_Glider_R_Base")
    add_bone(rig,"Zephyra_Glider_R_Tip",(.48,.10,.68),(.69,.23,.80),"Zephyra_Glider_R_Mid")
    mats={
      "tail":mat("ZEPHYRA | deep wind-jade",(.025,.22,.25),.55,.08),
      "aqua":mat("ZEPHYRA | luminous airstream",(.20,.69,.70),.34,.08,(.035,.20,.23),.20),
      "tail_light":mat("ZEPHYRA | pearl-cyan tail tips",(.48,.88,.86),.30,.06,(.10,.34,.36),.30),
      "membrane":mat("ZEPHYRA | glider jade membrane",(.025,.26,.28),.42,.08),
      "wing_base":mat("ZEPHYRA | deep wind-feather",(.018,.17,.21),.46,.10),
      "wing_aqua":mat("ZEPHYRA | turquoise flight-feather",(.11,.52,.58),.34,.08),
      "wing_tip":mat("ZEPHYRA | pearl-cyan feather tips",(.58,.86,.84),.30,.05),
      "fur_cream":mat("ZEPHYRA | ivory ruff fur locks",(.90,.76,.60),.84,.0),
      "fur_ginger":mat("ZEPHYRA | copper guard fur locks",(.67,.25,.095),.82,.0),
      "fur_shadow":mat("ZEPHYRA | deep umber leg fur",(.19,.075,.038),.86,.0),
      "ear_inner":mat("ZEPHYRA | warm inner ear",(.58,.20,.17),.78,.0),
      "ear_highlight":mat("ZEPHYRA | inner ear light",(.86,.51,.38),.74,.0),
      "claw":mat("ZEPHYRA | polished dark horn claws",(.075,.045,.033),.36,.06),
      "crystal":mat("ZEPHYRA | heart of the gale",(.11,.72,.78),.18,.2,(.05,.42,.48),1.1),
      "crystal_light":mat("ZEPHYRA | crystal facet highlights",(.42,.91,.93),.16,.16,(.10,.48,.52),.65),
      "crystal_dark":mat("ZEPHYRA | crystal deep facets",(.025,.24,.34),.22,.22,(.01,.08,.13),.22),
      "gold":mat("ZEPHYRA | weathered sun-bronze",(.64,.38,.14),.34,.56),
      "eye":mat("ZEPHYRA | amber eye glints",(.94,.48,.12),.22,.20,(.16,.055,.008),.12),
      "paw":mat("ZEPHYRA | warm paw pads",(.25,.095,.055),.72,.0),
    }
    # This report is populated after all canonical material slot replacements.
    replaced_amber_slots=[]

    mats["fur_light"]=mats["fur_cream"]
    mats["ear"]=mats["ear_highlight"]

    # Bind every authored Zephyra detail slot to the single canonical material
    # instance created for this build. The imported Bake3D scene can contain
    # stale/empty datablocks with the same visible name; keeping those aliases
    # on custom meshes causes the exported PBR pass to sample black placeholders.
    canonical_materials=list({m.as_pointer():m for m in mats.values()}.values())
    material_slot_replacements=[]
    for mesh_object in char.objects:
        if mesh_object.type!="MESH":
            continue
        for slot_index,slot_material in enumerate(mesh_object.data.materials):
            if slot_material is None:
                continue
            for canonical in canonical_materials:
                canonical_base=canonical.name.split(".")[0]
                slot_base=slot_material.name.split(".")[0]
                if slot_base==canonical_base and slot_material.as_pointer()!=canonical.as_pointer():
                    material_slot_replacements.append({
                        "object":mesh_object.name,
                        "old_material":slot_material.name,
                        "canonical_material":canonical.name
                    })
                    mesh_object.data.materials[slot_index]=canonical
                    break
    print("Rebound authored Zephyra material slots:",json.dumps(material_slot_replacements))
    replaced_amber_slots=[
        entry for entry in material_slot_replacements
        if entry["canonical_material"].startswith("ZEPHYRA | amber eye glints")
    ]
    # The imported Bake3D source can retain an unused/original material with
    # the same semantic name as this authored accent. Give every matching
    # datablock the intended amber colour so a blank placeholder image can be
    # rebuilt without guessing from Blender's stale diffuse preview.
    for material in bpy.data.materials:
        if material.name.startswith("ZEPHYRA | amber eye glints"):
            material["wildhaven_authored_base_color"]=[.94,.48,.12]
    custom=[]
    fur_object,fur_geometry_report=add_fur_clumps(meshes[0],char,rig,mats)
    custom.append(fur_object)
    for tail_side in (-1,0,1):
        custom.append(create_tail_feather(tail_side,char,rig,mats))
        custom.extend(add_tail_filaments(tail_side,char,rig,mats))
    custom.append(create_wing(-1,char,rig,mats))
    custom.append(create_wing(1,char,rig,mats))
    # The new layered wind-feather meshes replace the old flat wing veins/ribs.
    add_curve("Zephyra | center tail spine",[(0,.18,.31),(0,.48,.45),(0,.77,.56)],.0022,mats["aqua"],char,rig,"Zephyra_Tail_Center_Base")
    add_curve("Zephyra | left tail spine",[(-.04,.18,.31),(-.18,.45,.43),(-.34,.72,.51)],.0020,mats["aqua"],char,rig,"Zephyra_Tail_L_Base")
    add_curve("Zephyra | right tail spine",[(.04,.18,.31),(.18,.45,.43),(.34,.72,.51)],.0020,mats["aqua"],char,rig,"Zephyra_Tail_R_Base")
    add_curve("Zephyra | chest wind sigil",[(-.035,-.218,.32),(0,-.23,.35),(.035,-.218,.32)],.007,mats["gold"],char,rig,"chest")
    custom.extend(add_crystal(char,rig,mats))
    ear_objects=add_inner_ears(char,rig,mats)
    custom.extend(ear_objects)
    claw_object,claw_report=add_paw_claws(char,rig,mats)
    custom.append(claw_object)
    signature_details=create_v6_surface_details(char,rig,mats)
    custom.extend(signature_details)
    # The source GLB has no Icosphere object. Remove any accidental default
    # primitive left behind by Blender operator selection/context.
    stray=[o for o in list(char.objects)
           if o.type=="MESH" and o.name=="Icosphere" and o.as_pointer() not in imported_object_ids]
    for obj in stray:
        bpy.data.objects.remove(obj,do_unlink=True)
    # An imported object with the same name is part of the source hierarchy and
    # must not be deleted. Only operator-created extras are eligible for cleanup.
    create_actions(rig)
    # Clean only generated details. The original skinned master, UVs and weights stay intact.
    generated_meshes=[o for o in char.objects
                      if o.type=="MESH" and o.as_pointer() not in source_mesh_ids]
    topology_report=cleanup_custom_meshes(generated_meshes,meshes[0])
    ensure_mesh_uvs(char)
    apply_complete_pbr_materials(char)
    texture_pixel_report=[]
    exported_materials=collect_exported_materials(char)
    for material in exported_materials:
        if not material.use_nodes:
            continue
        bs=material.node_tree.nodes.get("Principled BSDF")
        if bs is None:
            continue
        base_image=None
        for link in list(bs.inputs["Base Color"].links):
            node=link.from_node
            if node.bl_idname=="ShaderNodeTexImage" and node.image is not None:
                base_image=node.image
                break
        if base_image is None:
            raise RuntimeError("Base Color image missing after PBR rebuild: "+material.name)
        pixel_data=np.empty(int(base_image.size[0])*int(base_image.size[1])*4,dtype=np.float32)
        base_image.pixels.foreach_get(pixel_data)
        rgb=pixel_data.reshape((int(base_image.size[1]),int(base_image.size[0]),4))[:,:,:3]
        mean=float(rgb.mean())
        spread=float(rgb.std())
        repaired=False
        if mean<.008 or spread<.0002 or float(rgb.max())<.02:
            # Final export gate repair: update the exact image already linked to
            # Base Color, not just material metadata. This guarantees the GLB
            # exporter reads non-black pixels from the image node it will embed.
            semantic_palette={
                "ZEPHYRA | ivory ruff fur locks":(.90,.76,.60),
                "ZEPHYRA | copper guard fur locks":(.67,.25,.095),
                "ZEPHYRA | deep umber leg fur":(.19,.075,.038),
                "ZEPHYRA | warm inner ear":(.58,.20,.17),
                "ZEPHYRA | inner ear light":(.86,.51,.38),
                "ZEPHYRA | polished dark horn claws":(.075,.045,.033),
                "ZEPHYRA | deep wind-jade":(.025,.22,.25),
                "ZEPHYRA | luminous airstream":(.20,.69,.70),
                "ZEPHYRA | pearl-cyan tail tips":(.48,.88,.86),
                "ZEPHYRA | glider jade membrane":(.025,.26,.28),
                "ZEPHYRA | deep wind-feather":(.018,.17,.21),
                "ZEPHYRA | turquoise flight-feather":(.11,.52,.58),
                "ZEPHYRA | pearl-cyan feather tips":(.58,.86,.84),
                "ZEPHYRA | heart of the gale":(.11,.72,.78),
                "ZEPHYRA | crystal facet highlights":(.42,.91,.93),
                "ZEPHYRA | crystal deep facets":(.025,.24,.34),
                "ZEPHYRA | weathered sun-bronze":(.64,.38,.14),
                "ZEPHYRA | warm paw pads":(.25,.095,.055),
            }
            semantic_key=material.name.split(".")[0]
            semantic=semantic_palette.get(semantic_key)
            if semantic is not None:
                h,w=int(base_image.size[1]),int(base_image.size[0])
                yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
                pattern=(np.sin((xx+material_index*7+1)*.19)
                         *np.cos((yy-material_index*11-1)*.17)*.5
                         +np.sin((xx+yy+(material_index+1)*13)*.071)*.25)
                shade=(.955+.045*np.clip(pattern,-1,1))[...,None]
                repaired_rgb=np.clip(shade*np.asarray(semantic,dtype=np.float32)[None,None,:],0,1)
                repaired_rgba=np.concatenate(
                    [repaired_rgb,np.ones((h,w,1),dtype=np.float32)],axis=2)
                base_image.pixels.foreach_set(repaired_rgba.reshape(-1))
                base_image.update()
                base_image.pack()
                verify=np.empty(w*h*4,dtype=np.float32)
                base_image.pixels.foreach_get(verify)
                rgb=verify.reshape((h,w,4))[:,:,:3]
                mean=float(rgb.mean())
                spread=float(rgb.std())
                repaired=True
            if mean<.008 or spread<.0002 or float(rgb.max())<.02:
                raise RuntimeError(
                    f"Base Color texture pixels are blank or flat for {material.name}: "
                    f"mean={mean:.4f}, std={spread:.4f}, max={float(rgb.max()):.4f}, "
                    f"semantic_repair={repaired}"
                )
        texture_pixel_report.append({"material":material.name,"image":base_image.name,
                                     "mean_rgb":round(mean,4),"pixel_std":round(spread,4),
                                     "semantic_repair":repaired})
    live_source_meshes=[o for o in char.objects if o.type=="MESH" and o.as_pointer() in source_mesh_ids]
    if len(live_source_meshes)!=len(source_mesh_ids):
        raise RuntimeError(f"Source mesh hierarchy changed unexpectedly: expected {len(source_mesh_ids)}, found {len(live_source_meshes)}")
    decimate_modifiers=[]
    for obj in live_source_meshes:
        dec=obj.modifiers.new("Wildhaven LOD | non-destructive body reduction","DECIMATE")
        dec.ratio=.80
        dec.use_collapse_triangulate=True
        decimate_modifiers.append(dec)
    scene.frame_set(1)
    cams=render_setup(scene,studio,char)
    renders=[]
    for name,cam in cams.items():
        if name=="legendary":
            hero_action=bpy.data.actions.get("Zephyra_Legendary_Ascend")
            if hero_action:
                rig.animation_data.action=hero_action
                scene.frame_set(10)
        else:
            rig.animation_data.action=None
            scene.frame_set(1)
        scene.camera=cam
        scene.render.filepath=str(out/f"zephyra_v5_{name}.png")
        bpy.ops.render.render(write_still=True)
        renders.append(f"zephyra_v5_{name}.png")
    rig.animation_data.action=None
    scene.frame_set(1)

    def export_profile(path,ratio):
        for modifier in decimate_modifiers:
            modifier.ratio=ratio
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for obj in list(char.objects):
            if obj.type in {"MESH","ARMATURE"}:
                obj.select_set(True)
        bpy.context.view_layer.objects.active=rig
        bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",use_selection=True,
            export_animations=True,export_skins=True,export_materials="EXPORT",
            export_nla_strips=True,export_force_sampling=True,export_apply=True)
        result=Path(path)
        if not result.exists() or result.stat().st_size<50000:
            raise RuntimeError("GLB export missing or unexpectedly small: "+str(result))
        return result

    pc_glb=export_profile(out/"zephyra_character_v5_pc.glb",.80)
    mobile_glb=export_profile(out/"zephyra_character_v5_mobile.glb",.48)
    # Keep the historic filename as the high-detail PC source for older review scripts.
    glb=out/"zephyra_character_v5.glb"
    glb.write_bytes(pc_glb.read_bytes())
    for modifier in decimate_modifiers:
        modifier.ratio=.80
    scene.frame_set(1)
    blend=out/"Zephyra_Character_V5.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))

    # Validate both exported LODs against the same rig, animations, fur maps and hero details.
    required_bones=[
      "Zephyra_Tail_L_Base","Zephyra_Tail_L_Mid","Zephyra_Tail_L_Tip",
      "Zephyra_Tail_Center_Base","Zephyra_Tail_Center_Mid","Zephyra_Tail_Center_Tip",
      "Zephyra_Tail_R_Base","Zephyra_Tail_R_Mid","Zephyra_Tail_R_Tip",
      "Zephyra_Glider_L_Base","Zephyra_Glider_L_Mid","Zephyra_Glider_L_Tip",
      "Zephyra_Glider_R_Base","Zephyra_Glider_R_Mid","Zephyra_Glider_R_Tip"
    ]
    def inspect_glb(path):
        raw=path.read_bytes()
        if raw[:4]!=b"glTF": raise RuntimeError("Exported file is not a GLB: "+str(path))
        jlen=int.from_bytes(raw[12:16],"little")
        doc=json.loads(raw[20:20+jlen].decode("utf-8"))
        names=[node.get("name","") for node in doc.get("nodes",[])]
        animations=[clip.get("name","<unnamed>") for clip in doc.get("animations",[])]
        required=required_bones
        missing=[name for name in required if name not in names]
        if missing: raise RuntimeError(f"{path.name} lost custom bones: {missing}")
        if len(doc.get("skins",[]))<1: raise RuntimeError(f"{path.name} contains no skin")
        if not any("Glide" in name for name in animations): raise RuntimeError(f"{path.name} lost Glide clip")
        if not any("Legendary_Ascend" in name for name in animations): raise RuntimeError(f"{path.name} lost Legendary Ascend clip")
        mats_export=doc.get("materials",[])
        has_normal=any("normalTexture" in mat_data for mat_data in mats_export)
        if not has_normal: raise RuntimeError(f"{path.name} lost baked fur normal maps")
        has_albedo=any("baseColorTexture" in mat_data.get("pbrMetallicRoughness",{}) for mat_data in mats_export)
        if not has_albedo: raise RuntimeError(f"{path.name} lost the authored fur albedo")
        triangle_count=0
        for mesh_data in doc.get("meshes",[]):
            for primitive in mesh_data.get("primitives",[]):
                if primitive.get("mode",4)==4 and "indices" in primitive:
                    triangle_count+=doc["accessors"][primitive["indices"]]["count"]//3
        images=doc.get("images",[])
        embedded_images=sum(1 for image in images if image.get("bufferView") is not None or str(image.get("uri","")).startswith("data:"))
        pbr_missing=[]
        for material in mats_export:
            pbr=material.get("pbrMetallicRoughness",{})
            missing=[]
            if not pbr.get("baseColorTexture"): missing.append("baseColorTexture")
            if not pbr.get("metallicRoughnessTexture"): missing.append("metallicRoughnessTexture")
            if not material.get("normalTexture"): missing.append("normalTexture")
            if missing: pbr_missing.append({"material":material.get("name","<unnamed>"),"missing":missing})
        full_pbr=len(mats_export)-len(pbr_missing)
        uv_meshes=sum(1 for mesh_data in doc.get("meshes",[])
            if all("TEXCOORD_0" in primitive.get("attributes",{}) for primitive in mesh_data.get("primitives",[])))
        return {"file":path.name,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
                "bone_count":len(doc["skins"][0]["joints"]),"animations":animations,
                "mesh_count":len(doc.get("meshes",[])),"material_count":len(mats_export),
                "embedded_image_count":embedded_images,"full_pbr_material_count":full_pbr,
                "pbr_missing_materials":pbr_missing,"uv_mesh_count":uv_meshes,"triangle_count":triangle_count,
                "has_fur_normal_map":has_normal,"has_authored_albedo":has_albedo}

    pc_report=inspect_glb(pc_glb)
    mobile_report=inspect_glb(mobile_glb)
    pc_report["blender_face_used_material_count"]=len(exported_materials)
    mobile_report["blender_face_used_material_count"]=len(exported_materials)
    if fur_geometry_report["lock_count"]<150:
        raise RuntimeError(f"Too few skinned fur locks were generated: {fur_geometry_report}")
    if claw_report["claw_count"]!=12:
        raise RuntimeError(f"Expected 12 articulated paw claws, got {claw_report}")
    if not topology_report:
        raise RuntimeError("Generated-mesh topology validation did not inspect any meshes")
    if mobile_report["triangle_count"]>=pc_report["triangle_count"]:
        raise RuntimeError("Mobile LOD must contain fewer triangles than PC LOD")
    for profile in (pc_report,mobile_report):
        if profile["mesh_count"]<100:
            raise RuntimeError(f"{profile['file']} HD mesh gate failed: {profile['mesh_count']}/100")
        if profile["material_count"]<12:
            raise RuntimeError(f"{profile['file']} HD material gate failed: {profile['material_count']}/12")
        if profile["embedded_image_count"]<30:
            raise RuntimeError(f"{profile['file']} embedded PBR image gate failed: {profile['embedded_image_count']}/30")
        if profile["full_pbr_material_count"]!=profile["material_count"]:
            raise RuntimeError(f"{profile['file']} complete PBR maps missing on {profile['full_pbr_material_count']}/{profile['material_count']} materials: {profile['pbr_missing_materials']}")
        if profile["uv_mesh_count"]!=profile["mesh_count"]:
            raise RuntimeError(f"{profile['file']} UV gate failed: {profile['uv_mesh_count']}/{profile['mesh_count']} meshes")
    for clip in ("Zephyra_Glide","Zephyra_Legendary_Ascend","Zephyra_Sprint","Zephyra_Bond"):
        if clip not in pc_report["animations"] or clip not in mobile_report["animations"]:
            raise RuntimeError("Missing custom animation in one LOD: "+clip)
    # Copy original model and record attribution so source stays traceable.
    source_copy=out/"Bake3D_Fox_Source_CC_BY_4.0.glb"
    source_copy.write_bytes(source.read_bytes())
    report={
      "status":"passed",
      "asset":"Zephyra V7 — Final HD Character Candidate",
      "version":"V7 Final Acceptance Pass",
      "fidelity_tier":"foundation_hd_pbr_character_candidate_requires_gameplay_visual_review",
      "wing_design":{
        "concept":"two large articulated wind-feather wings in Wildhaven teal/pearl palette",
        "feathers_per_wing":18,
        "wing_bones_per_side":["Base","Mid","Tip"],
        "flight_clip":"Zephyra_Legendary_Ascend"
      },
      "anatomy_refinement":anatomy_report,
      "source_albedo_recovery":source_albedo_report,
      "source_albedo_material_bindings":source_albedo_bindings,
      "authored_material_slot_replacements":material_slot_replacements,
      "amber_placeholder_material_replacements":replaced_amber_slots,
      "fur_texture":fur_texture_report,
      "texture_pixel_quality_gate":{"status":"passed","checked_materials":texture_pixel_report},
      "fur_geometry":fur_geometry_report,
      "ear_detail":{"inner_panels":2,"weighted_to":["earL","earR"]},
      "paw_claws":claw_report,
      "topology_cleanup":{
        "generated_meshes":topology_report,
        "source_body_topology_preserved":True,
        "source_uvs_and_skin_weights_preserved":True,
        "lod_profiles":{"pc_body_decimate":.80,"mobile_body_decimate":.48},
        "pc_triangle_count":pc_report["triangle_count"],
        "mobile_triangle_count":mobile_report["triangle_count"]
      },
      "source_asset":"Fox by Bake3D",
      "source_url":"https://bake3d.ai",
      "license":"CC BY 4.0",
      "attribution":"Fox by Bake3D (https://bake3d.ai), licensed under CC BY 4.0. Modified and adapted as Zephyra for Creature Clash: Wildhaven.",
      "source_triangles":source_triangles,
      "source_mesh_count":len(source_mesh_ids),
      "source_mesh_details":source_mesh_details,
      "discarded_import_helpers":discarded_import_helpers,
      "custom_mesh_count":sum(1 for o in char.objects if o.type=="MESH")-len(meshes),
      "bone_count":len(rig.data.bones),
      "custom_bones":required_bones,
      "pc_glb":pc_report,
      "mobile_glb":mobile_report,
      "hd_quality_gate":{
        "required_meshes":100,"required_materials":12,"required_embedded_images":30,
        "pc_passed":pc_report["mesh_count"]>=100 and pc_report["material_count"]>=12 and pc_report["embedded_image_count"]>=30 and pc_report["full_pbr_material_count"]==pc_report["material_count"] and pc_report["uv_mesh_count"]==pc_report["mesh_count"],
        "mobile_passed":mobile_report["mesh_count"]>=100 and mobile_report["material_count"]>=12 and mobile_report["embedded_image_count"]>=30 and mobile_report["full_pbr_material_count"]==mobile_report["material_count"] and mobile_report["uv_mesh_count"]==mobile_report["mesh_count"]
      },
      "detail_mesh_count":len(signature_details),
      "gltf_animation_names":pc_report["animations"],
      "gltf_mesh_count":pc_report["mesh_count"],
      "gltf_material_count":pc_report["material_count"],
      "render_previews":renders,
      "glb_bytes":pc_glb.stat().st_size,
      "mobile_glb_bytes":mobile_glb.stat().st_size,
      "blend_bytes":blend.stat().st_size,
      "glb_sha256":hashlib.sha256(pc_glb.read_bytes()).hexdigest(),
      "notes":[
        "The organic skinned Bake3D fox body and original texture are retained as the base with CC BY 4.0 attribution.",
        "V7 retains the V5.4 fox anatomy, three rounded articulated tails, broad layered wind-feather wings and Legendary Ascend.",
        "V7 bakes directional fur fibres into exportable 2K albedo, tangent-space normal and roughness maps.",
        "V7 adds 280+ short skinned fur locks over the cheek, chest ruff, shoulders, haunches and lower legs.",
        "V7 adds curved inset inner ears weighted to source ear bones, twelve toe-bone-driven claws and a faceted three-part forehead crystal.",
        "The source mesh is kept intact for deformation; generated meshes are validated and normals cleaned, while PC and mobile body LODs are exported separately.",
        "V7 combines V5.4 articulated wind wings, V5.5 fur/accessories and V6 surface/UV/PBR systems. This remains a candidate until Foundation 0.8, Android and PC runtime checks pass."
      ]
    }
    (out/"zephyra_v7_manifest.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=="__main__":
    main()
