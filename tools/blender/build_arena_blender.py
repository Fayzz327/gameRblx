#!/usr/bin/env python3
"""
gameRblx — Native Blender 4.x Procedural 3D Builder & Cycles PBR Photographer
for the Watch Car Grand Battle Stadium Arena & AFK Watch Charging Plaza.

Builds a detailed, Roblox-ready modular .glb stadium matching the exact
gameplay coordinates of src/shared/Assets/ArenaMapBuilder.luau, and renders
cinematic Aerial Hero + Ground-Level Track POV views (supports --gpu OPTIX/CUDA
on Google Colab G4 GPU as well as CPU Cycles locally).

Usage:
  blender --background --python-exit-code 1 --python tools/blender/build_arena_blender.py -- \
    --glb assets/3d/map/watch_car_arena.glb \
    --hero docs/renders/sculta_arena_pbr.png \
    --pov docs/renders/blender_arena_track_pov.png \
    [--gpu] [--res 1440x860] [--samples 32]
"""

import bpy
import bmesh
import math
import os
import sys
from mathutils import Euler, Matrix, Vector


# ---------------------------------------------------------------------------
# Scene & Material Utilities
# ---------------------------------------------------------------------------

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pbr_mat(
    name,
    color,
    metallic=0.25,
    roughness=0.35,
    emission=None,
    em_strength=0.0,
    coat=0.0,
    alpha=1.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emission is not None and em_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = em_strength
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    return mat


def create_materials():
    return {
        "asphalt_dark": make_pbr_mat("Arena_Asphalt_Dark", (0.045, 0.058, 0.082), metallic=0.18, roughness=0.42),
        "track_mid": make_pbr_mat("Arena_Track_Mid", (0.085, 0.110, 0.155), metallic=0.32, roughness=0.30, coat=0.25),
        "titanium": make_pbr_mat("Stadium_Titanium", (0.19, 0.23, 0.30), metallic=0.78, roughness=0.28, coat=0.20),
        "titanium_dark": make_pbr_mat("Stadium_Titanium_Dark", (0.09, 0.115, 0.16), metallic=0.68, roughness=0.34),
        "steel_bright": make_pbr_mat("Stadium_Steel_Bright", (0.48, 0.54, 0.64), metallic=0.88, roughness=0.22),
        "gold_metal": make_pbr_mat("Watch_Gold_Metal", (0.85, 0.64, 0.22), metallic=0.92, roughness=0.20, coat=0.35),
        "curb_red": make_pbr_mat("Track_Curb_Red", (0.78, 0.14, 0.16), metallic=0.15, roughness=0.38),
        "curb_white": make_pbr_mat("Track_Curb_White", (0.84, 0.88, 0.94), metallic=0.12, roughness=0.34),
        "seat_navy": make_pbr_mat("Grandstand_Seats", (0.06, 0.09, 0.16), metallic=0.18, roughness=0.52),
        "neon_cyan": make_pbr_mat(
            "Neon_Cyan", (0.08, 0.86, 1.0), metallic=0.1, roughness=0.15, emission=(0.08, 0.86, 1.0), em_strength=5.0
        ),
        "neon_gold": make_pbr_mat(
            "Neon_Gold", (1.0, 0.72, 0.14), metallic=0.1, roughness=0.15, emission=(1.0, 0.72, 0.14), em_strength=4.6
        ),
        "neon_magenta": make_pbr_mat(
            "Neon_Magenta", (0.76, 0.24, 1.0), metallic=0.1, roughness=0.12, emission=(0.76, 0.24, 1.0), em_strength=5.6
        ),
        "neon_white": make_pbr_mat(
            "Floodlight_White", (0.95, 0.98, 1.0), metallic=0.05, roughness=0.10, emission=(0.95, 0.98, 1.0), em_strength=8.5
        ),
        "barrier_glass": make_pbr_mat(
            "Energy_Barrier_Glass",
            (0.12, 0.66, 0.98),
            metallic=0.10,
            roughness=0.08,
            emission=(0.08, 0.52, 0.86),
            em_strength=0.9,
            coat=0.8,
            alpha=0.28,
        ),
    }


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def add_mesh_obj(name, bm, mat, col, smooth=False):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj


def bm_add_box(bm, size, loc=(0, 0, 0), rot_deg=(0, 0, 0), bevel_w=0.0):
    mat_t = (
        Matrix.Translation(Vector(loc))
        @ Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
        @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    )
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat_t)
    if bevel_w > 0.0:
        verts = ret["verts"]
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=2, affect="EDGES", clamp_overlap=True)
    return ret["verts"]


def bm_add_cyl(bm, r_top, r_bot, height, segs=32, loc=(0, 0, 0), rot_deg=(0, 0, 0)):
    mat_t = (
        Matrix.Translation(Vector(loc))
        @ Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    )
    ret = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r_bot,
        radius2=r_top,
        depth=height,
        matrix=mat_t,
    )
    return ret["verts"]


def bm_add_ring_band(bm, r_inner, r_outer, z_bot, z_top, segs=64, loc=(0, 0, 0), rot_z_deg=0.0):
    cx, cy, cz = loc
    rot = math.radians(rot_z_deg)
    ring_vb_in, ring_vb_out, ring_vt_in, ring_vt_out = [], [], [], []
    for i in range(segs):
        a = rot + (2.0 * math.pi * i) / segs
        ca, sa = math.cos(a), math.sin(a)
        ring_vb_in.append(bm.verts.new((cx + r_inner * ca, cy + r_inner * sa, cz + z_bot)))
        ring_vb_out.append(bm.verts.new((cx + r_outer * ca, cy + r_outer * sa, cz + z_bot)))
        ring_vt_in.append(bm.verts.new((cx + r_inner * ca, cy + r_inner * sa, cz + z_top)))
        ring_vt_out.append(bm.verts.new((cx + r_outer * ca, cy + r_outer * sa, cz + z_top)))
    for i in range(segs):
        j = (i + 1) % segs
        # Top, bottom, outer, inner quads
        bm.faces.new((ring_vt_in[i], ring_vt_out[i], ring_vt_out[j], ring_vt_in[j]))
        bm.faces.new((ring_vb_out[i], ring_vb_in[i], ring_vb_in[j], ring_vb_out[j]))
        bm.faces.new((ring_vb_out[i], ring_vb_out[j], ring_vt_out[j], ring_vt_out[i]))
        bm.faces.new((ring_vt_in[i], ring_vt_in[j], ring_vb_in[j], ring_vb_in[i]))


def bm_add_prism_extrude(bm, pts_2d, z0, z1, loc=(0, 0, 0), rot_deg=(0, 0, 0)):
    mat_t = (
        Matrix.Translation(Vector(loc))
        @ Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix().to_4x4()
    )
    bot = [bm.verts.new(mat_t @ Vector((x, y, z0))) for (x, y) in pts_2d]
    top = [bm.verts.new(mat_t @ Vector((x, y, z1))) for (x, y) in pts_2d]
    n = len(pts_2d)
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))


def bm_add_swept_tube(bm, points, radius_x, radius_z, segs=8):
    """Sweep a rectangular/octagonal structural profile along a 3D centerline curve."""
    rings = []
    n_pts = len(points)
    for idx, p in enumerate(points):
        if idx == 0:
            tangent = (points[1] - points[0]).normalized()
        elif idx == n_pts - 1:
            tangent = (points[-1] - points[-2]).normalized()
        else:
            tangent = (points[idx + 1] - points[idx - 1]).normalized()
        up_ref = Vector((0, 0, 1))
        if abs(tangent.dot(up_ref)) > 0.94:
            up_ref = Vector((1, 0, 0))
        side = tangent.cross(up_ref).normalized()
        up = side.cross(tangent).normalized()

        ring = []
        for s in range(segs):
            ang = (2.0 * math.pi * s) / segs + math.pi / segs
            v = p + side * (math.cos(ang) * radius_x) + up * (math.sin(ang) * radius_z)
            ring.append(bm.verts.new(v))
        rings.append(ring)

    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for i in range(n_pts - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))


# ---------------------------------------------------------------------------
# Stadium & AFK Watch Plaza Builders
# ---------------------------------------------------------------------------

def build_watch_car_stadium(mats):
    root_col = make_collection("WatchCar_GrandStadium_Map")

    # =========================================================================
    # 1. MAIN ARENA DECK, FOUNDATION PLINTH & WATCH-DIAL FLOOR INLAYS
    # =========================================================================
    c_deck = make_collection("01_Arena_Deck", root_col)

    bm_plinth = bmesh.new()
    # Stepped octagonal mega-foundation plinth below stadium (R=35.5m)
    bm_add_cyl(bm_plinth, 34.5, 36.2, 1.8, segs=8, loc=(0, 0, -1.35), rot_deg=(0, 0, 22.5))
    # Main dark asphalt battle octagon (R=26.6m, top at Z=0.0)
    bm_add_cyl(bm_plinth, 26.6, 26.8, 0.9, segs=8, loc=(0, 0, -0.45), rot_deg=(0, 0, 22.5))
    add_mesh_obj("Arena_Base_Deck", bm_plinth, mats["asphalt_dark"], c_deck)

    bm_mid = bmesh.new()
    # Recessed brushed-steel inner combat zone deck (R=19.8m)
    bm_add_cyl(bm_mid, 19.6, 19.8, 0.08, segs=8, loc=(0, 0, 0.02), rot_deg=(0, 0, 22.5))
    # Center sculpted Watch-Gear Hub medallion (R=6.2m)
    bm_add_cyl(bm_mid, 6.0, 6.3, 0.10, segs=24, loc=(0, 0, 0.04))
    # 24 Gear Teeth around center hub (R=6.2 -> 7.1m)
    for i in range(24):
        ang = (360.0 * i) / 24.0
        rad = math.radians(ang)
        gx, gy = math.cos(rad) * 6.55, math.sin(rad) * 6.55
        bm_add_box(bm_mid, (0.95, 0.58, 0.09), loc=(gx, gy, 0.045), rot_deg=(0, 0, ang), bevel_w=0.03)
    add_mesh_obj("Arena_Track_Inlay", bm_mid, mats["track_mid"], c_deck)

    # Glowing Watch-Dial Floor Rings & Radial Spokes (Cyan + Gold)
    bm_neon_c = bmesh.new()
    bm_add_ring_band(bm_neon_c, 2.2, 2.55, 0.05, 0.11, segs=48)
    bm_add_ring_band(bm_neon_c, 7.15, 7.55, 0.04, 0.10, segs=64)
    bm_add_ring_band(bm_neon_c, 12.2, 12.55, 0.03, 0.09, segs=64)
    # 12 Hour-Index Radial Spokes on Arena Floor
    for i in range(12):
        ang = i * 30.0
        rad = math.radians(ang)
        len_s = 12.2 if i % 3 == 0 else 4.6
        mid_r = (2.5 + 12.2) * 0.5 if i % 3 == 0 else (7.5 + 12.2) * 0.5
        bm_add_box(bm_neon_c, (len_s, 0.24 if i % 3 == 0 else 0.16, 0.06), loc=(math.cos(rad) * mid_r, math.sin(rad) * mid_r, 0.06), rot_deg=(0, 0, ang))
    # Outer Foundation Perimeter Neon Halo (octagonal strip at base of plinth)
    bm_add_ring_band(bm_neon_c, 34.8, 35.3, -0.55, -0.35, segs=8, rot_z_deg=22.5)
    add_mesh_obj("Arena_WatchDial_Cyan", bm_neon_c, mats["neon_cyan"], c_deck)

    bm_neon_g = bmesh.new()
    # Outer Grand Prix Speed Track Ring (R=20.0 -> 20.5m)
    bm_add_ring_band(bm_neon_g, 19.95, 20.45, 0.03, 0.09, segs=64)
    # 8 Inner Octagonal Gold Corner Chevrons
    for i in range(8):
        ang = i * 45.0 + 22.5
        rad = math.radians(ang)
        bm_add_box(bm_neon_g, (2.4, 0.26, 0.06), loc=(math.cos(rad) * 21.8, math.sin(rad) * 21.8, 0.05), rot_deg=(0, 0, ang + 90))
    add_mesh_obj("Arena_WatchDial_Gold", bm_neon_g, mats["neon_gold"], c_deck)

    # =========================================================================
    # 2. OCTAGONAL BARRIER WALLS, RACING CURBS & 3-TIER SPECTATOR GRANDSTANDS
    # =========================================================================
    c_stands = make_collection("02_Stadium_Grandstands", root_col)

    bm_wall_ti = bmesh.new()
    bm_wall_dk = bmesh.new()
    bm_seats = bmesh.new()
    bm_glass = bmesh.new()
    bm_curb_r = bmesh.new()
    bm_curb_w = bmesh.new()
    bm_fascia_c = bmesh.new()
    bm_fascia_g = bmesh.new()

    apothem = 23.60
    side_len = 2.0 * apothem * math.tan(math.pi / 8.0)  # ~19.55m

    # Side indices 0..7 around octagon: 0=North (+Y), 2=East (+X), 4=South (-Y Gateway!), 6=West (-X)
    for i in range(8):
        ang_deg = 90.0 - i * 45.0  # 0->90(+Y), 2->0(+X), 4->-90(-Y), 6->180(-X)
        rad = math.radians(ang_deg)
        nx, ny = math.cos(rad), math.sin(rad)
        tx, ty = -ny, nx
        wall_rot_z = ang_deg - 90.0  # local X along wall, local Y pointing radially outward

        is_gateway = (i == 4)
        if not is_gateway:
            # Lower armored inner crash wall
            bm_add_box(
                bm_wall_ti,
                (side_len + 0.4, 1.45, 2.0),
                loc=(nx * apothem, ny * apothem, 1.0),
                rot_deg=(0, 0, wall_rot_z),
                bevel_w=0.08,
            )
            # Glowing trackside LED strip along wall top lip
            bm_add_box(
                bm_fascia_c,
                (side_len - 0.6, 0.25, 0.22),
                loc=(nx * (apothem - 0.65), ny * (apothem - 0.65), 1.88),
                rot_deg=(0, 0, wall_rot_z),
            )
            # Transparent cyan energy safety barrier glass above wall
            bm_add_box(
                bm_glass,
                (side_len - 0.8, 0.14, 1.65),
                loc=(nx * (apothem - 0.15), ny * (apothem - 0.15), 2.82),
                rot_deg=(0, 0, wall_rot_z),
            )
            # Top metallic glass rail cap
            bm_add_box(
                bm_wall_ti,
                (side_len - 0.5, 0.34, 0.18),
                loc=(nx * (apothem - 0.15), ny * (apothem - 0.15), 3.70),
                rot_deg=(0, 0, wall_rot_z),
                bevel_w=0.03,
            )

            # Alternating Red & White F1/WatchCar Racing Apex Curbs at inner wall base
            n_curbs = 12
            curb_seg = (side_len - 1.2) / n_curbs
            for k in range(n_curbs):
                u = -0.5 * (side_len - 1.2) + (k + 0.5) * curb_seg
                cx = nx * (apothem - 1.15) + tx * u
                cy = ny * (apothem - 1.15) + ty * u
                target_bm = bm_curb_r if k % 2 == 0 else bm_curb_w
                bm_add_box(target_bm, (curb_seg - 0.04, 0.85, 0.16), loc=(cx, cy, 0.08), rot_deg=(0, 0, wall_rot_z), bevel_w=0.03)

            # 3-Tier Elevated Spectator Grandstands behind the barrier wall (exact octagon miter width per radius!)
            has_podium = i in (0, 2, 6)
            oct_tan = math.tan(math.pi / 8.0)
            for tier in range(3):
                r_tier = apothem + 2.8 + tier * 2.55
                z_tier = 2.6 + tier * 2.05
                w_tier = 2.0 * r_tier * oct_tan - 0.15
                # Dark structural riser step
                bm_add_box(
                    bm_wall_dk,
                    (w_tier, 2.5, 1.8),
                    loc=(nx * r_tier, ny * r_tier, z_tier - 0.85),
                    rot_deg=(0, 0, wall_rot_z),
                    bevel_w=0.06,
                )
                # Tier seating bank
                bm_add_box(
                    bm_seats,
                    (w_tier - 0.5, 1.85, 0.42),
                    loc=(nx * (r_tier + 0.1), ny * (r_tier + 0.1), z_tier + 0.15),
                    rot_deg=(0, 0, wall_rot_z),
                    bevel_w=0.04,
                )
                # Glowing front fascia LED ticker strip (alternating cyan / gold)
                strip_bm = bm_fascia_g if tier == 1 else bm_fascia_c
                bm_add_box(
                    strip_bm,
                    (w_tier - 0.4, 0.18, 0.24),
                    loc=(nx * (r_tier - 1.26), ny * (r_tier - 1.26), z_tier - 0.05),
                    rot_deg=(0, 0, wall_rot_z),
                )

            # Rear angled stadium outer armor wall & structural fin buttresses (exact octagon width!)
            r_back = apothem + 9.4
            w_back = 2.0 * r_back * oct_tan + 0.4
            bm_add_box(
                bm_wall_ti,
                (w_back, 1.15, 10.6),
                loc=(nx * r_back, ny * r_back, 4.8),
                rot_deg=(12.0, 0, wall_rot_z),
                bevel_w=0.10,
            )
            # Glowing top crown rim along outer stadium wall
            w_crown = 2.0 * (r_back + 0.9) * oct_tan + 0.3
            bm_add_box(
                bm_fascia_c,
                (w_crown, 0.42, 0.30),
                loc=(nx * (r_back + 0.9), ny * (r_back + 0.9), 10.05),
                rot_deg=(0, 0, wall_rot_z),
            )
            # 3 Sculpted exterior architectural buttress ribs per grandstand wall
            for u in (-7.2, 0.0, 7.2):
                if has_podium and abs(u) < 1.0:
                    continue
                bx = nx * (r_back + 1.1) + tx * u
                by = ny * (r_back + 1.1) + ty * u
                bm_add_box(
                    bm_wall_dk,
                    (1.1, 2.8, 11.2),
                    loc=(bx, by, 5.1),
                    rot_deg=(14.0, 0, wall_rot_z),
                    bevel_w=0.08,
                )
        else:
            # South Gateway side (i == 4): Split crash wall leaving 8.8m wide central entrance!
            for sx in (-6.85, 6.85):
                bm_add_box(bm_wall_ti, (5.8, 1.5, 2.2), loc=(sx, -apothem, 1.1), bevel_w=0.08)
                bm_add_box(bm_fascia_c, (5.4, 0.22, 0.22), loc=(sx, -apothem + 0.68, 1.98))
                bm_add_box(bm_glass, (5.2, 0.14, 1.55), loc=(sx, -apothem + 0.1, 2.95))
            # Sculpted Double-Ribbed Grand Watch Car Gateway Portal Arch!
            for sx in (-4.65, 4.65):
                bm_add_box(bm_wall_ti, (1.65, 2.8, 7.2), loc=(sx, -apothem, 3.6), bevel_w=0.10)
                bm_add_box(bm_wall_dk, (2.1, 3.3, 1.2), loc=(sx, -apothem, 0.6), bevel_w=0.08)
                bm_add_box(bm_fascia_c, (0.28, 2.9, 6.4), loc=(sx - math.copysign(0.78, sx), -apothem, 3.4))
                bm_add_box(bm_fascia_g, (0.30, 0.40, 6.4), loc=(sx, -apothem - 1.38, 3.6))
            # Chamfered overhead gateway bridge & digital marquee frame
            bm_add_box(bm_wall_ti, (11.6, 3.0, 1.7), loc=(0, -apothem, 7.45), bevel_w=0.12)
            bm_add_box(bm_wall_dk, (9.4, 3.25, 1.15), loc=(0, -apothem, 7.55), bevel_w=0.06)
            bm_add_box(bm_fascia_g, (9.6, 0.24, 0.28), loc=(0, -apothem - 1.56, 8.20))
            bm_add_box(bm_fascia_c, (9.6, 0.24, 0.28), loc=(0, -apothem - 1.56, 6.72))
            bm_add_box(bm_fascia_c, (9.6, 0.24, 0.28), loc=(0, -apothem + 1.56, 7.50))

    # 8 Corner Structural Pylons between octagon sides
    corner_r = apothem / math.cos(math.pi / 8.0)  # ~25.55m
    for i in range(8):
        ang = i * 45.0 + 22.5
        rad = math.radians(ang)
        cx, cy = math.cos(rad) * corner_r, math.sin(rad) * corner_r
        bm_add_box(bm_wall_ti, (2.1, 2.1, 5.2), loc=(cx, cy, 2.6), rot_deg=(0, 0, ang), bevel_w=0.10)
        bm_add_box(bm_fascia_c, (1.6, 1.6, 0.35), loc=(cx, cy, 5.32), rot_deg=(0, 0, ang))

    add_mesh_obj("Stadium_Walls_Titanium", bm_wall_ti, mats["titanium"], c_stands)
    add_mesh_obj("Stadium_Structure_Dark", bm_wall_dk, mats["titanium_dark"], c_stands)
    add_mesh_obj("Stadium_Grandstand_Seats", bm_seats, mats["seat_navy"], c_stands)
    add_mesh_obj("Stadium_Energy_Barriers", bm_glass, mats["barrier_glass"], c_stands)
    add_mesh_obj("Track_Curbs_Red", bm_curb_r, mats["curb_red"], c_stands)
    add_mesh_obj("Track_Curbs_White", bm_curb_w, mats["curb_white"], c_stands)
    add_mesh_obj("Stadium_Fascia_Cyan", bm_fascia_c, mats["neon_cyan"], c_stands)
    add_mesh_obj("Stadium_Fascia_Gold", bm_fascia_g, mats["neon_gold"], c_stands)

    # =========================================================================
    # 3. SWEEPING CURVED ROOF ARCHES, FLOODLIGHTS & HOLOGRAPHIC JUMBOTRON RING
    # =========================================================================
    c_roof = make_collection("03_Stadium_Arches_Roof", root_col)

    bm_arches = bmesh.new()
    bm_arch_led = bmesh.new()
    bm_flood_housing = bmesh.new()
    bm_flood_lens = bmesh.new()
    bm_cables = bmesh.new()

    # 4 Colossal Curved Cantilevered Roof Arches springing from the 4 diagonal corners (45, 135, 225, 315)
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        tx, ty = -uy, ux

        # Main graceful parabolic arch spine from outer plinth (R=35.2, Z=0) up & inward to (R=15.5, Z=20.2)
        pts_main = []
        pts_led = []
        n_seg = 16
        for s in range(n_seg + 1):
            t = s / float(n_seg)
            # Sweeps outward slightly at base, climbs steeply, then curves elegantly inward over arena
            r_s = 35.4 - 20.2 * (t ** 1.22) + 2.4 * math.sin(t * math.pi)
            z_s = 0.0 + 21.0 * math.sin(t * math.pi * 0.56)
            pts_main.append(Vector((ux * r_s, uy * r_s, z_s)))
            pts_led.append(Vector((ux * (r_s - 0.72), uy * (r_s - 0.72), z_s - 0.35)))

        bm_add_swept_tube(bm_arches, pts_main, radius_x=0.82, radius_z=0.68, segs=8)
        bm_add_swept_tube(bm_arch_led, pts_led[2:], radius_x=0.14, radius_z=0.14, segs=6)

        # Twin side diagonal stabilization braces at arch base
        base_anchor = pts_main[4]
        for side_s in (-3.2, 3.2):
            foot = Vector((ux * 34.5 + tx * side_s, uy * 34.5 + ty * side_s, 0.2))
            bm_add_swept_tube(bm_arches, [foot, base_anchor], radius_x=0.36, radius_z=0.36, segs=6)

        # Twin Angled Stadium LED Floodlight Pods mounted near arch tip
        tip = pts_main[-1]
        for side_s in (-2.0, 2.0):
            pod_pos = tip + Vector((tx * side_s, ty * side_s, -0.8))
            bm_add_box(bm_flood_housing, (2.6, 1.35, 1.0), loc=pod_pos, rot_deg=(28.0, 0, ang_deg - 90.0), bevel_w=0.06)
            lens_pos = pod_pos - Vector((ux * 0.52, uy * 0.52, 0.35))
            bm_add_box(bm_flood_lens, (2.25, 0.30, 0.72), loc=lens_pos, rot_deg=(28.0, 0, ang_deg - 90.0))

        # Tension suspension cable connecting arch tip to center Holographic Jumbotron Ring
        j_anchor = Vector((ux * 7.6, uy * 7.6, 18.6))
        bm_add_swept_tube(bm_cables, [tip, j_anchor], radius_x=0.09, radius_z=0.09, segs=6)

    # Outer Perimeter Canopy Ring linking the 4 grand arches at Z=15.0m (open-air super-stadium crown!)
    bm_add_ring_band(bm_arches, 23.2, 25.0, 14.4, 15.2, segs=16, rot_z_deg=11.25)
    bm_add_ring_band(bm_arch_led, 23.0, 23.3, 14.55, 14.95, segs=16, rot_z_deg=11.25)

    # Floating Octagonal Center Holographic Watch-Jumbotron Ring (Z=17.4 -> 19.6m, R=7.5m)
    bm_add_ring_band(bm_flood_housing, 6.7, 7.65, 17.5, 19.6, segs=8, rot_z_deg=22.5)
    bm_add_ring_band(bm_arch_led, 7.65, 7.78, 17.85, 19.25, segs=8, rot_z_deg=22.5)
    bm_add_ring_band(bm_arch_led, 6.56, 6.70, 17.95, 19.15, segs=8, rot_z_deg=22.5)
    bm_jumbo_gold = bmesh.new()
    bm_add_ring_band(bm_jumbo_gold, 6.60, 7.75, 19.62, 19.90, segs=8, rot_z_deg=22.5)
    bm_add_ring_band(bm_jumbo_gold, 6.60, 7.75, 17.20, 17.48, segs=8, rot_z_deg=22.5)

    add_mesh_obj("Stadium_Roof_Arches", bm_arches, mats["steel_bright"], c_roof, smooth=True)
    add_mesh_obj("Stadium_Arch_NeonCyan", bm_arch_led, mats["neon_cyan"], c_roof)
    add_mesh_obj("Stadium_Floodlight_Housings", bm_flood_housing, mats["titanium_dark"], c_roof)
    add_mesh_obj("Stadium_Floodlight_Lenses", bm_flood_lens, mats["neon_white"], c_roof)
    add_mesh_obj("Stadium_Jumbotron_Gold", bm_jumbo_gold, mats["neon_gold"], c_roof)
    add_mesh_obj("Stadium_Suspension_Cables", bm_cables, mats["steel_bright"], c_roof)

    # =========================================================================
    # 4. 3 ELEVATED WATCH-MASTER COMMAND PODIUMS (NORTH, EAST, WEST)
    # =========================================================================
    c_pod = make_collection("04_Master_Podiums", root_col)
    bm_pod_body = bmesh.new()
    bm_pod_gold = bmesh.new()
    bm_pod_cyan = bmesh.new()
    bm_pod_glass = bmesh.new()

    for ang_deg in (90.0, 0.0, 180.0):
        rad = math.radians(ang_deg)
        nx, ny = math.cos(rad), math.sin(rad)
        tx, ty = -ny, nx
        rot_z = ang_deg - 90.0
        pr = 26.8
        px, py = nx * pr, ny * pr

        # Cantilevered VIP Command Deck jutting slightly forward over inner track wall
        bm_add_box(bm_pod_body, (8.4, 4.8, 3.8), loc=(px, py, 1.9), rot_deg=(0, 0, rot_z), bevel_w=0.10)
        bm_add_box(bm_pod_body, (9.0, 5.2, 0.36), loc=(px - nx * 0.4, py - ny * 0.4, 3.92), rot_deg=(0, 0, rot_z), bevel_w=0.06)
        # Golden VIP rim halo around podium deck
        bm_add_box(bm_pod_gold, (9.1, 0.24, 0.24), loc=(px - nx * 2.95, py - ny * 2.95, 4.02), rot_deg=(0, 0, rot_z))
        # Glass front balustrade
        bm_add_box(bm_pod_glass, (8.2, 0.12, 1.10), loc=(px - nx * 2.65, py - ny * 2.65, 4.65), rot_deg=(0, 0, rot_z))
        # Watch-Master Holographic Command Console in center
        cx, cy = px - nx * 1.4, py - ny * 1.4
        bm_add_box(bm_pod_body, (2.4, 1.0, 1.25), loc=(cx, cy, 4.72), rot_deg=(0, 0, rot_z), bevel_w=0.06)
        bm_add_box(bm_pod_cyan, (2.1, 0.72, 0.14), loc=(cx, cy, 5.42), rot_deg=(-18.0, 0, rot_z))
        # Twin rear telemetry antenna spires
        for side_s in (-3.6, 3.6):
            ax, ay = px + nx * 1.6 + tx * side_s, py + ny * 1.6 + ty * side_s
            bm_add_cyl(bm_pod_body, 0.12, 0.26, 3.6, segs=8, loc=(ax, ay, 5.85))
            bm_add_cyl(bm_pod_cyan, 0.16, 0.16, 0.35, segs=8, loc=(ax, ay, 7.75))

    add_mesh_obj("Master_Podiums_Body", bm_pod_body, mats["titanium"], c_pod)
    add_mesh_obj("Master_Podiums_GoldTrim", bm_pod_gold, mats["neon_gold"], c_pod)
    add_mesh_obj("Master_Podiums_HoloCyan", bm_pod_cyan, mats["neon_cyan"], c_pod)
    add_mesh_obj("Master_Podiums_Glass", bm_pod_glass, mats["barrier_glass"], c_pod)

    # =========================================================================
    # 5. GAMEPLAY PROPS (4 JUMP RAMPS, 4 BOOST PADS, 4 CRYSTAL POWER ORBS)
    # =========================================================================
    c_props = make_collection("05_Gameplay_Props", root_col)

    # 5A. 4 Kinetic Jump Ramps (exact diagonal positions around R=16.6m)
    bm_ramp_metal = bmesh.new()
    bm_ramp_led = bmesh.new()
    ramp_profile = [(-2.6, 0.0), (2.6, 0.0), (2.6, 1.45), (2.0, 1.45)]
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang_deg)
        rx, ry = math.cos(rad) * 16.5, math.sin(rad) * 16.5
        # Tangential launch orientation
        yaw = ang_deg + 90.0
        # Rotate extruded wedge profile cleanly: build in local XZ then orient
        bm_add_prism_extrude(bm_ramp_metal, ramp_profile, -1.95, 1.95, loc=(rx, ry, 0.02), rot_deg=(90.0, 0.0, yaw))
        # Side safety rails + glowing top launch guide strips
        ty_rad = math.radians(yaw)
        fx, fy = math.cos(ty_rad), math.sin(ty_rad)
        sx, sy = -fy, fx
        for side_s in (-1.92, 1.92):
            bm_add_box(
                bm_ramp_led,
                (4.9, 0.16, 0.14),
                loc=(rx + sx * side_s + fx * 0.15, ry + sy * side_s + fy * 0.15, 0.82),
                rot_deg=(0.0, -15.5, yaw),
            )
    add_mesh_obj("Gameplay_JumpRamps_Body", bm_ramp_metal, mats["titanium"], c_props)
    add_mesh_obj("Gameplay_JumpRamps_LED", bm_ramp_led, mats["neon_cyan"], c_props)

    # 5B. 4 Recessed Turbo Boost Pads (cardinal N/E/S/W at R=14.4m)
    bm_boost_base = bmesh.new()
    bm_boost_chev = bmesh.new()
    for ang_deg in (90.0, 0.0, -90.0, 180.0):
        rad = math.radians(ang_deg)
        bx, by = math.cos(rad) * 14.4, math.sin(rad) * 14.4
        yaw = ang_deg + 90.0
        bm_add_box(bm_boost_base, (5.2, 3.2, 0.14), loc=(bx, by, 0.07), rot_deg=(0, 0, yaw), bevel_w=0.04)
        # 3 glowing chevron arrow bars inside each boost pad
        yr = math.radians(yaw)
        fx, fy = math.cos(yr), math.sin(yr)
        for off in (-1.4, 0.0, 1.4):
            cx, cy = bx + fx * off, by + fy * off
            bm_add_box(bm_boost_chev, (0.34, 1.35, 0.10), loc=(cx + fx * 0.25 - fy * 0.50, cy + fy * 0.25 + fx * 0.50, 0.14), rot_deg=(0, 0, yaw + 32.0))
            bm_add_box(bm_boost_chev, (0.34, 1.35, 0.10), loc=(cx + fx * 0.25 + fy * 0.50, cy + fy * 0.25 - fx * 0.50, 0.14), rot_deg=(0, 0, yaw - 32.0))
    add_mesh_obj("Gameplay_BoostPads_Frame", bm_boost_base, mats["titanium_dark"], c_props)
    add_mesh_obj("Gameplay_BoostPads_Chevrons", bm_boost_chev, mats["neon_cyan"], c_props)

    # 5C. 4 Crystalline Power Orb Pedestals (sculpted faceted crystals + twin gyro rings!)
    bm_orb_ped = bmesh.new()
    bm_orb_gyro = bmesh.new()
    bm_orb_crys = bmesh.new()
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(ang_deg)
        ox, oy = math.cos(rad) * 10.2, math.sin(rad) * 10.2
        # Octagonal tech emitter pedestal
        bm_add_cyl(bm_orb_ped, 1.55, 1.95, 0.42, segs=8, loc=(ox, oy, 0.21))
        bm_add_cyl(bm_orb_ped, 1.05, 1.30, 0.28, segs=8, loc=(ox, oy, 0.54))
        # Twin angled holographic gold/cyan gyroscopic rings
        for tilt_x, tilt_y in ((26.0, 18.0), (-26.0, 32.0)):
            ring_pts = []
            for s in range(25):
                a = (2.0 * math.pi * s) / 24.0
                v_loc = Vector((math.cos(a) * 1.45, math.sin(a) * 1.45, 0.0))
                v_rot = Euler((math.radians(tilt_x), math.radians(tilt_y), rad), "XYZ").to_matrix() @ v_loc
                ring_pts.append(Vector((ox, oy, 2.25)) + v_rot)
            bm_add_swept_tube(bm_orb_gyro, ring_pts, radius_x=0.075, radius_z=0.075, segs=6)
        # Levitating sculpted octahedron energy crystal
        m_crys = Matrix.Translation((ox, oy, 2.25)) @ Matrix.Diagonal((0.78, 0.78, 1.25, 1.0))
        bmesh.ops.create_icosphere(bm_orb_crys, subdivisions=1, radius=1.0, matrix=m_crys)

    add_mesh_obj("Gameplay_PowerOrb_Pedestals", bm_orb_ped, mats["titanium"], c_props)
    add_mesh_obj("Gameplay_PowerOrb_GyroRings", bm_orb_gyro, mats["neon_gold"], c_props, smooth=True)
    add_mesh_obj("Gameplay_PowerOrb_Crystals", bm_orb_crys, mats["neon_magenta"], c_props)

    # =========================================================================
    # 6. ELEVATED ENERGY BRIDGE & GIANT CHRONOMETER AFK WATCH CHARGING PLAZA
    # =========================================================================
    c_afk = make_collection("06_AFK_Watch_Plaza", root_col)

    bm_afk_ti = bmesh.new()
    bm_afk_dk = bmesh.new()
    bm_afk_gold = bmesh.new()
    bm_afk_cyan = bmesh.new()
    bm_afk_gold_led = bmesh.new()
    bm_afk_crys = bmesh.new()

    # Elevated Bridge connecting Gateway (y=-23.6) to AFK Watch Plaza (y=-33.0)
    bm_add_box(bm_afk_dk, (8.8, 11.2, 0.95), loc=(0, -28.6, -0.45), bevel_w=0.08)
    bm_add_box(bm_afk_ti, (7.6, 10.6, 0.14), loc=(0, -28.6, 0.04), bevel_w=0.03)
    for sx in (-4.15, 4.15):
        bm_add_box(bm_afk_ti, (0.55, 10.8, 1.15), loc=(sx, -28.6, 0.58), bevel_w=0.06)
        bm_add_box(bm_afk_cyan, (0.24, 10.6, 0.24), loc=(sx, -28.6, 1.22))
        for py_post in (-25.5, -28.6, -31.7):
            bm_add_box(bm_afk_ti, (0.85, 0.85, 1.95), loc=(sx, py_post, 0.98), bevel_w=0.05)
            bm_add_box(bm_afk_gold_led, (0.62, 0.62, 0.22), loc=(sx, py_post, 2.02))
    # Bridge deck guiding neon chevrons
    for py_c in (-26.0, -28.6, -31.2):
        bm_add_box(bm_afk_cyan, (4.8, 0.24, 0.06), loc=(0, py_c, 0.12))

    # Giant Chronometer Watch-Case AFK Plaza centered at (0, -43.5, 0)
    wy = -43.50
    # Stepped watch case foundation + dark watch face dial
    bm_add_cyl(bm_afk_dk, 11.8, 12.6, 1.60, segs=48, loc=(0, wy, -0.82))
    bm_add_cyl(bm_afk_ti, 10.6, 10.9, 0.22, segs=48, loc=(0, wy, 0.02))
    # Raised metallic brushed-gold outer chronometer bezel ring
    bm_add_ring_band(bm_afk_gold, 10.35, 11.45, 0.04, 0.65, segs=48, loc=(0, wy, 0))
    bm_add_ring_band(bm_afk_gold_led, 10.65, 11.15, 0.62, 0.82, segs=48, loc=(0, wy, 0))
    # Inner glowing cyan chronometer dial ring
    bm_add_ring_band(bm_afk_cyan, 6.2, 6.65, 0.08, 0.22, segs=48, loc=(0, wy, 0))
    bm_add_ring_band(bm_afk_cyan, 2.4, 2.75, 0.10, 0.24, segs=36, loc=(0, wy, 0))

    # Watch-strap lugs (North connecting to bridge & South sculptural lug extensions)
    for sy_lug in (-1.0, 1.0):
        for sx_lug in (-5.6, 5.6):
            bm_add_box(bm_afk_ti, (2.2, 3.6, 1.25), loc=(sx_lug, wy + sy_lug * 11.2, -0.15), rot_deg=(0, 0, sx_lug * sy_lug * 2.2), bevel_w=0.08)

    # Sculpted Watch Crown + Twin Chronograph Side Pushers (+X East side of Watch Plaza!)
    bm_add_cyl(bm_afk_ti, 1.75, 1.85, 2.6, segs=24, loc=(12.35, wy, 0.15), rot_deg=(0, 90, 0))
    bm_add_cyl(bm_afk_gold, 1.95, 1.95, 0.55, segs=24, loc=(13.55, wy, 0.15), rot_deg=(0, 90, 0))
    bm_add_cyl(bm_afk_gold_led, 1.35, 1.35, 0.25, segs=24, loc=(13.90, wy, 0.15), rot_deg=(0, 90, 0))
    # Twin chronograph pushers at +32 deg and -32 deg on the +X bezel
    for p_ang in (-30.0, 30.0):
        pr = math.radians(p_ang)
        bm_add_cyl(bm_afk_ti, 0.72, 0.82, 2.1, segs=16, loc=(math.cos(pr) * 11.8, wy + math.sin(pr) * 11.8, 0.15), rot_deg=(0, 90, p_ang))
        bm_add_cyl(bm_afk_gold, 0.92, 0.92, 0.42, segs=16, loc=(math.cos(pr) * 12.85, wy + math.sin(pr) * 12.85, 0.15), rot_deg=(0, 90, p_ang))

    # 12 Sculpted Metallic & Glowing Hour Index Markers on Watch Dial
    for h in range(12):
        ang = h * 30.0
        rad = math.radians(ang)
        is_cardinal = (h % 3 == 0)
        r_m = 8.75
        bm_add_box(
            bm_afk_gold_led if is_cardinal else bm_afk_cyan,
            (1.65 if is_cardinal else 1.05, 0.42 if is_cardinal else 0.24, 0.16),
            loc=(math.cos(rad) * r_m, wy + math.sin(rad) * r_m, 0.18),
            rot_deg=(0, 0, ang),
        )

    # Sculpted Articulated Watch Hands (pointing ~10:10 aesthetic!)
    bm_add_box(bm_afk_gold_led, (4.8, 0.56, 0.22), loc=(-1.9, wy + 1.1, 0.28), rot_deg=(0, 0, 150.0))
    bm_add_box(bm_afk_cyan, (6.8, 0.36, 0.26), loc=(2.8, wy + 1.6, 0.34), rot_deg=(0, 0, 30.0))

    # Central Levitating AFK Chronometer Charging Spire & Dual Gyro Rings (replaces old pink blob!)
    bm_add_cyl(bm_afk_ti, 1.9, 2.5, 0.65, segs=12, loc=(0, wy, 0.35))
    bm_add_cyl(bm_afk_gold, 1.4, 1.6, 0.30, segs=12, loc=(0, wy, 0.80))
    for tilt_x, tilt_y, rad_r in ((28.0, 15.0, 2.55), (-32.0, 22.0, 3.15)):
        ring_pts = []
        for s in range(33):
            a = (2.0 * math.pi * s) / 32.0
            v_loc = Vector((math.cos(a) * rad_r, math.sin(a) * rad_r, 0.0))
            v_rot = Euler((math.radians(tilt_x), math.radians(tilt_y), 0.0), "XYZ").to_matrix() @ v_loc
            ring_pts.append(Vector((0, wy, 3.6)) + v_rot)
        bm_add_swept_tube(bm_afk_gold_led if rad_r < 2.8 else bm_afk_cyan, ring_pts, radius_x=0.11, radius_z=0.11, segs=8)
    m_afk_crys = Matrix.Translation((0, wy, 3.6)) @ Matrix.Diagonal((1.15, 1.15, 2.05, 1.0))
    bmesh.ops.create_icosphere(bm_afk_crys, subdivisions=1, radius=1.0, matrix=m_afk_crys)

    add_mesh_obj("AFK_Plaza_Titanium", bm_afk_ti, mats["titanium"], c_afk, smooth=True)
    add_mesh_obj("AFK_Plaza_DarkBase", bm_afk_dk, mats["titanium_dark"], c_afk, smooth=True)
    add_mesh_obj("AFK_Watch_BezelGold", bm_afk_gold, mats["gold_metal"], c_afk, smooth=True)
    add_mesh_obj("AFK_Watch_NeonCyan", bm_afk_cyan, mats["neon_cyan"], c_afk, smooth=True)
    add_mesh_obj("AFK_Watch_NeonGold", bm_afk_gold_led, mats["neon_gold"], c_afk, smooth=True)
    add_mesh_obj("AFK_Core_EnergyCrystal", bm_afk_crys, mats["neon_magenta"], c_afk)

    return root_col


# ---------------------------------------------------------------------------
# Cycles Renderer (OptiX/CUDA GPU on Colab G4 + Clean CPU Fallback)
# ---------------------------------------------------------------------------

def enable_gpu_cycles(scene):
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs is None:
        return False
    cprefs = prefs.preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            cprefs.compute_device_type = backend
            cprefs.get_devices()
            found = False
            for d in cprefs.devices:
                if d.type == backend:
                    d.use = True
                    found = True
                else:
                    d.use = False
            if found:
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


def setup_render_environment(mats, res_x, res_y, samples, use_gpu=False):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02 if use_gpu else 0.03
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

    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 3
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_direct = 8.0
    scene.cycles.sample_clamp_indirect = 2.5
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    transforms = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
    scene.view_settings.view_transform = "AgX" if "AgX" in transforms else "Filmic"
    scene.view_settings.exposure = 0.30

    # Procedural Cyber-Twilight Sky Dome (deep midnight zenith -> luminous horizon glow)
    world = bpy.data.worlds.new("ArenaNightSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.00
    cr.elements[0].color = (0.014, 0.024, 0.046, 1.0)
    cr.elements[1].position = 0.16
    cr.elements[1].color = (0.048, 0.095, 0.180, 1.0)
    e2 = cr.elements.new(0.45)
    e2.color = (0.022, 0.042, 0.092, 1.0)
    e3 = cr.elements.new(0.95)
    e3.color = (0.008, 0.014, 0.032, 1.0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.45
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Environment-only background plaza deck (NOT exported to .glb!)
    env_col = make_collection("RenderEnvOnly")
    horizon_mat = make_pbr_mat("Env_MidnightPlaza", (0.014, 0.022, 0.040), metallic=0.22, roughness=0.46)
    bm_sea = bmesh.new()
    bm_add_cyl(bm_sea, 260.0, 260.0, 0.4, segs=64, loc=(0, -14, -2.45))
    add_mesh_obj("Env_HorizonDeck", bm_sea, horizon_mat, env_col)

    # Subtle glowing distant horizon tech rings
    bm_hring = bmesh.new()
    bm_add_ring_band(bm_hring, 68.0, 68.6, -2.24, -2.14, segs=64, loc=(0, -10, 0))
    bm_add_ring_band(bm_hring, 110.0, 110.8, -2.24, -2.14, segs=64, loc=(0, -10, 0))
    add_mesh_obj("Env_HorizonRings", bm_hring, mats["neon_cyan"], env_col)

    def add_area(name, loc, target, energy, sx, sy, color):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        env_col.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(target) - lo.location).to_track_quat("-Z", "Y").to_euler()

    # Dramatic night-stadium moonlight + rim + AFK accent
    add_area("StadiumMoonKey", (42.0, -34.0, 62.0), (0, -8, 2), 145000.0, 42.0, 42.0, (0.86, 0.93, 1.0))
    add_area("StadiumRimBack", (-48.0, 40.0, 40.0), (0, 0, 6), 88000.0, 36.0, 24.0, (0.50, 0.80, 1.0))
    add_area("AFKAccentTop", (12.0, -52.0, 26.0), (0, -43.5, 1), 24000.0, 16.0, 16.0, (1.0, 0.92, 0.78))

    # Selective LED bloom glare
    try:
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "MEDIUM"
        glare.threshold = 2.6
        glare.size = 6
        glare.mix = -0.35
        comp = tree.nodes.new("CompositorNodeComposite")
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception:
        pass

    return env_col


def render_camera(name, loc, target, lens, out_path):
    scene = bpy.context.scene
    cdata = bpy.data.cameras.new(name)
    cdata.lens = lens
    cdata.clip_end = 600.0
    cam = bpy.data.objects.new(name, cdata)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def export_stadium_glb(out_glb):
    os.makedirs(os.path.dirname(os.path.abspath(out_glb)), exist_ok=True)
    # Export ONLY the stadium & AFK plaza meshes (before creating RenderEnvOnly!)
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format="GLB",
        export_materials="EXPORT",
        export_yup=True,
        export_apply=True,
    )
    kb = os.path.getsize(out_glb) / 1024.0
    tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"[GLB] Exported {out_glb} ({kb:.1f} KB, {tris:,} polygons, {len(bpy.data.objects)} modular meshes)")


def main():
    argv = sys.argv
    args = argv[argv.index("--") + 1 :] if "--" in argv else []

    out_glb = "assets/3d/map/watch_car_arena.glb"
    out_hero = "docs/renders/sculta_arena_pbr.png"
    out_pov = "docs/renders/blender_arena_track_pov.png"
    use_gpu = False
    res_x, res_y = 1440, 860
    samples = 28

    i = 0
    while i < len(args):
        a = args[i]
        if a == "--glb":
            out_glb = args[i + 1]; i += 2
        elif a == "--hero":
            out_hero = args[i + 1]; i += 2
        elif a == "--pov":
            out_pov = args[i + 1]; i += 2
        elif a == "--gpu":
            use_gpu = True; i += 1
        elif a == "--res":
            parts = args[i + 1].lower().split("x")
            res_x, res_y = int(parts[0]), int(parts[1]); i += 2
        elif a == "--samples":
            samples = int(args[i + 1]); i += 2
        else:
            i += 1

    clear_scene()
    mats = create_materials()
    build_watch_car_stadium(mats)

    # 1. Export clean modular Roblox-ready .glb BEFORE adding render-only floor/lights
    if out_glb:
        export_stadium_glb(out_glb)

    # 2. Setup night-stadium Cycles lighting & render Hero Aerial + Track POV shots
    setup_render_environment(mats, res_x, res_y, samples, use_gpu=use_gpu)

    if out_hero:
        os.makedirs(os.path.dirname(os.path.abspath(out_hero)), exist_ok=True)
        render_camera("HeroAerialCam", (52.0, -82.0, 44.0), (0.0, -11.0, 3.5), 34.0, out_hero)
        print(f"[Render] Saved Hero Aerial -> {out_hero}")

    if out_pov:
        os.makedirs(os.path.dirname(os.path.abspath(out_pov)), exist_ok=True)
        render_camera("TrackPOVCam", (-13.5, -18.5, 4.2), (6.0, 12.0, 5.2), 26.0, out_pov)
        print(f"[Render] Saved Track POV -> {out_pov}")


if __name__ == "__main__":
    main()
