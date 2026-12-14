#!/usr/bin/env python3
"""
Headless Blender Cycles PBR Studio Photographer for Sculta-built .glb assets.
Imports the EXACT watertight .glb exported by Sculta (Watch Cars or Stadium Arena),
applies crisp automotive clearcoat & auto-smooth normals, balanced softbox lighting,
LED-only selective fog-glow bloom, and renders clean studio PBR PNGs!

Usage:
  blender --background --python tools/sculta/render_glb_studio.py -- --batch jobs.json [--threads N]
  blender --background --python tools/sculta/render_glb_studio.py -- --arena <arena.glb> <out_iso.png> [res_x] [res_y] [samples]
"""

import bpy
import json
import math
import sys
from mathutils import Vector


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def enhance_car_materials(faceted=False):
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            is_body = "body" in obj.name.lower()
            use_smooth = not (faceted and is_body)
            mesh = obj.data
            if hasattr(mesh, "polygons"):
                for poly in mesh.polygons:
                    poly.use_smooth = use_smooth
            if hasattr(mesh, "use_auto_smooth"):
                mesh.use_auto_smooth = use_smooth
                mesh.auto_smooth_angle = math.radians(38.0)

    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        lname = mat.name.lower()
        if "paint_primary" in lname or "paint_secondary" in lname or "alloy_rim" in lname:
            if "Coat Weight" in bsdf.inputs:
                bsdf.inputs["Coat Weight"].default_value = 0.72
            if "Coat Roughness" in bsdf.inputs:
                bsdf.inputs["Coat Roughness"].default_value = 0.08
        elif "cockpit_glass" in lname:
            if "Coat Weight" in bsdf.inputs:
                bsdf.inputs["Coat Weight"].default_value = 1.0
            if "Coat Roughness" in bsdf.inputs:
                bsdf.inputs["Coat Roughness"].default_value = 0.02
            bsdf.inputs["Roughness"].default_value = 0.04
            if "dome" in lname:
                if "Transmission Weight" in bsdf.inputs:
                    bsdf.inputs["Transmission Weight"].default_value = 0.78
                if "IOR" in bsdf.inputs:
                    bsdf.inputs["IOR"].default_value = 1.45
                if "Alpha" in bsdf.inputs:
                    bsdf.inputs["Alpha"].default_value = 0.34
        elif "led_accent" in lname or "led_tail" in lname:
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = max(bsdf.inputs["Emission Strength"].default_value, 5.8)


def make_mat(name, color, metallic=0.2, roughness=0.3, emission=None, em_strength=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and em_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = em_strength
    return m


def setup_compositor(scene, glare_threshold=3.2):
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()

    rl = tree.nodes.new(type="CompositorNodeRLayers")
    glare = tree.nodes.new(type="CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "MEDIUM"
    glare.threshold = glare_threshold
    glare.size = 6
    glare.mix = -0.30

    comp = tree.nodes.new(type="CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], comp.inputs["Image"])


def configure_cycles(scene, res_x, res_y, samples, threads=0):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 3
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_direct = 7.0
    scene.cycles.sample_clamp_indirect = 2.5
    if threads > 0:
        scene.render.threads_mode = "FIXED"
        scene.render.threads = threads
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    transforms = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
    scene.view_settings.view_transform = "AgX" if "AgX" in transforms else "Filmic"
    scene.view_settings.exposure = 0.22


def add_area(name, loc, target, energy, size_x, size_y, color):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_x
    ld.size_y = size_y
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - lo.location).to_track_quat("-Z", "Y").to_euler()


def setup_car_studio(accent, res_x, res_y, samples, threads=0):
    scene = bpy.context.scene
    configure_cycles(scene, res_x, res_y, samples, threads=threads)

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.042, 0.064, 0.095, 1.0)
    bg.inputs["Strength"].default_value = 0.90

    # Smooth dark blueprint studio floor (gentle sheen, zero noisy speckles)
    floor_mat = make_mat("StudioFloor", (0.028, 0.044, 0.068), metallic=0.22, roughness=0.22)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=24.0, depth=0.1, location=(0, 0, -0.05))
    bpy.context.active_object.data.materials.append(floor_mat)

    # Subtle glowing turntable halo ring
    ring_mat = make_mat("TurntableRing", accent, metallic=0.1, roughness=0.2, emission=accent, em_strength=1.4)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=2.66, minor_radius=0.011, major_segments=72, minor_segments=8, location=(0, 0, 0.008)
    )
    bpy.context.active_object.data.materials.append(ring_mat)

    # Balanced automotive softboxes (large & smooth so chrome doesn't blow out highlights!)
    add_area("OverheadStrip", (0.0, 0.0, 5.2), (0, 0, 0.55), energy=300.0, size_x=4.6, size_y=6.8, color=(0.95, 0.98, 1.0))
    add_area("FrontKey", (4.6, -4.8, 2.7), (0, -0.2, 0.52), energy=320.0, size_x=4.2, size_y=2.6, color=(1.0, 0.98, 0.95))
    add_area("BackRim", (-4.8, 3.8, 2.6), (0, 0.2, 0.65), energy=360.0, size_x=4.2, size_y=2.2, color=(0.76, 0.90, 1.0))
    add_area("SideFill", (5.2, 1.0, 1.6), (0, 0, 0.52), energy=200.0, size_x=4.6, size_y=1.8, color=(0.82, 0.90, 1.0))

    # Heroic automotive front-left 3/4 perspective camera matching all 13 concept art cards!
    cdata = bpy.data.cameras.new("HeroCam")
    cdata.lens = 50.0
    cdata.clip_end = 100.0
    cam = bpy.data.objects.new("HeroCam", cdata)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((4.90, -5.00, 1.88))
    cam.rotation_euler = (Vector((0.0, 0.06, 0.58)) - cam.location).to_track_quat("-Z", "Y").to_euler()

    setup_compositor(scene, glare_threshold=3.2)


def render_car(in_glb, out_png, accent, res_x=720, res_y=500, samples=26, faceted=False, threads=0):
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=in_glb)

    min_z = 1e9
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            for v in obj.bound_box:
                wz = (obj.matrix_world @ Vector(v)).z
                if wz < min_z:
                    min_z = wz
    if min_z < 1e8 and abs(min_z) > 1e-4:
        for obj in bpy.context.scene.objects:
            if obj.parent is None:
                obj.location.z -= min_z

    enhance_car_materials(faceted=faceted)
    setup_car_studio(accent, res_x, res_y, samples, threads=threads)

    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


def render_arena(in_glb, out_png, res_x=1400, res_y=860, samples=30, threads=0):
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=in_glb)

    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        lname = mat.name.lower()
        if "neon_cyan" in lname or "neon_gold" in lname or "neon_purple" in lname:
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 4.2
        elif "barrier_glass" in lname:
            if "Alpha" in bsdf.inputs:
                bsdf.inputs["Alpha"].default_value = 0.34
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 1.6

    scene = bpy.context.scene
    configure_cycles(scene, res_x, res_y, samples, threads=threads)
    scene.view_settings.exposure = 0.35

    world = bpy.data.worlds.new("ArenaWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.018, 0.030, 0.056, 1.0)
    bg.inputs["Strength"].default_value = 0.85

    # Vast dark tech void sea below stadium
    sea_mat = make_mat("StadiumBase", (0.014, 0.022, 0.040), metallic=0.25, roughness=0.32)
    bpy.ops.mesh.primitive_plane_add(size=300.0, location=(0, -14, -1.0))
    bpy.context.active_object.data.materials.append(sea_mat)

    add_area("StadiumSun", (28.0, -30.0, 48.0), (0, -12, 0), energy=180000.0, size_x=34.0, size_y=34.0, color=(0.90, 0.95, 1.0))
    add_area("StadiumRim", (-36.0, 26.0, 32.0), (0, -8, 2), energy=90000.0, size_x=28.0, size_y=18.0, color=(0.65, 0.85, 1.0))

    cdata = bpy.data.cameras.new("ArenaCam")
    cdata.lens = 36.0
    cdata.clip_end = 400.0
    cam = bpy.data.objects.new("ArenaCam", cdata)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((44.0, -76.0, 38.0))
    cam.rotation_euler = (Vector((0.0, -12.0, 1.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()

    setup_compositor(scene, glare_threshold=2.2)
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv
    if "--" not in argv:
        raise SystemExit("Usage: -- --batch jobs.json [--threads N] | --arena <in.glb> <out.png> [rx] [ry] [samples]")
    args = argv[argv.index("--") + 1 :]
    threads = 0
    if "--threads" in args:
        idx = args.index("--threads")
        threads = int(args[idx + 1])
        args = args[:idx] + args[idx + 2 :]

    if args[0] == "--batch":
        with open(args[1], "r", encoding="utf-8") as f:
            jobs = json.load(f)
        for job in jobs:
            render_car(
                job["glb"],
                job["png"],
                tuple(job["accent"]),
                job.get("res_x", 720),
                job.get("res_y", 500),
                job.get("samples", 26),
                job.get("faceted", False),
                threads=threads,
            )
    elif args[0] == "--arena":
        render_arena(
            args[1],
            args[2],
            int(args[3]) if len(args) > 3 else 1400,
            int(args[4]) if len(args) > 4 else 860,
            int(args[5]) if len(args) > 5 else 30,
            threads=threads,
        )
    else:
        render_car(
            args[0],
            args[1],
            tuple(float(x) for x in args[2].split(",")),
            int(args[3]) if len(args) > 3 else 720,
            int(args[4]) if len(args) > 4 else 500,
            int(args[5]) if len(args) > 5 else 26,
            (args[6].lower() == "true") if len(args) > 6 else False,
            threads=threads,
        )


if __name__ == "__main__":
    main()
