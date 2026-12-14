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


def enable_gpu_cycles(scene):
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs is None:
        return False
    cprefs = prefs.preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            cprefs.compute_device_type = backend
            cprefs.get_devices()
            gpu_found = False
            for d in cprefs.devices:
                if d.type == backend:
                    d.use = True
                    gpu_found = True
                else:
                    d.use = False
            if gpu_found:
                scene.cycles.device = "GPU"
                try:
                    scene.cycles.use_denoising = True
                    denoisers = [i.identifier for i in scene.cycles.bl_rna.properties["denoiser"].enum_items]
                    if backend == "OPTIX" and "OPTIX" in denoisers:
                        scene.cycles.denoiser = "OPTIX"
                    elif "OPENIMAGEDENOISE" in denoisers:
                        scene.cycles.denoiser = "OPENIMAGEDENOISE"
                except Exception:
                    pass
                print(f"[Cycles] Enabled GPU backend: {backend} (denoising={scene.cycles.use_denoising})")
                return True
        except Exception:
            continue
    return False


def configure_cycles(scene, res_x, res_y, samples, threads=0, use_gpu=False):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.018 if use_gpu else 0.025
    scene.cycles.use_denoising = False
    if use_gpu:
        enable_gpu_cycles(scene)
    else:
        try:
            denoisers = [i.identifier for i in scene.cycles.bl_rna.properties["denoiser"].enum_items]
            if "OPENIMAGEDENOISE" in denoisers:
                scene.cycles.use_denoising = True
                scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
    scene.cycles.max_bounces = 6 if use_gpu else 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 3
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_direct = 7.0
    scene.cycles.sample_clamp_indirect = 2.5
    if threads > 0 and not use_gpu:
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


def setup_car_studio(accent, res_x, res_y, samples, threads=0, use_gpu=False, cam_scale=1.0):
    scene = bpy.context.scene
    configure_cycles(scene, res_x, res_y, samples, threads=threads, use_gpu=use_gpu)
    scene.cycles.sample_clamp_direct = 5.0
    scene.cycles.sample_clamp_indirect = 2.0
    scene.view_settings.exposure = 0.28

    # Procedural Automotive Cyclorama Studio Dome (silky overhead light bands + dark blueprint walls -> ZERO firefly grain!)
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])

    # ColorRamp along Z creates dark blueprint horizon -> crisp bright studio softbox reflection strip overhead!
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.00
    cr.elements[0].color = (0.04, 0.06, 0.09, 1.0)
    cr.elements[1].position = 0.20
    cr.elements[1].color = (0.14, 0.20, 0.28, 1.0)
    e2 = cr.elements.new(0.42)
    e2.color = (0.85, 0.92, 1.00, 1.0)
    e3 = cr.elements.new(0.68)
    e3.color = (0.18, 0.24, 0.34, 1.0)
    e4 = cr.elements.new(0.92)
    e4.color = (1.65, 1.75, 1.90, 1.0)

    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])

    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.25
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])

    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Smooth matte-satin dark blueprint studio floor (clean soft reflection, zero harsh grain)
    floor_mat = make_mat("StudioFloor", (0.032, 0.050, 0.076), metallic=0.18, roughness=0.26)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=26.0 * cam_scale, depth=0.1, location=(0, 0, -0.05))
    bpy.context.active_object.data.materials.append(floor_mat)

    # Subtle glowing turntable halo ring
    ring_mat = make_mat("TurntableRing", accent, metallic=0.1, roughness=0.2, emission=accent, em_strength=1.2)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=2.62 * cam_scale, minor_radius=0.010 * cam_scale, major_segments=72, minor_segments=8, location=(0, 0, 0.008)
    )
    bpy.context.active_object.data.materials.append(ring_mat)

    # Single broad gentle key light for crisp contact shadow & sculptural shading
    add_area(
        "SoftKey",
        (4.8 * cam_scale, -5.2 * cam_scale, 4.2 * cam_scale),
        (0, -0.1 * cam_scale, 0.50 * cam_scale),
        energy=180.0 * (cam_scale ** 2),
        size_x=6.0 * cam_scale,
        size_y=5.0 * cam_scale,
        color=(1.0, 0.99, 0.97),
    )

    # Heroic automotive front-left 3/4 perspective camera matching all 13 concept art cards!
    cdata = bpy.data.cameras.new("HeroCam")
    cdata.lens = 52.0
    cdata.clip_end = 200.0
    cam = bpy.data.objects.new("HeroCam", cdata)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((4.85 * cam_scale, -4.95 * cam_scale, 1.80 * cam_scale))
    cam.rotation_euler = (Vector((0.0, 0.04 * cam_scale, 0.56 * cam_scale)) - cam.location).to_track_quat("-Z", "Y").to_euler()

    try:
        setup_compositor(scene, glare_threshold=3.6)
    except Exception:
        pass


def render_car(in_glb, out_png, accent, res_x=720, res_y=500, samples=26, faceted=False, threads=0, use_gpu=False):
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=in_glb)

    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    found_mesh = False
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            found_mesh = True
            for v in obj.bound_box:
                wv = obj.matrix_world @ Vector(v)
                min_v.x = min(min_v.x, wv.x)
                min_v.y = min(min_v.y, wv.y)
                min_v.z = min(min_v.z, wv.z)
                max_v.x = max(max_v.x, wv.x)
                max_v.y = max(max_v.y, wv.y)
                max_v.z = max(max_v.z, wv.z)

    cam_scale = 1.0
    if found_mesh:
        cx = 0.5 * (min_v.x + max_v.x)
        cy = 0.5 * (min_v.y + max_v.y)
        for obj in bpy.context.scene.objects:
            if obj.parent is None:
                obj.location.x -= cx
                obj.location.y -= cy
                obj.location.z -= min_v.z
        longest = max(max_v.x - min_v.x, max_v.y - min_v.y, 1.0)
        cam_scale = max(0.5, longest / 4.25)

    enhance_car_materials(faceted=faceted)
    setup_car_studio(accent, res_x, res_y, samples, threads=threads, use_gpu=use_gpu, cam_scale=cam_scale)

    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


def render_arena(in_glb, out_png, res_x=1400, res_y=860, samples=30, threads=0, use_gpu=False):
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
    configure_cycles(scene, res_x, res_y, samples, threads=threads, use_gpu=use_gpu)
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

    try:
        setup_compositor(scene, glare_threshold=2.2)
    except Exception:
        pass
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv
    if "--" not in argv:
        raise SystemExit("Usage: -- [--gpu] [--threads N] --batch jobs.json | --arena <in.glb> <out.png> [rx] [ry] [samples]")
    args = argv[argv.index("--") + 1 :]
    threads = 0
    use_gpu = False
    if "--gpu" in args:
        use_gpu = True
        args.remove("--gpu")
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
                use_gpu=use_gpu,
            )
    elif args[0] == "--arena":
        render_arena(
            args[1],
            args[2],
            int(args[3]) if len(args) > 3 else 1400,
            int(args[4]) if len(args) > 4 else 860,
            int(args[5]) if len(args) > 5 else 30,
            threads=threads,
            use_gpu=use_gpu,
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
            use_gpu=use_gpu,
        )


if __name__ == "__main__":
    main()
