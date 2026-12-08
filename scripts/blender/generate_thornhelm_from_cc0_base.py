#!/usr/bin/env python3
"""Thornhelm V17: build from a high-detail CC0 deer source mesh.

The original high-detail source stays editable in the .blend file. A separate
LOD0 duplicate is decimated and exported with the source PBR textures plus
restrained living-root and leaf details. The asset is static; this script does
not claim a completed deformation rig or animation.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix


SOURCE_ASSET = {
    "name": "White-Tailed Deer",
    "source": "https://grab3d.com/models/animals/deer/",
    "download": "https://grab3d.com/dl/deer/deer.glb",
    "license": "CC0-1.0",
    "creator": "Grab3D",
    "origin_method": "AI-assisted base mesh and textures, cleaned up and checked in Blender",
    "source_triangles": 745466,
    "source_texture_resolution": 4096,
    "static_no_rig": True,
}


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-glb", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--render-scale", type=float, default=1.0)
    parser.add_argument("--lod0-target", type=int, default=38000)
    parser.add_argument("--stage1-silhouette-only", action="store_true", help="Generate only the anatomical silhouette review; omit nature accessories")
    return parser.parse_args(argv)


def make_collection(name):
    result = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(result)
    return result


def set_active(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def bounds_for(objects):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    points = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(depsgraph)
        for corner in evaluated.bound_box:
            points.append(evaluated.matrix_world @ Vector(corner))
    if not points:
        raise RuntimeError("Imported deer has no mesh vertices")
    mins = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    maxs = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    return mins, maxs, maxs - mins


def triangle_count(obj):
    if obj.type != "MESH":
        return 0
    return sum(max(0, len(poly.vertices) - 2) for poly in obj.data.polygons)


def all_triangle_count(objects):
    return sum(triangle_count(obj) for obj in objects if obj.type == "MESH")


def material(name, color, roughness=0.8, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


def add_surface_noise(mat, dark, light, scale=22.0, bump_strength=0.18, bump_distance=0.012):
    tree = mat.node_tree
    nodes, links = tree.nodes, tree.links
    shader = nodes.get("Principled BSDF")
    texcoord = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.72
    links.new(texcoord.outputs["Generated"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*light, 1)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    fine = nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = scale * 2.5
    fine.inputs["Detail"].default_value = 3.0
    links.new(texcoord.outputs["Generated"], fine.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = bump_distance
    links.new(fine.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Normal"])


def tube_mesh(name, points, radii, mat, coll, sides=10, steps=7):
    pts = [Vector(p) for p in points]
    samples = []
    for seg in range(len(pts) - 1):
        p0 = pts[max(0, seg - 1)]
        p1, p2 = pts[seg], pts[seg + 1]
        p3 = pts[min(len(pts) - 1, seg + 2)]
        for step in range(steps):
            t = step / steps
            t2, t3 = t*t, t*t*t
            pos = 0.5 * ((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2
                         + (-p0+3*p1-3*p2+p3)*t3)
            radius = radii[seg] * (1-t) + radii[seg+1] * t
            samples.append((pos, max(0.0015, radius)))
    samples.append((pts[-1], max(0.0015, radii[-1])))

    verts, faces = [], []
    previous_side = None
    for i, (center, radius) in enumerate(samples):
        if i == 0:
            tangent = samples[1][0] - center
        elif i == len(samples)-1:
            tangent = center - samples[i-1][0]
        else:
            tangent = samples[i+1][0] - samples[i-1][0]
        tangent.normalize()
        helper = Vector((0, 1, 0))
        if abs(tangent.dot(helper)) > 0.92:
            helper = Vector((1, 0, 0))
        side = tangent.cross(helper).normalized()
        if previous_side is not None and side.dot(previous_side) < 0:
            side.negate()
        normal = tangent.cross(side).normalized()
        previous_side = side
        for j in range(sides):
            a = math.tau * j / sides
            v = center + side * (math.cos(a)*radius) + normal * (math.sin(a)*radius)
            verts.append(tuple(v))
    for row in range(len(samples)-1):
        for col in range(sides):
            a = row*sides + col
            b = row*sides + (col+1) % sides
            c = (row+1)*sides + (col+1) % sides
            d = (row+1)*sides + col
            faces.append((a,b,c,d))
    faces.append(tuple(reversed(range(sides))))
    last = (len(samples)-1)*sides
    faces.append(tuple(last+j for j in range(sides)))
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def leaf_mesh(name, base, tip, width, mat, coll):
    start, end = Vector(base), Vector(tip)
    axis = (end-start).normalized()
    helper = Vector((0,1,0))
    if abs(axis.dot(helper)) > 0.9:
        helper = Vector((1,0,0))
    side = axis.cross(helper).normalized()
    normal = axis.cross(side).normalized()
    profiles = [-1.0,-0.5,0.0,0.5,1.0]
    ridge = [0.0,0.45,1.0,0.45,0.0]
    rows = 9
    verts, faces = [], []
    for layer in range(2):
        for row in range(rows):
            t = row/(rows-1)
            center = start.lerp(end,t) + normal*(math.sin(math.pi*t)*width*0.14)
            half = max(0.0015, width*(math.sin(math.pi*t)**0.82))
            for across, peak in zip(profiles,ridge):
                point = center + side*(across*half) + normal*(peak*width*0.10)
                if layer:
                    point -= normal*(width*0.075)
                verts.append(tuple(point))
    layer_size = rows*5
    for layer in range(2):
        off = layer*layer_size
        for row in range(rows-1):
            for col in range(4):
                a=off+row*5+col; b=a+1; d=off+(row+1)*5+col; c=d+1
                faces.append((a,b,c,d) if layer == 0 else (d,c,b,a))
    for row in range(rows-1):
        a=row*5; b=(row+1)*5
        faces.append((a,b,layer_size+b,layer_size+a))
        a=row*5+4; b=(row+1)*5+4
        faces.append((a,layer_size+a,layer_size+b,b))
    for col in range(4):
        faces.append((col,layer_size+col,layer_size+col+1,col+1))
        a=(rows-1)*5+col; b=a+1
        faces.append((a,b,layer_size+b,layer_size+a))
    mesh=bpy.data.meshes.new(name+"_Mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    coll.objects.link(obj)
    for poly in mesh.polygons:
        poly.use_smooth=True
    return obj


def aim_camera(camera, target):
    direction=(Vector(target)-camera.location).normalized()
    up=Vector((0,1,0))
    right=direction.cross(up)
    if right.length < 1e-6:
        up=Vector((0,0,1)); right=direction.cross(up)
    right.normalize()
    real_up=right.cross(direction).normalized()
    camera.rotation_euler=Matrix((right,real_up,-direction)).transposed().to_quaternion().to_euler()


def render_view(name, location, target, path, ortho=False, ortho_scale=3.8):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location=location
    aim_camera(cam,target)
    data.type="ORTHO" if ortho else "PERSP"
    if ortho:
        data.ortho_scale=ortho_scale
    else:
        data.lens=52
    bpy.context.scene.camera=cam
    bpy.context.scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True)


def make_stage(stage_coll, target):
    floor_mat=material("Review | charcoal forest studio",(0.075,0.095,0.080),1.0)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,-0.025,0))
    floor=bpy.context.object
    floor.rotation_euler[0]=math.radians(90)
    floor.name="Review | ground"
    assign=floor.data.materials.append(floor_mat)
    for old in list(floor.users_collection):
        old.objects.unlink(floor)
    stage_coll.objects.link(floor)

    world=bpy.data.worlds.new("Thornhelm | soft forest studio")
    world.use_nodes=True
    world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.06,0.085,0.075,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.32
    bpy.context.scene.world=world

    def area(name,loc,power,color,size):
        data=bpy.data.lights.new(name,"AREA")
        data.energy=power; data.color=color; data.shape="DISK"; data.size=size
        obj=bpy.data.objects.new(name,data); stage_coll.objects.link(obj)
        obj.location=loc
        obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    area("Key | warm canopy",(3.2,4.8,3.8),1050,(1.0,0.84,0.68),5.0)
    area("Fill | cool forest",(-3.5,3.0,1.5),650,(0.62,0.78,0.70),5.5)
    area("Rim | leaf edge",(0.0,4.5,-4.2),950,(0.70,0.84,0.66),4.5)
    area("Face | soft bounce",(0.0,2.8,4.8),180,(1.0,0.90,0.78),3.0)


def main():
    args=parse_args()
    source=Path(args.source_glb).resolve()
    output=Path(args.output_dir).resolve()
    output.mkdir(parents=True,exist_ok=True)
    if not source.is_file() or source.stat().st_size < 1000000:
        raise RuntimeError("CC0 source GLB is missing or unexpectedly small")

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(source))
    imported=[obj for obj in bpy.context.selected_objects if obj.type=="MESH"]
    if not imported:
        imported=[obj for obj in bpy.context.scene.objects if obj.type=="MESH"]
    if not imported:
        raise RuntimeError("The source GLB imported without mesh objects")

    # Parent the downloaded, editable source under an identity root.
    root=bpy.data.objects.new("Thornhelm_Root",None)
    root.empty_display_type="PLAIN_AXES"
    root.empty_display_size=0.20
    bpy.context.scene.collection.objects.link(root)
    for obj in imported:
        # glTF imports may place meshes beneath transformed empty nodes. Preserve
        # their evaluated world matrices before moving them under our clean root.
        world_matrix=obj.matrix_world.copy()
        obj.parent=root
        obj.matrix_parent_inverse=root.matrix_world.inverted()
        obj.matrix_world=world_matrix

    # Detect whether Blender imported the GLB as Z-up or Y-up. The longest
    # dimension is the deer height; convert it to the project's +Y-up contract.
    bpy.context.view_layer.update()
    mins,maxs,dims=bounds_for(imported)
    vertical_axis=max(range(3),key=lambda i:dims[i])
    if vertical_axis==2:
        root.rotation_euler[0]=math.radians(-90)
    elif vertical_axis==0:
        root.rotation_euler[1]=math.radians(90)
    bpy.context.view_layer.update()
    mins,maxs,dims=bounds_for(imported)

    # Align the long horizontal body axis with +Z. The high head/antler-root
    # region identifies which end is forward.
    horizontal_long_axis=0 if dims.x>=dims.z else 2
    head_axis_values=[]
    for obj in imported:
        if obj.type=="MESH":
            for v in obj.data.vertices:
                p=obj.matrix_world @ v.co
                if p.y > mins.y + dims.y*0.58 and p.y < mins.y + dims.y*0.84:
                    head_axis_values.append(p.x if horizontal_long_axis==0 else p.z)
    head_axis_center=(sum(head_axis_values)/len(head_axis_values)) if head_axis_values else 1.0
    head_sign=1 if head_axis_center>=0 else -1
    if horizontal_long_axis==0:
        # +X head direction becomes +Z with a -90 degree yaw.
        root.rotation_euler[1]=math.radians(-90 if head_sign>0 else 90)
    elif head_sign<0:
        # Source already uses Z as the long axis, but its head points toward -Z.
        root.rotation_euler[1]=math.radians(180)
    bpy.context.view_layer.update()
    mins,maxs,dims=bounds_for(imported)

    # Place the source on the ground and centre its footprint, preserving real scale.
    root.location.x -= (mins.x+maxs.x)*0.5
    root.location.y -= mins.y
    root.location.z -= (mins.z+maxs.z)*0.5
    bpy.context.view_layer.update()
    mins,maxs,dims=bounds_for(imported)
    if abs(dims.y-1.70)>0.25:
        raise RuntimeError(f"Unexpected imported deer height after axis conversion: {dims.y:.3f} m")

    # Keep the imported CC0 source untouched. Stage 1 sculpts a separate high-resolution duplicate.
    source_coll=make_collection("SOURCE | original high-detail CC0 deer")
    export_coll=make_collection("EXPORT | optimized Thornhelm LOD0")
    detail_coll=make_collection("THORNHELM | living roots and leaves")
    stage_coll=make_collection("REVIEW | lighting and stage")
    for obj in imported:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        source_coll.objects.link(obj)
        obj.hide_render=True
        obj.hide_set(True)

    source_for_lod=imported
    if args.stage1_silhouette_only:
        sculpt_coll=make_collection("SCULPT | Thornhelm anatomical silhouette V1")
        sculpted=[]
        for source_obj in imported:
            sculpt=source_obj.copy()
            sculpt.data=source_obj.data.copy()
            sculpt.name=source_obj.name+" | Thornhelm silhouette V1"
            sculpt_coll.objects.link(sculpt)
            source_world=source_obj.matrix_world.copy()
            sculpt.parent=root
            sculpt.matrix_parent_inverse=root.matrix_world.inverted()
            sculpt.matrix_world=source_world
            sculpt.hide_render=False
            sculpt.hide_set(False)
            sculpted.append(sculpt)

        def bell(value, center, spread):
            return math.exp(-0.5*((value-center)/spread)**2)

        # Restrained anatomical blockout pass on the high-resolution duplicate:
        # widen the forequarter/shoulder and haunch masses, deepen the lower chest,
        # and strengthen the neck-to-shoulder transition. Lower limbs and the
        # original antlers are deliberately left alone in this stage.
        for obj in sculpted:
            world_matrix=obj.matrix_world.copy()
            inverse_world=world_matrix.inverted()
            for vertex in obj.data.vertices:
                p=world_matrix @ vertex.co
                x,y,z=p.x,p.y,p.z
                fore_shoulder=bell(z,0.10,0.17)*bell(y,0.80,0.22)
                lower_chest=bell(z,0.08,0.15)*bell(y,0.56,0.17)
                hindquarter=bell(z,-0.53,0.18)*bell(y,0.75,0.24)
                neck_transition=bell(z,0.34,0.13)*bell(y,1.11,0.18)
                new_x=x*(1.0+0.095*fore_shoulder+0.075*hindquarter+0.035*neck_transition)
                new_y=y-0.032*lower_chest+0.012*fore_shoulder*bell(y,1.00,0.14)
                new_z=z+0.008*fore_shoulder
                vertex.co=inverse_world @ Vector((new_x,new_y,new_z))
            obj.data.update()
        source_for_lod=sculpted

    source_triangles=all_triangle_count(source_for_lod)
    target=max(25000,min(45000,args.lod0_target))
    detail_triangle_reserve=0 if args.stage1_silhouette_only else 6500
    base_mesh_target=max(22000,target-detail_triangle_reserve)
    ratio=base_mesh_target/max(1,source_triangles)
    low_meshes=[]
    for source_obj in source_for_lod:
        low=source_obj.copy()
        low.data=source_obj.data.copy()
        export_coll.objects.link(low)
        low.parent=root
        low.hide_render=False
        low.hide_set(False)
        dec=low.modifiers.new("LOD0 | high-to-low topology reduction","DECIMATE")
        dec.decimate_type="COLLAPSE"
        dec.ratio=ratio
        dec.use_collapse_triangulate=False
        set_active(low)
        bpy.ops.object.modifier_apply(modifier=dec.name)
        for poly in low.data.polygons:
            poly.use_smooth=True
        low_meshes.append(low)

    if args.stage1_silhouette_only:
        for obj in source_for_lod:
            obj.hide_render=True
            obj.hide_set(True)

    # Measure the updated silhouette, not the untouched source dimensions.
    mins,maxs,dims=bounds_for(low_meshes)
    width,depth,height=dims.x,dims.z,dims.y

    if not args.stage1_silhouette_only:
        # V18: attach the leaf mantle to measured dorsal surface points on the imported deer.
        # The foliage is sparse, directional and follows the actual spine, not guessed chest coordinates.
        bark=material("THORNHELM | living rootwood",(0.075,0.032,0.012),0.94)
        moss=material("THORNHELM | deep forest moss",(0.040,0.105,0.024),0.94)
        leaf_a=material("THORNHELM | forest fern",(0.075,0.19,0.040),0.82)
        leaf_b=material("THORNHELM | canopy leaf highlights",(0.19,0.31,0.070),0.85)

        source_points=[
            obj.matrix_world @ vertex.co
            for obj in imported if obj.type=="MESH"
            for vertex in obj.data.vertices
        ]

        def dorsal_y(x, z):
            x_band=width*0.075
            z_band=depth*0.045
            candidates=[
                point.y for point in source_points
                if abs(point.x-x)<=x_band
                and abs(point.z-z)<=z_band
                and height*0.43<=point.y<=height*0.78
            ]
            if candidates:
                return max(candidates)
            # Conservative fallback to the upper torso, never the chest bib.
            return height*0.69

        # The dorsal mantle runs from the rear saddle to the withers and stops before the neck.
        clusters=[-0.43,-0.26,-0.09,0.08]
        leaf_index=0
        for cluster_index, center_z in enumerate(clusters):
            for side in (-1,1):
                for j in range(3):
                    z=center_z+(j-1)*0.038
                    base_x=side*width*0.055
                    surface_y=dorsal_y(base_x,z)
                    base=(base_x,surface_y+0.010,z)
                    tip_x=side*width*(0.16+0.025*(j%2))
                    tip_y=surface_y-(0.045+0.018*((cluster_index+j)%3))
                    tip_z=z+(-0.055 if j==0 else (0.050 if j==2 else 0.018))
                    leaf_mesh(
                        f"Thornhelm | dorsal leaf cluster {leaf_index:02d}",
                        base,(tip_x,tip_y,tip_z),width*(0.085+0.012*(j%2)),
                        leaf_a if (leaf_index%4) else leaf_b,detail_coll
                    )
                    leaf_index+=1

        # The living root follows the measured top line and forks into the leaf clusters.
        dorsal_points=[]
        for z in clusters:
            y=dorsal_y(0.0,z)
            dorsal_points.append((0.0,y+0.012,z))
        tube_mesh(
            "Thornhelm | integrated dorsal root",
            dorsal_points,[0.012,0.011,0.008,0.002],bark,detail_coll,sides=10
        )
        for side in (-1,1):
            for cluster_index,z in enumerate(clusters[1:]):
                base_x=side*width*0.045
                surface_y=dorsal_y(base_x,z)
                tube_mesh(
                    f"Thornhelm | embedded flank root {side} {cluster_index}",
                    [(0.0,dorsal_y(0.0,z)+0.016,z),
                     (side*width*0.08,surface_y+0.006,z+0.035),
                     (side*width*0.12,dorsal_y(side*width*0.12,z+0.055)-0.010,z+0.055)],
                    [0.008,0.005,0.0015],bark,detail_coll,sides=8
                )

        # Small moss pockets are anchored to the measured withers surface.
        for side in (-1,1):
            moss_x=side*width*0.10
            moss_z=0.10
            moss_y=dorsal_y(moss_x,moss_z)
            clump=leaf_mesh(
                f"Thornhelm | embedded moss tuft {side}",
                (moss_x,moss_y+0.004,moss_z),
                (side*width*0.17,moss_y-0.018,moss_z-0.025),
                width*0.055,moss,detail_coll
            )

        # Rootwood wraps sit at the crown base, but the original deer antler silhouette stays visible.
        crown_y=height*0.82
        crown_z=depth*0.30
        for side in (-1,1):
            side_points=[
                point for point in source_points
                if point.x*side>width*0.035
                and height*0.79<point.y<height*0.88
                and point.z>depth*0.16
            ]
            if side_points:
                base_point=Vector((
                    sum(p.x for p in side_points)/len(side_points),
                    sum(p.y for p in side_points)/len(side_points),
                    sum(p.z for p in side_points)/len(side_points)
                ))
                root_points=[
                    tuple(base_point+Vector((side*width*0.012,0.0,-depth*0.012))),
                    tuple(base_point+Vector((side*width*0.026,height*0.035,0.0))),
                    tuple(base_point+Vector((side*width*0.040,height*0.060,depth*0.018)))
                ]
            else:
                root_points=[
                    (side*width*0.075,crown_y,crown_z),
                    (side*width*0.095,crown_y+0.035,crown_z+0.012),
                    (side*width*0.125,crown_y+0.060,crown_z+0.025)
                ]
            tube_mesh(
                f"Thornhelm | living antler-root sleeve {side}",
                root_points,[0.017,0.012,0.0018],bark,detail_coll,sides=10
            )

    # Reparent decorations and low meshes to the creature root.
    for obj in list(export_coll.objects)+list(detail_coll.objects):
        world_matrix=obj.matrix_world.copy()
        obj.parent=root
        obj.matrix_parent_inverse=root.matrix_world.inverted()
        obj.matrix_world=world_matrix
    root["wildhaven_creature"]="Thornhelm"
    root["wildhaven_forward_axis"]="+Z"
    root["wildhaven_up_axis"]="+Y"
    root["wildhaven_scale_unit"]="1 Blender unit = 1 metre"
    root["source_asset_license"]="CC0-1.0"
    root["source_asset_ai_assisted"]=True

    # Hide the original high-detail source from renders but preserve it in the blend.
    for obj in imported:
        obj.hide_render=True
        obj.hide_set(True)
    for obj in low_meshes:
        obj.hide_render=False
        obj.hide_set(False)

    preview_materials={}
    if args.stage1_silhouette_only:
        clay=material("REVIEW | neutral anatomy clay",(0.24,0.27,0.25),0.82)
        for obj in low_meshes:
            preview_materials[obj.name]=list(obj.data.materials)
            obj.data.materials.clear()
            obj.data.materials.append(clay)

    target_point=(0,height*0.52,0)
    make_stage(stage_coll,target_point)

    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=1200
    scene.render.resolution_y=1200
    scene.render.resolution_percentage=max(30,min(100,int(args.render_scale*100)))
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA"
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    if hasattr(scene,"eevee"):
        scene.eevee.use_gtao=True
        scene.eevee.gtao_distance=2.0
        scene.eevee.gtao_factor=1.25
        scene.eevee.taa_render_samples=48

    bpy.ops.object.select_all(action="DESELECT")
    for obj in low_meshes:
        obj.select_set(True)
    for obj in detail_coll.objects:
        obj.select_set(True)
    root.select_set(True)
    bpy.context.view_layer.objects.active=root

    span=max(width,depth,height)
    render_view("Review | hero three-quarter",
                (width*2.35,height*1.30,depth*1.85),target_point,
                output/"thornhelm_blockout_hero.png",False,span*1.75)
    render_view("Review | side orthographic",
                (width*3.5,height*0.55,0),target_point,
                output/"thornhelm_blockout_side.png",True,height*1.48)
    render_view("Review | front orthographic",
                (0,height*0.75,depth*3.6),target_point,
                output/"thornhelm_blockout_front.png",True,height*1.48)
    render_view("Review | rear orthographic",
                (0,height*0.75,-depth*3.6),target_point,
                output/"thornhelm_blockout_back.png",True,height*1.48)

    if args.stage1_silhouette_only:
        for obj in low_meshes:
            obj.data.materials.clear()
            for mat in preview_materials[obj.name]:
                obj.data.materials.append(mat)

    # Export only optimized meshes and guardian accents, never the 745k source duplicate.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in low_meshes:
        obj.select_set(True)
    for obj in detail_coll.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=low_meshes[0]
    glb_path=output/"thornhelm_blockout.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),export_format="GLB",use_selection=True,
        export_yup=False,export_apply=True,export_image_format="AUTO"
    )

    # Pack all source and generated images into the editable Blender file.
    for image in bpy.data.images:
        try:
            image.pack()
        except Exception:
            pass
    blend_path=output/"thornhelm_blockout.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    export_triangles=all_triangle_count(low_meshes+[o for o in detail_coll.objects if o.type=="MESH"])
    stage1_note=(
        "Stage 1 silhouette pass: a separate high-resolution duplicate received smooth, restrained "
        "forequarter/shoulder and hindquarter volume adjustments plus a subtle lower-chest depth change. "
        "The untouched CC0 source remains preserved in the editable Blender file. Nature accessories "
        "were intentionally omitted so the anatomical silhouette can be reviewed without visual clutter."
    )
    v18_note=(
        "V18 retains the high-detail CC0 deer as the anatomical source, attaches a broken leaf mantle to "
        "measured dorsal surface points, integrates short root growth into the spine and antler bases, and "
        "tightens the four review cameras. The editable source and packed PBR maps remain preserved. "
        "The model is static and has no rig or animation yet. Visual approval remains required before "
        "rigging or game integration."
    )
    manifest={
        "asset":"Thornhelm — CC0 high-detail deer base adaptation",
        "pipeline_version":"THORNHELM_STAGE1_SILHOUETTE_V1" if args.stage1_silhouette_only else "V18_DORSAL_MANTLE_AND_ANTLER_ROOT_INTEGRATION",
        "stage":"STAGE_1_ANATOMICAL_SILHOUETTE_REVIEW" if args.stage1_silhouette_only else "PART_7_INTEGRATED_NATURE_GUARDIAN_VISUAL_REVIEW",
        "status":"generated_review_required",
        "not_final_art":True,
        "source_asset":SOURCE_ASSET,
        "source_mesh_count":len(imported),
        "source_triangle_count":source_triangles,
        "source_dimensions_m":{"x":round(width,4),"y":round(height,4),"z":round(depth,4)},
        "lod0_triangle_target":{"min":25000,"max":45000,"target":target,"base_mesh_target":base_mesh_target,"detail_triangle_reserve":detail_triangle_reserve},
        "triangle_count":export_triangles,
        "mesh_object_count":len(low_meshes)+len([o for o in detail_coll.objects if o.type=="MESH"]),
        "material_count":len({m.name for o in low_meshes+[x for x in detail_coll.objects if x.type=="MESH"] for m in o.data.materials if m}),
        "texture_preservation":"Original CC0 4K PBR textures retained on the optimized deer mesh; review renders use neutral clay for silhouette inspection",
        "silhouette_adjustments":{
            "applied":bool(args.stage1_silhouette_only),
            "method":"Smooth Gaussian vertex-space deformation on a separate high-resolution duplicate",
            "forequarter_shoulder_width_peak":1.095,
            "hindquarter_width_peak":1.075,
            "neck_transition_width_peak":1.035,
            "lower_chest_depth_change_m":0.032,
            "original_cc0_source_preserved":True,
            "fantasy_accessories_omitted":bool(args.stage1_silhouette_only)
        },
        "rigging":{"present":False,"animation_clips":[],"next_step":"Approve anatomical silhouette before adding fantasy armor, then build the quadruped deformation rig in its planned stage"},
        "coordinate_contract":{"up":"+Y","forward":"+Z","unit":"metre"},
        "glb":{"file":glb_path.name,"bytes":glb_path.stat().st_size,"valid_magic":glb_path.read_bytes()[:4]==b"glTF"},
        "blend":{"file":blend_path.name,"bytes":blend_path.stat().st_size},
        "renders":["thornhelm_blockout_hero.png","thornhelm_blockout_front.png","thornhelm_blockout_side.png","thornhelm_blockout_back.png"],
        "review_gate":"Accept four-view deer anatomy and body proportions before moving to head refinement or any wood, leaf, moss, PBR or rig work" if args.stage1_silhouette_only else "dorsal_leaves_touch_measured_back_surface_no_chest_floating_details_crown_roots_follow_antler_bases_and_close_review_framing",
        "quality_note":stage1_note if args.stage1_silhouette_only else v18_note
    }
    (output/"thornhelm_blockout_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
    print("THORNHELM_V17_MANIFEST="+json.dumps(manifest,ensure_ascii=False))


if __name__=="__main__":
    main()
