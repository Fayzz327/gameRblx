#!/usr/bin/env python3
"""
gameRblx — Native Blender 4.x Procedural 3D Builder & Cycles PBR Renderer
for the Anime Watch Car Battle League Dome Arena.

Matches the 4 approved Watch Car anime Battle League concept views
(docs/concepts/arena_anime/01..04):
  - Perfectly circular pearl-white & brushed-silver futuristic dome stadium
  - 12 radial armored white buttress ribs + open steel trusses + open oculus sky roof
  - Grand hexagonal sci-fi Main Entrance Gateway on exterior (+Y/-Y front)
  - 2-tier curved stadium bleachers with radial stair aisles & cyan accents
  - Circular translucent cyan Energy Barrier with steel pylons
  - 4 diagonal Master Control Podiums (Cyan, Red, Gold, Ice-Cyan) over 4 glowing Launch Tunnels
  - Two-zone battle floor: Outer dashed asphalt race track + Inner gunmetal Watch-Dial deck
  - Giant glowing cyan concentric Watch-Dial graphic + segmented cyan/yellow inner curbs
  - 4 diagonal recessed Boost Chevron Pads (cyan frame + 3 glowing gold chevrons)
  - 4 cardinal sleek low Jump Ramps straddling the inner/outer track boundary
  - Floating circular holographic cyan Jumbotron Ring suspended by 4 cables

Scale:
  1 Blender meter = 3.0 Roblox studs (Arena floor diameter = 60.0 m = 180 studs,
  Outer stadium diameter = 104.0 m = 312 studs). Zero AFK Plaza glued on — AFK
  Plaza belongs in the dedicated Hub Lobby Place!

Usage:
  blender --background --python-exit-code 1 --python tools/blender/build_arena_blender.py -- \
    --glb assets/3d/map/watch_car_arena.glb \
    --hero docs/renders/sculta_arena_pbr.png \
    --pov docs/renders/blender_arena_track_pov.png \
    --topdown docs/renders/blender_arena_topdown.png \
    --exterior docs/renders/blender_arena_exterior.png \
    [--gpu] [--res 1280x720] [--samples 24]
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
    metallic=0.2,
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
        # Pearl-white & silver futuristic anime stadium shell
        "shell_white": make_pbr_mat("Stadium_PearlWhite", (0.86, 0.89, 0.93), metallic=0.14, roughness=0.26, coat=0.35),
        "shell_silver": make_pbr_mat("Stadium_SilverPanel", (0.64, 0.69, 0.76), metallic=0.42, roughness=0.30, coat=0.20),
        "steel_truss": make_pbr_mat("Stadium_SteelTruss", (0.28, 0.33, 0.40), metallic=0.72, roughness=0.34),
        "steel_dark": make_pbr_mat("Stadium_SteelDark", (0.14, 0.17, 0.22), metallic=0.58, roughness=0.38),
        "concrete_plaza": make_pbr_mat("Stadium_ConcreteBase", (0.72, 0.75, 0.80), metallic=0.04, roughness=0.62),
        "seat_grey": make_pbr_mat("Grandstand_Seats", (0.26, 0.30, 0.36), metallic=0.10, roughness=0.55),
        "seat_concrete": make_pbr_mat("Grandstand_Steps", (0.50, 0.54, 0.60), metallic=0.06, roughness=0.58),

        # Battle floor & race track
        "track_asphalt": make_pbr_mat("Arena_OuterTrack", (0.12, 0.15, 0.19), metallic=0.12, roughness=0.44),
        "deck_gunmetal": make_pbr_mat("Arena_InnerDeck", (0.18, 0.22, 0.28), metallic=0.28, roughness=0.34, coat=0.18),
        "deck_seam": make_pbr_mat("Arena_DeckSeam", (0.06, 0.08, 0.11), metallic=0.20, roughness=0.50),
        "lane_white": make_pbr_mat("Track_LaneDash", (0.68, 0.73, 0.80), metallic=0.05, roughness=0.40),
        "ramp_metal": make_pbr_mat("JumpRamp_Deck", (0.56, 0.63, 0.71), metallic=0.55, roughness=0.26, coat=0.25),

        # Glowing energy accents
        "neon_cyan": make_pbr_mat(
            "Neon_Cyan", (0.18, 0.88, 1.0), metallic=0.05, roughness=0.14, emission=(0.15, 0.86, 1.0), em_strength=4.5
        ),
        "neon_cyan_soft": make_pbr_mat(
            "Neon_CyanSoft", (0.12, 0.68, 0.92), metallic=0.08, roughness=0.20, emission=(0.12, 0.72, 0.98), em_strength=2.2
        ),
        "neon_gold": make_pbr_mat(
            "Neon_Gold", (1.0, 0.78, 0.18), metallic=0.05, roughness=0.16, emission=(1.0, 0.76, 0.18), em_strength=4.2
        ),
        "neon_red": make_pbr_mat(
            "Neon_Red", (1.0, 0.28, 0.28), metallic=0.05, roughness=0.16, emission=(1.0, 0.26, 0.26), em_strength=4.2
        ),
        "neon_ice": make_pbr_mat(
            "Neon_IceBlue", (0.38, 0.92, 1.0), metallic=0.05, roughness=0.14, emission=(0.35, 0.92, 1.0), em_strength=4.4
        ),
        "hazard_yellow": make_pbr_mat("Hazard_Yellow", (0.94, 0.74, 0.18), metallic=0.12, roughness=0.32),

        # Translucent energy & podium glass
        "barrier_glass": make_pbr_mat(
            "Energy_Barrier_Glass",
            (0.18, 0.76, 1.0),
            metallic=0.05,
            roughness=0.08,
            emission=(0.14, 0.68, 0.98),
            em_strength=1.1,
            coat=0.75,
            alpha=0.34,
        ),
        "podium_glass_cyan": make_pbr_mat(
            "Podium_Glass_Cyan", (0.25, 0.80, 1.0), metallic=0.05, roughness=0.08,
            emission=(0.16, 0.65, 0.95), em_strength=0.6, alpha=0.36
        ),
        "podium_glass_red": make_pbr_mat(
            "Podium_Glass_Red", (1.0, 0.32, 0.32), metallic=0.05, roughness=0.08,
            emission=(0.95, 0.24, 0.24), em_strength=0.6, alpha=0.36
        ),
        "podium_glass_gold": make_pbr_mat(
            "Podium_Glass_Gold", (1.0, 0.78, 0.25), metallic=0.05, roughness=0.08,
            emission=(0.98, 0.72, 0.18), em_strength=0.6, alpha=0.36
        ),
        "jumbotron_screen": make_pbr_mat(
            "Jumbotron_Screen", (0.06, 0.34, 0.64), metallic=0.12, roughness=0.16,
            emission=(0.10, 0.52, 0.92), em_strength=2.2
        ),
    }


def make_collection(name, parent=None):
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def add_mesh_obj(name, bm, mat, col, smooth=False, autosmooth_deg=35.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
        if hasattr(mesh, "use_auto_smooth"):
            mesh.use_auto_smooth = True
            mesh.auto_smooth_angle = math.radians(autosmooth_deg)
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# BMesh Primitives & Helpers
# ---------------------------------------------------------------------------

def bm_add_box(bm, size, loc=(0, 0, 0), rot=(0, 0, 0)):
    sx, sy, sz = size
    mat = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)


def bm_add_cyl(bm, r_bot, r_top, depth, segs=48, loc=(0, 0, 0), rot=(0, 0, 0)):
    mat = Matrix.Translation(loc) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=depth, matrix=mat
    )


def bm_add_arc_ring(bm, r_in, r_out, z_bot, z_top, a0, a1, segs=24):
    """Add a solid cylindrical arc band between angles a0..a1 (radians)."""
    ring_verts = []
    for i in range(segs + 1):
        t = i / segs
        ang = a0 + (a1 - a0) * t
        ca, sa = math.cos(ang), math.sin(ang)
        v_ib = bm.verts.new((ca * r_in, sa * r_in, z_bot))
        v_ob = bm.verts.new((ca * r_out, sa * r_out, z_bot))
        v_ot = bm.verts.new((ca * r_out, sa * r_out, z_top))
        v_it = bm.verts.new((ca * r_in, sa * r_in, z_top))
        ring_verts.append((v_ib, v_ob, v_ot, v_it))

    full_circle = abs((a1 - a0) - 2.0 * math.pi) < 1e-4
    for i in range(segs):
        ib0, ob0, ot0, it0 = ring_verts[i]
        ib1, ob1, ot1, it1 = ring_verts[i + 1]
        bm.faces.new((it0, ot0, ot1, it1))  # top
        bm.faces.new((ob0, ib0, ib1, ob1))  # bottom
        bm.faces.new((ob0, ob1, ot1, ot0))  # outer
        bm.faces.new((ib1, ib0, it0, it1))  # inner

    if not full_circle:
        ib0, ob0, ot0, it0 = ring_verts[0]
        bm.faces.new((ib0, ob0, ot0, it0))
        ib1, ob1, ot1, it1 = ring_verts[-1]
        bm.faces.new((ob1, ib1, it1, ot1))


def bm_add_ring(bm, r_in, r_out, z_bot, z_top, segs=64):
    bm_add_arc_ring(bm, r_in, r_out, z_bot, z_top, 0.0, 2.0 * math.pi, segs=segs)


def bm_add_revolved_profile(bm, profile_rz, a0=0.0, a1=2.0 * math.pi, segs=64, closed_profile=True):
    """Revolve a list of (r, z) points around the Z axis from a0 to a1."""
    n_p = len(profile_rz)
    full_circle = abs((a1 - a0) - 2.0 * math.pi) < 1e-4
    rings = []
    count = segs if full_circle else segs + 1
    for i in range(count):
        t = i / segs
        ang = a0 + (a1 - a0) * t
        ca, sa = math.cos(ang), math.sin(ang)
        rings.append([bm.verts.new((ca * r, sa * r, z)) for (r, z) in profile_rz])

    seg_iters = segs
    for i in range(seg_iters):
        r0 = rings[i]
        r1 = rings[(i + 1) % len(rings)]
        edge_count = n_p if closed_profile else n_p - 1
        for j in range(edge_count):
            jn = (j + 1) % n_p
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))

    if not full_circle and closed_profile and n_p >= 3:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])


def bm_add_strut(bm, p0, p1, radius=0.18, segs=8):
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-5:
        return
    mid = (v0 + v1) * 0.5
    q = Vector((0, 0, 1)).rotation_difference(diff.normalized())
    mat = Matrix.Translation(mid) @ q.to_matrix().to_4x4()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=length, matrix=mat
    )


def bm_add_swept_rib(bm, points_rz, half_width, thickness, angle):
    """Build a sculpted curved rectangular arch beam in radial plane at `angle`."""
    ca, sa = math.cos(angle), math.sin(angle)
    tx, ty = -sa, ca  # tangent vector

    sections = []
    n = len(points_rz)
    for idx, (r, z) in enumerate(points_rz):
        if idx == 0:
            dr = points_rz[1][0] - r
            dz = points_rz[1][1] - z
        elif idx == n - 1:
            dr = r - points_rz[idx - 1][0]
            dz = z - points_rz[idx - 1][1]
        else:
            dr = points_rz[idx + 1][0] - points_rz[idx - 1][0]
            dz = points_rz[idx + 1][1] - points_rz[idx - 1][1]
        norm = math.hypot(dr, dz) or 1.0
        # Normal pointing outward/upward in (r, z) plane
        nr, nz = dz / norm, -dr / norm
        # Ensure normal points outward/upward (away from inner arena center)
        if nr * (r - 20.0) + nz * (z - 8.0) < 0:
            nr, nz = -nr, -nz

        ht = thickness * 0.5
        hw = half_width
        # 4 corners of rib cross section
        corners_rz_t = [
            (r - nr * ht, z - nz * ht, -hw),
            (r + nr * ht, z + nz * ht, -hw),
            (r + nr * ht, z + nz * ht, +hw),
            (r - nr * ht, z - nz * ht, +hw),
        ]
        ring = []
        for cr, cz, ct in corners_rz_t:
            ring.append(bm.verts.new((ca * cr + tx * ct, sa * cr + ty * ct, cz)))
        sections.append(ring)

    for i in range(n - 1):
        s0, s1 = sections[i], sections[i + 1]
        for j in range(4):
            jn = (j + 1) % 4
            bm.faces.new((s0[j], s0[jn], s1[jn], s1[j]))

    bm.faces.new(list(reversed(sections[0])))
    bm.faces.new(sections[-1])


# ---------------------------------------------------------------------------
# Component 1: Two-Zone Battle Floor, Giant Watch-Dial, Curbs & Lane Dashes
# ---------------------------------------------------------------------------

def build_arena_floor(mats, col):
    # 1. Outer circular race track asphalt (R = 20.4 .. 30.6 m, Z = -0.6 .. 0.0)
    bm_track = bmesh.new()
    bm_add_ring(bm_track, 20.4, 30.8, -0.60, 0.0, segs=96)
    add_mesh_obj("ArenaFloor_OuterTrack", bm_track, mats["track_asphalt"], col)

    # 2. Inner circular gunmetal Watch-Dial deck (R = 0 .. 20.5 m, Z = -0.6 .. +0.02)
    bm_deck = bmesh.new()
    bm_add_cyl(bm_deck, 20.5, 20.5, 0.62, segs=96, loc=(0, 0, -0.29))
    add_mesh_obj("ArenaFloor_InnerDeck", bm_deck, mats["deck_gunmetal"], col)

    # 3. Recessed floor panel seam lines (radial + concentric)
    bm_seams = bmesh.new()
    for r in (10.5, 16.5, 19.8, 22.8, 27.6):
        bm_add_ring(bm_seams, r - 0.06, r + 0.06, 0.015, 0.032, segs=96)
    for k in range(12):
        ang = math.radians(k * 30.0 + 15.0)
        cx, cy = math.cos(ang), math.sin(ang)
        bm_add_box(bm_seams, (10.0, 0.10, 0.02), loc=(cx * 15.0, cy * 15.0, 0.022), rot=(0, 0, ang))
    for k in range(24):
        ang = math.radians(k * 15.0)
        cx, cy = math.cos(ang), math.sin(ang)
        bm_add_box(bm_seams, (9.4, 0.09, 0.016), loc=(cx * 25.3, cy * 25.3, 0.008), rot=(0, 0, ang))
    add_mesh_obj("ArenaFloor_PanelSeams", bm_seams, mats["deck_seam"], col)

    # 4. Dashed white lane markings on outer race track (R = 25.3 m)
    bm_lane = bmesh.new()
    for k in range(24):
        a0 = math.radians(k * 15.0 + 2.5)
        a1 = math.radians(k * 15.0 + 10.5)
        bm_add_arc_ring(bm_lane, 25.05, 25.55, 0.002, 0.022, a0, a1, segs=4)
    # Crisp subtle edge guide rings
    bm_add_ring(bm_lane, 21.15, 21.30, 0.002, 0.018, segs=96)
    bm_add_ring(bm_lane, 29.45, 29.62, 0.002, 0.018, segs=96)
    add_mesh_obj("ArenaTrack_LaneDashes", bm_lane, mats["lane_white"], col)

    # 5. Giant Center Glowing Cyan Watch-Dial Graphic (Z = 0.02..0.06)
    bm_dial = bmesh.new()
    # Center core ring
    bm_add_ring(bm_dial, 3.0, 3.55, 0.02, 0.065, segs=64)
    # Second segmented watch-dial arc ring (4 bold arcs)
    for k in range(4):
        base = math.radians(k * 90.0 + 8.0)
        bm_add_arc_ring(bm_dial, 4.9, 5.75, 0.02, 0.065, base, base + math.radians(74.0), segs=18)
    # Third segmented ring (8 medium arcs)
    for k in range(8):
        base = math.radians(k * 45.0 + 5.0)
        bm_add_arc_ring(bm_dial, 7.1, 7.65, 0.02, 0.065, base, base + math.radians(35.0), segs=10)
    # Outer watch-dial main ring
    bm_add_ring(bm_dial, 9.0, 9.65, 0.02, 0.065, segs=84)
    # 12 Watch Hour Ticks + Radial Tech Circuit Lines extending into inner deck
    for k in range(12):
        ang = math.radians(k * 30.0)
        cx, cy = math.cos(ang), math.sin(ang)
        bm_add_box(bm_dial, (1.8, 0.34, 0.045), loc=(cx * 8.1, cy * 8.1, 0.042), rot=(0, 0, ang))
        # Outer circuit trace spokes (skip diagonal boost pad lanes where k%3 == 1.5, all k*30 are clean!)
        bm_add_box(bm_dial, (5.2, 0.16, 0.04), loc=(cx * 12.6, cy * 12.6, 0.04), rot=(0, 0, ang))
    # Subtle outer border circuit traces along R = 18.8 m
    for k in range(4):
        for offset in (-26.0, 14.0):
            a0 = math.radians(k * 90.0 + offset)
            bm_add_arc_ring(bm_dial, 18.55, 18.82, 0.02, 0.055, a0, a0 + math.radians(12.0), segs=6)
    add_mesh_obj("WatchDial_NeonGraphic", bm_dial, mats["neon_cyan"], col)

    # Soft cyan inner glow rings inside dial
    bm_dial_soft = bmesh.new()
    bm_add_ring(bm_dial_soft, 3.8, 4.65, 0.02, 0.045, segs=64)
    bm_add_ring(bm_dial_soft, 6.0, 6.85, 0.02, 0.045, segs=64)
    add_mesh_obj("WatchDial_SoftGlow", bm_dial_soft, mats["neon_cyan_soft"], col)

    # 6. Segmented Metallic Inner Deck Bumper Curbs with Glowing Cyan Strips & Diagonal Hazard Bars
    bm_curb_body = bmesh.new()
    bm_curb_neon = bmesh.new()
    bm_curb_hazard = bmesh.new()

    # For each quadrant (0..90, 90..180, 180..270, 270..360):
    # Cardinal ramps occupy +/-10 deg around 0, 90, 180, 270
    # Diagonal yellow hazard curb bar sits at 45 +/- 8 deg
    # Two glowing cyan bumper curbs sit on either side of the diagonal hazard bar!
    for q in range(4):
        q_base = q * 90.0
        for (d0, d1) in ((12.0, 34.0), (56.0, 78.0)):
            a0 = math.radians(q_base + d0)
            a1 = math.radians(q_base + d1)
            # Outer metal sloped curb
            bm_add_arc_ring(bm_curb_body, 19.85, 20.65, 0.0, 0.44, a0, a1, segs=10)
            bm_add_arc_ring(bm_curb_body, 19.95, 20.55, 0.44, 0.56, a0 + 0.01, a1 - 0.01, segs=10)
            # Glowing cyan strip embedded on outer & top edge
            bm_add_arc_ring(bm_curb_neon, 20.52, 20.72, 0.16, 0.42, a0 + 0.03, a1 - 0.03, segs=10)
            bm_add_arc_ring(bm_curb_neon, 20.08, 20.42, 0.52, 0.60, a0 + 0.03, a1 - 0.03, segs=10)

        # Diagonal yellow-and-black hazard stripe curb directly behind each Boost Pad (37..53 deg)
        for s in range(7):
            sd0 = q_base + 37.0 + s * 2.25
            sd1 = sd0 + 1.45
            bm_add_arc_ring(
                bm_curb_hazard, 19.85, 20.58, 0.02, 0.18, math.radians(sd0), math.radians(sd1), segs=2
            )

    add_mesh_obj("InnerDeck_Curbs_Body", bm_curb_body, mats["shell_silver"], col)
    add_mesh_obj("InnerDeck_Curbs_CyanLED", bm_curb_neon, mats["neon_cyan"], col)
    add_mesh_obj("InnerDeck_Curbs_Hazard", bm_curb_hazard, mats["hazard_yellow"], col)


# ---------------------------------------------------------------------------
# Component 2: 4 Diagonal Boost Chevron Pads & 4 Cardinal Sleek Jump Ramps
# ---------------------------------------------------------------------------

def build_boost_pads_and_ramps(mats, col):
    # 4 Diagonal Boost Pads (45, 135, 225, 315 deg) — cyan frame + 3 glowing yellow chevrons
    for idx, deg in enumerate((45.0, 135.0, 225.0, 315.0), start=1):
        ang = math.radians(deg)
        rad_dir = Vector((math.cos(ang), math.sin(ang), 0.0))
        tan_dir = Vector((-math.sin(ang), math.cos(ang), 0.0))
        center = rad_dir * 15.2

        bm_base = bmesh.new()
        bm_frame = bmesh.new()
        bm_chev = bmesh.new()

        # Recessed metallic pad body (radial length 5.4 m, width 3.3 m)
        bm_add_box(bm_base, (5.4, 3.3, 0.10), loc=(center.x, center.y, 0.05), rot=(0, 0, ang))

        # Cyan glowing perimeter border bars
        for side in (-1.0, 1.0):
            p = center + tan_dir * (side * 1.56)
            bm_add_box(bm_frame, (5.4, 0.18, 0.14), loc=(p.x, p.y, 0.07), rot=(0, 0, ang))
        for end in (-1.0, 1.0):
            p = center + rad_dir * (end * 2.61)
            bm_add_box(bm_frame, (0.18, 3.3, 0.14), loc=(p.x, p.y, 0.07), rot=(0, 0, ang))

        # 3 Glowing Golden-Yellow Chevrons pointing INWARD toward Watch-Dial center
        for c_i in (-1, 0, 1):
            c_center = center + rad_dir * (c_i * 1.38)
            for side in (-1.0, 1.0):
                wing_ang = ang + side * math.radians(38.0)
                wing_pos = c_center + rad_dir * 0.35 + tan_dir * (side * 0.56)
                bm_add_box(bm_chev, (1.55, 0.36, 0.14), loc=(wing_pos.x, wing_pos.y, 0.085), rot=(0, 0, wing_ang))

        add_mesh_obj(f"BoostPad_{idx}_Base", bm_base, mats["steel_dark"], col)
        add_mesh_obj(f"BoostPad_{idx}_CyanFrame", bm_frame, mats["neon_cyan"], col)
        add_mesh_obj(f"BoostPad_{idx}_Chevrons", bm_chev, mats["neon_gold"], col)

    # 4 Cardinal Sleek Low Jump Ramps (0, 90, 180, 270 deg) straddling R = 20.2 m
    for idx, deg in enumerate((0.0, 90.0, 180.0, 270.0), start=1):
        ang = math.radians(deg)
        # Local frame: X = tangent (ramp travel CCW), Y = radial outward, Z = up
        rot_z = ang + math.pi * 0.5
        center = Vector((math.cos(ang) * 20.2, math.sin(ang) * 20.2, 0.0))
        mat_xform = Matrix.Translation(center) @ Euler((0, 0, rot_z), "XYZ").to_matrix().to_4x4()

        ramp_l = 6.2
        ramp_w = 3.5
        ramp_h = 1.55

        bm_ramp = bmesh.new()
        bm_side = bmesh.new()
        bm_led = bmesh.new()

        # Wedge deck (flush start at x=-ramp_l/2 z=0.02, peak at x=+ramp_l/2 z=ramp_h)
        hl, hw = ramp_l * 0.5, ramp_w * 0.5
        local_pts = [
            Vector((-hl, -hw, 0.02)), Vector((+hl, -hw, 0.02)), Vector((+hl, -hw, ramp_h)),
            Vector((-hl, +hw, 0.02)), Vector((+hl, +hw, 0.02)), Vector((+hl, +hw, ramp_h)),
        ]
        vs = [bm_ramp.verts.new(mat_xform @ p) for p in local_pts]
        bm_ramp.faces.new((vs[0], vs[1], vs[2]))        # side -Y
        bm_ramp.faces.new((vs[5], vs[4], vs[3]))        # side +Y
        bm_ramp.faces.new((vs[0], vs[2], vs[5], vs[3])) # sloped deck
        bm_ramp.faces.new((vs[1], vs[4], vs[5], vs[2])) # vertical back wall
        bm_ramp.faces.new((vs[0], vs[3], vs[4], vs[1])) # bottom

        # Dark structural side guards & underside support ribs
        for side in (-1.0, 1.0):
            y_off = side * (hw + 0.14)
            p_side = [
                Vector((-hl, y_off - 0.14, 0.0)), Vector((+hl, y_off - 0.14, 0.0)), Vector((+hl, y_off - 0.14, ramp_h + 0.12)),
                Vector((-hl, y_off + 0.14, 0.0)), Vector((+hl, y_off + 0.14, 0.0)), Vector((+hl, y_off + 0.14, ramp_h + 0.12)),
            ]
            svs = [bm_side.verts.new(mat_xform @ p) for p in p_side]
            bm_side.faces.new((svs[0], svs[1], svs[2]))
            bm_side.faces.new((svs[5], svs[4], svs[3]))
            bm_side.faces.new((svs[0], svs[2], svs[5], svs[3]))
            bm_side.faces.new((svs[1], svs[4], svs[5], svs[2]))
            bm_side.faces.new((svs[0], svs[3], svs[4], svs[1]))

            # Glowing cyan edge rail strip along sloped edge
            p_a = mat_xform @ Vector((-hl + 0.3, side * (hw + 0.24), 0.16))
            p_b = mat_xform @ Vector((+hl - 0.1, side * (hw + 0.24), ramp_h + 0.06))
            bm_add_strut(bm_led, p_a, p_b, radius=0.075, segs=6)

        add_mesh_obj(f"JumpRamp_{idx}_Deck", bm_ramp, mats["ramp_metal"], col)
        add_mesh_obj(f"JumpRamp_{idx}_Frame", bm_side, mats["steel_dark"], col)
        add_mesh_obj(f"JumpRamp_{idx}_CyanTrim", bm_led, mats["neon_cyan"], col)


# ---------------------------------------------------------------------------
# Component 3: Circular Translucent Cyan Energy Barrier (4 Quadrant Arcs)
# ---------------------------------------------------------------------------

def build_energy_barrier(mats, col):
    bm_base = bmesh.new()
    bm_glass = bmesh.new()
    bm_neon = bmesh.new()
    bm_posts = bmesh.new()

    r_bar = 30.25
    tunnel_half_deg = 9.5  # Clear opening at each 45/135/225/315 deg launch tunnel

    # 4 quadrant barrier arcs centered at 0, 90, 180, 270 deg
    for q_center in (0.0, 90.0, 180.0, 270.0):
        d0 = q_center - 45.0 + tunnel_half_deg
        d1 = q_center + 45.0 - tunnel_half_deg
        a0, a1 = math.radians(d0), math.radians(d1)

        # Solid dark steel base rail (Z = 0..0.48 m)
        bm_add_arc_ring(bm_base, r_bar - 0.30, r_bar + 0.35, 0.0, 0.48, a0, a1, segs=20)
        # Translucent glowing cyan glass shield wall (Z = 0.48..3.35 m)
        bm_add_arc_ring(bm_glass, r_bar - 0.08, r_bar + 0.08, 0.48, 3.38, a0, a1, segs=20)
        # Bright glowing cyan top energy bar & bottom LED line
        bm_add_arc_ring(bm_neon, r_bar - 0.14, r_bar + 0.14, 3.34, 3.56, a0, a1, segs=20)
        bm_add_arc_ring(bm_neon, r_bar - 0.32, r_bar - 0.18, 0.24, 0.42, a0, a1, segs=20)

        # Vertical steel energy pylon dividers along the quadrant (5 posts per arc)
        for p_i in range(5):
            pa = a0 + (a1 - a0) * (p_i / 4.0)
            px, py = math.cos(pa) * r_bar, math.sin(pa) * r_bar
            bm_add_box(bm_posts, (0.52, 0.42, 3.72), loc=(px, py, 1.86), rot=(0, 0, pa))
            # Thin glowing cyan strip on inner face of post
            gx, gy = math.cos(pa) * (r_bar - 0.26), math.sin(pa) * (r_bar - 0.26)
            bm_add_box(bm_neon, (0.08, 0.14, 2.95), loc=(gx, gy, 1.92), rot=(0, 0, pa))

    add_mesh_obj("EnergyBarrier_Base", bm_base, mats["steel_dark"], col)
    add_mesh_obj("EnergyBarrier_Glass", bm_glass, mats["barrier_glass"], col)
    add_mesh_obj("EnergyBarrier_CyanTrim", bm_neon, mats["neon_cyan"], col)
    add_mesh_obj("EnergyBarrier_Pylons", bm_posts, mats["shell_silver"], col)


# ---------------------------------------------------------------------------
# Component 4: 4 Diagonal Master Control Podiums & Vehicle Launch Tunnels
# ---------------------------------------------------------------------------

def build_master_podiums_and_tunnels(mats, col):
    # Match exact anime concept colors:
    # NE (45 deg): Crimson-Red podium + Gold-Amber tunnel
    # NW (135 deg): Cyan-Blue podium + Cyan tunnel
    # SW (225 deg): Ice-Cyan podium + Cyan tunnel
    # SE (315 deg): Golden-Yellow podium + Gold-Amber tunnel
    specs = [
        (1, 135.0, "NW_Cyan", mats["neon_cyan"], mats["podium_glass_cyan"], mats["neon_cyan"]),
        (2, 45.0, "NE_Red", mats["neon_red"], mats["podium_glass_red"], mats["neon_gold"]),
        (3, 315.0, "SE_Gold", mats["neon_gold"], mats["podium_glass_gold"], mats["neon_gold"]),
        (4, 225.0, "SW_Ice", mats["neon_ice"], mats["podium_glass_cyan"], mats["neon_cyan"]),
    ]

    for idx, deg, tag, pod_neon, pod_glass, tun_neon in specs:
        ang = math.radians(deg)
        # Local frame at R = 32.8 m: +X points radially OUTWARD, -X faces ARENA CENTER
        origin = Vector((math.cos(ang) * 32.8, math.sin(ang) * 32.8, 0.0))
        xform = Matrix.Translation(origin) @ Euler((0, 0, ang), "XYZ").to_matrix().to_4x4()

        def local_box(bm, size, lpos):
            m = xform @ Matrix.Translation(lpos) @ Matrix.Diagonal((*size, 1.0))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m)

        def local_cyl(bm, r1, r2, h, lpos, segs=28):
            m = xform @ Matrix.Translation(lpos)
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h, matrix=m)

        bm_shell = bmesh.new()
        bm_dark = bmesh.new()
        bm_tneon = bmesh.new()
        bm_pneon = bmesh.new()
        bm_glass = bmesh.new()

        # --- Lower Car Launch Tunnel (Z = 0..4.5 m) ---
        # Left & right thick armored tunnel portal piers (opening width = 6.2 m clear)
        for side in (-1.0, 1.0):
            local_box(bm_shell, (5.2, 1.85, 4.4), (0.6, side * 4.0, 2.2))
            local_box(bm_dark, (6.2, 0.7, 3.8), (1.4, side * 3.1, 1.9))
            # Glowing tunnel inner wall strip
            local_box(bm_tneon, (5.6, 0.14, 0.28), (1.2, side * 2.75, 0.55))
            local_box(bm_tneon, (5.6, 0.14, 0.22), (1.2, side * 2.75, 3.45))
            # Glowing front portal vertical light edge
            local_box(bm_tneon, (0.24, 0.22, 3.55), (-1.95, side * 3.05, 1.95))

        # Tunnel top lintel beam + recessed interior ceiling & dark launch floor
        local_box(bm_shell, (5.6, 9.8, 1.15), (0.6, 0.0, 4.55))
        local_box(bm_dark, (6.4, 6.2, 0.35), (1.5, 0.0, 3.85))
        local_box(bm_dark, (7.0, 6.6, 0.16), (1.2, 0.0, 0.02))
        local_box(bm_dark, (0.6, 6.2, 4.0), (4.4, 0.0, 2.0))  # tunnel back shutter door
        # Glowing front top portal light bar
        local_box(bm_tneon, (0.24, 6.3, 0.24), (-1.95, 0.0, 3.82))

        # --- Elevated Master Control Podium Deck (Z = 5.15..5.95 m) ---
        # Main cantilevered white-silver deck jutting slightly over tunnel mouth
        local_box(bm_shell, (6.2, 9.2, 0.78), (0.9, 0.0, 5.52))
        local_box(bm_dark, (5.6, 8.6, 0.38), (0.9, 0.0, 5.02))
        # Side architectural wing shoulders connecting podium into stadium tier
        for side in (-1.0, 1.0):
            local_box(bm_shell, (4.8, 1.2, 1.6), (2.2, side * 4.9, 5.4))

        # Circular glowing Master Standing Pad on podium deck
        local_cyl(bm_dark, 2.25, 2.15, 0.18, (0.4, 0.0, 5.96), segs=32)
        local_cyl(bm_pneon, 1.75, 1.75, 0.12, (0.4, 0.0, 6.04), segs=32)

        # Curved U-shaped Transparent Glass Railing + Colored Glowing Top Rail
        # Front glass panel + two side glass wings
        local_box(bm_glass, (0.14, 7.6, 1.65), (-2.05, 0.0, 6.72))
        for side in (-1.0, 1.0):
            local_box(bm_glass, (4.6, 0.14, 1.65), (0.25, side * 3.82, 6.72))
            # Corner metal railing posts
            local_box(bm_dark, (0.28, 0.28, 1.80), (-2.05, side * 3.82, 6.78))
            local_box(bm_dark, (0.28, 0.28, 1.80), (2.55, side * 3.82, 6.78))
            # Glowing team-colored side top rail
            local_box(bm_pneon, (4.7, 0.20, 0.18), (0.25, side * 3.82, 7.60))
        # Glowing team-colored front top rail & lower deck trim
        local_box(bm_pneon, (0.22, 7.8, 0.20), (-2.05, 0.0, 7.60))
        local_box(bm_pneon, (0.18, 8.4, 0.16), (-2.18, 0.0, 5.60))

        add_mesh_obj(f"MasterPodium_{idx}_{tag}_Shell", bm_shell, mats["shell_white"], col)
        add_mesh_obj(f"MasterPodium_{idx}_{tag}_Dark", bm_dark, mats["steel_dark"], col)
        add_mesh_obj(f"LaunchTunnel_{idx}_{tag}_Glow", bm_tneon, tun_neon, col)
        add_mesh_obj(f"MasterPodium_{idx}_{tag}_Neon", bm_pneon, pod_neon, col)
        add_mesh_obj(f"MasterPodium_{idx}_{tag}_Glass", bm_glass, pod_glass, col)


# ---------------------------------------------------------------------------
# Component 5: 2-Tier Curved Stadium Bleacher Grandstands
# ---------------------------------------------------------------------------

def build_stadium_grandstands(mats, col):
    bm_steps = bmesh.new()
    bm_seats = bmesh.new()
    bm_fascia = bmesh.new()
    bm_led = bmesh.new()

    # Lower Tier: 4 curved quadrants between the 4 diagonal Master Podiums
    # (clear +/-12.5 deg at 45, 135, 225, 315 so Master Podiums sit cleanly!)
    lower_rows = 6
    for q_center in (0.0, 90.0, 180.0, 270.0):
        # Split each quadrant into 3 seat sections separated by radial concrete stair aisles
        sections = [(-32.0, -13.0), (-9.5, 9.5), (13.0, 32.0)]
        a_full0 = math.radians(q_center - 33.0)
        a_full1 = math.radians(q_center + 33.0)
        # Concrete stepped risers
        for row in range(lower_rows):
            r_in = 31.2 + row * 1.10
            r_out = r_in + 1.15
            z_top = 3.2 + row * 0.85
            bm_add_arc_ring(bm_steps, r_in, r_out, z_top - 0.90, z_top, a_full0, a_full1, segs=18)
            # Seat rows inside each section
            for (sd0, sd1) in sections:
                sa0 = math.radians(q_center + sd0)
                sa1 = math.radians(q_center + sd1)
                bm_add_arc_ring(bm_seats, r_in + 0.16, r_out - 0.18, z_top, z_top + 0.44, sa0, sa1, segs=7)

    # Mid-Concourse White Fascia Ring wrapping full 360 deg (R = 37.8..39.0 m, Z = 8.0..9.8 m)
    bm_add_ring(bm_fascia, 37.7, 39.2, 7.6, 9.8, segs=72)
    # Glowing cyan accent strips embedded around the mid-concourse fascia
    for k in range(24):
        a0 = math.radians(k * 15.0 + 3.0)
        a1 = math.radians(k * 15.0 + 12.0)
        bm_add_arc_ring(bm_led, 37.55, 37.78, 8.75, 9.15, a0, a1, segs=4)

    # Upper Tier: Full 360-degree stadium bowl divided into 12 bays between the 12 roof ribs!
    upper_rows = 7
    bm_add_ring(bm_steps, 38.8, 46.8, 9.4, 9.9, segs=72)
    for row in range(upper_rows):
        r_in = 39.0 + row * 1.05
        r_out = r_in + 1.12
        z_top = 9.9 + row * 0.86
        bm_add_ring(bm_steps, r_in, r_out, z_top - 0.90, z_top, segs=72)
        for bay in range(12):
            ba0 = math.radians(bay * 30.0 + 4.5)
            ba1 = math.radians(bay * 30.0 + 25.5)
            bm_add_arc_ring(bm_seats, r_in + 0.16, r_out - 0.18, z_top, z_top + 0.45, ba0, ba1, segs=6)

    # Upper perimeter gallery walkway wall
    bm_add_ring(bm_fascia, 46.2, 47.2, 15.2, 16.8, segs=72)

    add_mesh_obj("Stadium_Grandstand_Steps", bm_steps, mats["seat_concrete"], col)
    add_mesh_obj("Stadium_Grandstand_Seats", bm_seats, mats["seat_grey"], col)
    add_mesh_obj("Stadium_Concourse_Fascia", bm_fascia, mats["shell_white"], col)
    add_mesh_obj("Stadium_Concourse_CyanLED", bm_led, mats["neon_cyan"], col)


# ---------------------------------------------------------------------------
# Component 6: Pearl-White Curved Dome Roof, 12 Buttress Ribs, Steel Trusses,
#              Exterior Facade & Grand Hexagonal Main Entrance (View 04!)
# ---------------------------------------------------------------------------

def build_stadium_dome_and_exterior(mats, col):
    bm_plaza = bmesh.new()
    bm_ext_white = bmesh.new()
    bm_ext_silver = bmesh.new()
    bm_ext_dark = bmesh.new()
    bm_ext_neon = bmesh.new()
    bm_roof_shell = bmesh.new()
    bm_ribs = bmesh.new()
    bm_truss = bmesh.new()

    # 1. Wide circular stepped concrete base plaza (R = 54.0 m)
    bm_add_ring(bm_plaza, 30.0, 54.5, -0.80, 0.0, segs=96)
    bm_add_ring(bm_plaza, 48.0, 53.5, 0.0, 0.35, segs=96)

    # 2. Multi-tier Sculpted Exterior Facade (R = 46.6..49.8 m, Z = 0..14.6 m)
    # Leave a clean entrance cutout around 270 deg (-Y front) for the Main Entrance Arch!
    # Lower armored skirt (Z = 0.35..5.6 m)
    ext_lower_prof = [(47.0, 0.35), (49.8, 0.35), (49.6, 3.8), (48.8, 5.4), (47.0, 5.4)]
    bm_add_revolved_profile(bm_ext_white, ext_lower_prof, math.radians(-80.0), math.radians(260.0), segs=64)
    # Mid dark recessed louvre band (Z = 5.4..12.4 m)
    bm_add_ring(bm_ext_dark, 46.6, 48.2, 5.2, 13.4, segs=72)
    # Horizontal silver structural ribs across exterior louvres
    for z_band in (6.4, 7.8, 9.0, 11.4, 12.6):
        bm_add_ring(bm_ext_silver, 47.8, 48.7, z_band, z_band + 0.45, segs=72)
    # Iconic continuous glowing cyan neon band wrapping 360 deg at Z = 9.7..10.4 m!
    bm_add_ring(bm_ext_neon, 48.1, 48.95, 9.75, 10.45, segs=72)
    # Lower horizontal recessed cyan light vents between buttresses
    for bay in range(12):
        if bay == 9:  # Skip front entrance bay (270 deg)
            continue
        ba0 = math.radians(bay * 30.0 + 7.0)
        ba1 = math.radians(bay * 30.0 + 23.0)
        bm_add_arc_ring(bm_ext_neon, 49.45, 49.85, 2.75, 3.25, ba0, ba1, segs=6)
        bm_add_arc_ring(bm_ext_neon, 48.65, 49.05, 5.55, 5.95, ba0, ba1, segs=6)

    # 3. Sleek Pearl-White Curved Dome Roof Canopy (R = 41.8..51.0 m, Z = 13.8..21.8 m)
    # Slim outer dome collar leaving a wide circular open-sky oculus (R = 41.8 m) so ALL 4 Master Podiums
    # and both bleacher tiers are brightly lit & clearly visible from Hero Aerial and Top-Down views!
    dome_profile = [
        (50.8, 13.8),
        (50.4, 16.0),
        (48.8, 18.4),
        (46.2, 20.3),
        (43.6, 21.4),
        (41.8, 21.7),
        (41.8, 20.5),
        (43.8, 20.2),
        (46.6, 18.8),
        (48.6, 16.2),
        (48.8, 13.8),
    ]
    bm_add_revolved_profile(bm_roof_shell, dome_profile, 0.0, 2.0 * math.pi, segs=72)

    # Inner circular roof tension truss ring around wide oculus (R = 40.6..42.0 m, Z = 20.2..21.8 m)
    bm_add_ring(bm_ext_silver, 40.6, 42.0, 21.30, 21.85, segs=72)
    bm_add_ring(bm_ext_silver, 40.6, 41.7, 20.05, 20.48, segs=72)
    # Diagonal steel space-frame truss struts around the inner oculus ring
    n_oc = 60
    for i in range(n_oc):
        a0 = (i / n_oc) * 2.0 * math.pi
        a1 = ((i + 1) / n_oc) * 2.0 * math.pi
        p_b0 = (math.cos(a0) * 41.0, math.sin(a0) * 41.0, 20.25)
        p_t0 = (math.cos(a0) * 41.0, math.sin(a0) * 41.0, 21.55)
        p_b1 = (math.cos(a1) * 41.0, math.sin(a1) * 41.0, 20.25)
        p_t1 = (math.cos(a1) * 41.0, math.sin(a1) * 41.0, 21.55)
        bm_add_strut(bm_truss, p_b0, p_t0, radius=0.14, segs=6)
        bm_add_strut(bm_truss, p_b0, p_t1, radius=0.12, segs=6)

    # 4. 12 Iconic Pearl-White Curved Armored Buttress Roof Ribs + Steel Truss Ladders
    # Spaced every 30 deg: 15, 45, 75, ... so bay centered at 270 deg (-Y) cleanly frames the Main Entrance!
    rib_curve = [
        (52.2, 0.2),
        (52.0, 5.5),
        (51.6, 11.2),
        (51.0, 15.6),
        (49.4, 18.8),
        (46.8, 20.9),
        (43.8, 22.0),
        (40.5, 22.2),
    ]
    inner_truss_curve = [
        (50.4, 0.4),
        (50.2, 5.5),
        (49.8, 11.0),
        (49.2, 15.0),
        (47.4, 17.8),
        (45.0, 19.6),
        (42.6, 20.4),
        (40.6, 20.5),
    ]

    for k in range(12):
        ang = math.radians(k * 30.0 + 15.0)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca

        # Heavy sculpted pearl-white main rib beam
        bm_add_swept_rib(bm_ribs, rib_curve, half_width=1.18, thickness=1.45, angle=ang)

        # Glowing cyan vertical energy slot on outer face of each buttress pier (Z = 4.2..9.6 m)
        gx, gy = ca * 52.58, sa * 52.58
        bm_add_box(bm_ext_neon, (0.28, 0.92, 4.8), loc=(gx, gy, 7.0), rot=(0, 0, ang))
        # Buttress foot plinth anchor block
        fx, fy = ca * 52.3, sa * 52.3
        bm_add_box(bm_ext_silver, (2.6, 3.0, 1.4), loc=(fx, fy, 0.7), rot=(0, 0, ang))

        # Open metallic side steel truss ladders flanking the rib!
        for side in (-1.0, 1.0):
            lat = side * 1.45
            for s_i in range(len(rib_curve) - 1):
                ro0, zo0 = rib_curve[s_i]
                ro1, zo1 = rib_curve[s_i + 1]
                ri0, zi0 = inner_truss_curve[s_i]
                ri1, zi1 = inner_truss_curve[s_i + 1]

                po0 = (ca * ro0 + tx * lat, sa * ro0 + ty * lat, zo0)
                po1 = (ca * ro1 + tx * lat, sa * ro1 + ty * lat, zo1)
                pi0 = (ca * ri0 + tx * lat, sa * ri0 + ty * lat, zi0)
                pi1 = (ca * ri1 + tx * lat, sa * ri1 + ty * lat, zi1)

                bm_add_strut(bm_truss, po0, po1, radius=0.14, segs=6)
                bm_add_strut(bm_truss, pi0, pi1, radius=0.14, segs=6)
                bm_add_strut(bm_truss, po0, pi0, radius=0.11, segs=6)
                bm_add_strut(bm_truss, po0, pi1, radius=0.10, segs=6)

    # 5. Grand Hexagonal Sci-Fi Main Entrance Gateway (at 270 deg / -Y front, matching View 04!)
    ent_ang = math.radians(270.0)
    ent_origin = Vector((0.0, -50.6, 0.0))
    ent_xform = Matrix.Translation(ent_origin) @ Euler((0, 0, ent_ang), "XYZ").to_matrix().to_4x4()

    def ebox(bm, size, lpos, lrot=(0, 0, 0)):
        m = ent_xform @ Matrix.Translation(lpos) @ Euler(lrot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)

    # Outer monumental hexagonal arch shoulders + lintel (local +X is outward toward viewer!)
    for side in (-1.0, 1.0):
        # Outer angled heavy white arch leg
        ebox(bm_ext_white, (4.8, 2.8, 9.2), (1.4, side * 7.6, 4.6), (side * math.radians(16.0), 0, 0))
        # Inner framed portal pier
        ebox(bm_ext_silver, (5.2, 2.0, 6.4), (2.2, side * 5.0, 3.2))
        # Glowing cyan side chevron accents on archway
        ebox(bm_ext_neon, (0.35, 0.45, 5.2), (4.85, side * 5.0, 3.1))
        ebox(bm_ext_neon, (0.35, 0.35, 6.6), (3.85, side * 7.3, 4.8), (side * math.radians(16.0), 0, 0))

    # Top monumental bridge lintel & inner portal hood
    ebox(bm_ext_white, (5.2, 13.6, 2.6), (1.4, 0.0, 9.8))
    ebox(bm_ext_silver, (5.6, 11.4, 1.8), (2.2, 0.0, 6.8))
    # Glowing cyan top arch neon outline
    ebox(bm_ext_neon, (0.35, 10.6, 0.38), (5.02, 0.0, 6.5))
    ebox(bm_ext_neon, (0.35, 11.8, 0.36), (4.02, 0.0, 9.4))
    # Glowing cyan interior foyer floor & back wall glow
    ebox(bm_ext_neon, (6.2, 8.2, 0.16), (0.8, 0.0, 0.55))
    ebox(bm_ext_neon, (0.35, 8.2, 5.4), (-1.8, 0.0, 3.3))
    # Stepped entrance stairs leading up into foyer
    for step_i in range(4):
        ebox(bm_plaza, (1.1, 8.4, 0.20), (4.6 - step_i * 0.75, 0.0, 0.10 + step_i * 0.15))

    add_mesh_obj("Stadium_Plaza_Base", bm_plaza, mats["concrete_plaza"], col)
    add_mesh_obj("Stadium_Exterior_WhiteShell", bm_ext_white, mats["shell_white"], col, smooth=True)
    add_mesh_obj("Stadium_Exterior_SilverTrim", bm_ext_silver, mats["shell_silver"], col)
    add_mesh_obj("Stadium_Exterior_DarkLouvres", bm_ext_dark, mats["steel_dark"], col)
    add_mesh_obj("Stadium_Exterior_CyanNeon", bm_ext_neon, mats["neon_cyan"], col)
    add_mesh_obj("Stadium_Dome_RoofShell", bm_roof_shell, mats["shell_white"], col, smooth=True)
    add_mesh_obj("Stadium_Dome_12Ribs", bm_ribs, mats["shell_white"], col)
    add_mesh_obj("Stadium_Steel_Trusses", bm_truss, mats["steel_truss"], col)


# ---------------------------------------------------------------------------
# Component 7: Floating Circular Holographic Jumbotron Ring & Cables
# ---------------------------------------------------------------------------

def build_jumbotron_ring(mats, col):
    bm_frame = bmesh.new()
    bm_screen = bmesh.new()
    bm_neon = bmesh.new()
    bm_cables = bmesh.new()

    r_in, r_out = 9.4, 10.4
    z_bot, z_top = 20.6, 24.0

    # Upper & lower dark steel structural bezel rings
    bm_add_ring(bm_frame, r_in - 0.16, r_out + 0.16, z_bot, z_bot + 0.44, segs=64)
    bm_add_ring(bm_frame, r_in - 0.16, r_out + 0.16, z_top - 0.44, z_top, segs=64)

    # Double-sided holographic cyan display drum (inner & outer glowing screens)
    bm_add_ring(bm_screen, r_in, r_out, z_bot + 0.44, z_top - 0.44, segs=64)

    # Bright cyan geometric tech circuit lines & panel dividers on screen
    bm_add_ring(bm_neon, r_in - 0.06, r_out + 0.06, z_bot + 0.44, z_bot + 0.60, segs=64)
    bm_add_ring(bm_neon, r_in - 0.06, r_out + 0.06, z_top - 0.60, z_top - 0.44, segs=64)
    for k in range(12):
        ang = math.radians(k * 30.0)
        ca, sa = math.cos(ang), math.sin(ang)
        bm_add_box(bm_frame, (1.25, 0.22, 3.45), loc=(ca * 9.9, sa * 9.9, 22.3), rot=(0, 0, ang))
        # Mid-screen geometric neon circuit bars
        a0 = math.radians(k * 30.0 + 4.0)
        a1 = math.radians(k * 30.0 + 26.0)
        z_mid = 22.0 if (k % 2 == 0) else 22.6
        bm_add_arc_ring(bm_neon, r_out - 0.02, r_out + 0.08, z_mid, z_mid + 0.22, a0, a1, segs=5)
        bm_add_arc_ring(bm_neon, r_in - 0.08, r_in + 0.02, z_mid, z_mid + 0.22, a0, a1, segs=5)

    # 4 Thin Steel Suspension Cables rising cleanly to upper oculus ring
    for deg in (45.0, 135.0, 225.0, 315.0):
        ang = math.radians(deg)
        ca, sa = math.cos(ang), math.sin(ang)
        p_j = (ca * 9.9, sa * 9.9, z_top)
        p_r = (ca * 40.8, sa * 40.8, 21.6)
        bm_add_strut(bm_cables, p_j, p_r, radius=0.08, segs=6)

    add_mesh_obj("Jumbotron_Frame", bm_frame, mats["steel_dark"], col)
    add_mesh_obj("Jumbotron_HoloScreen", bm_screen, mats["jumbotron_screen"], col)
    add_mesh_obj("Jumbotron_CyanCircuit", bm_neon, mats["neon_cyan"], col)
    add_mesh_obj("Jumbotron_Cables", bm_cables, mats["steel_truss"], col)


# ---------------------------------------------------------------------------
# Master Assembly
# ---------------------------------------------------------------------------

def build_anime_watch_car_arena(mats):
    root = make_collection("WatchCar_BattleLeague_Arena")
    build_arena_floor(mats, make_collection("01_ArenaFloor_WatchDial", root))
    build_boost_pads_and_ramps(mats, make_collection("02_BoostPads_JumpRamps", root))
    build_energy_barrier(mats, make_collection("03_EnergyBarrier", root))
    build_master_podiums_and_tunnels(mats, make_collection("04_MasterPodiums_Tunnels", root))
    build_stadium_grandstands(mats, make_collection("05_Grandstands", root))
    build_stadium_dome_and_exterior(mats, make_collection("06_DomeRoof_Exterior", root))
    build_jumbotron_ring(mats, make_collection("07_Jumbotron_Ring", root))


# ---------------------------------------------------------------------------
# Cycles Bright Daytime Anime-Studio Lighting & Multi-Angle Renderer
# ---------------------------------------------------------------------------

def enable_gpu_cycles(scene):
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except Exception:
        return False
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type != "CPU"]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type != "CPU"
                scene.cycles.device = "GPU"
                return True
        except Exception:
            continue
    return False


def setup_daytime_render_env(res_x, res_y, samples, use_gpu=False):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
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

    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_direct = 8.0
    scene.cycles.sample_clamp_indirect = 2.5
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    transforms = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
    scene.view_settings.view_transform = "AgX" if "AgX" in transforms else "Filmic"
    scene.view_settings.exposure = 0.15

    # Clean Bright Daytime White-Sky Backdrop (matching the 4 anime concept views!)
    world = bpy.data.worlds.new("AnimeDaylightSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.94, 0.96, 0.99, 1.0)
    cr.elements[1].position = 0.85
    cr.elements[1].color = (0.86, 0.92, 0.99, 1.0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.15
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    env_col = make_collection("RenderEnvOnly")

    # Crisp daylight sun key light
    sun_d = bpy.data.lights.new("DaylightSun", type="SUN")
    sun_d.energy = 3.2
    sun_d.angle = math.radians(2.5)
    sun_d.color = (1.0, 0.98, 0.95)
    sun_o = bpy.data.objects.new("DaylightSun", sun_d)
    env_col.objects.link(sun_o)
    sun_o.rotation_euler = Euler((math.radians(48.0), math.radians(16.0), math.radians(-32.0)), "XYZ")

    # Soft overhead daylight dome fill so recessed bleachers & floor stay super clean (low noise!)
    fill_d = bpy.data.lights.new("SkyFill", type="AREA")
    fill_d.shape = "DISK"
    fill_d.size = 90.0
    fill_d.energy = 110000.0
    fill_d.color = (0.90, 0.95, 1.0)
    fill_o = bpy.data.objects.new("SkyFill", fill_d)
    env_col.objects.link(fill_o)
    fill_o.location = Vector((-25.0, 20.0, 82.0))
    fill_o.rotation_euler = (Vector((0, 0, 2)) - fill_o.location).to_track_quat("-Z", "Y").to_euler()

    # Subtle bloom for glowing cyan Watch-Dial & boost chevrons
    try:
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        rl = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "MEDIUM"
        glare.threshold = 2.4
        glare.size = 6
        glare.mix = -0.45
        comp = tree.nodes.new("CompositorNodeComposite")
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception:
        pass

    return env_col


def render_camera(name, loc, target, lens, out_path, ortho_scale=None):
    scene = bpy.context.scene
    cdata = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cdata.type = "ORTHO"
        cdata.ortho_scale = ortho_scale
    else:
        cdata.type = "PERSP"
        cdata.lens = lens
    cdata.clip_end = 800.0
    cam = bpy.data.objects.new(name, cdata)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = out_path
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    bpy.ops.render.render(write_still=True)


def export_stadium_glb(out_glb):
    os.makedirs(os.path.dirname(os.path.abspath(out_glb)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format="GLB",
        export_materials="EXPORT",
        export_yup=True,
        export_apply=True,
    )
    kb = os.path.getsize(out_glb) / 1024.0
    polys = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    max_part = max((len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), default=0)
    print(f"[GLB] Exported {out_glb} ({kb:.1f} KB, {polys:,} polys across {len(bpy.data.objects)} modular parts, max part={max_part:,})")


def main():
    argv = sys.argv
    args = argv[argv.index("--") + 1 :] if "--" in argv else []

    out_glb = "assets/3d/map/watch_car_arena.glb"
    out_hero = "docs/renders/sculta_arena_pbr.png"
    out_pov = "docs/renders/blender_arena_track_pov.png"
    out_top = "docs/renders/blender_arena_topdown.png"
    out_ext = "docs/renders/blender_arena_exterior.png"
    use_gpu = False
    res_x, res_y = 1280, 720
    samples = 24

    i = 0
    while i < len(args):
        a = args[i]
        if a == "--glb":
            out_glb = args[i + 1]; i += 2
        elif a == "--hero":
            out_hero = args[i + 1]; i += 2
        elif a == "--pov":
            out_pov = args[i + 1]; i += 2
        elif a == "--topdown":
            out_top = args[i + 1]; i += 2
        elif a == "--exterior":
            out_ext = args[i + 1]; i += 2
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
    build_anime_watch_car_arena(mats)

    # 1. Export clean modular Roblox-ready .glb BEFORE adding render-only lights
    if out_glb:
        export_stadium_glb(out_glb)

    # 2. Render all 4 angles matching docs/concepts/arena_anime/01..04
    setup_daytime_render_env(res_x, res_y, samples, use_gpu=use_gpu)

    if out_hero:
        # Aerial 3/4 framing ALL 4 Master Podiums, Watch-Dial, bleachers, white roof ring & Jumbotron!
        render_camera("HeroAerialCam", (0.0, -96.0, 90.0), (0.0, 1.0, 4.0), 34.0, out_hero)
        print(f"[Render] Hero Aerial -> {out_hero}")

    if out_pov:
        # Ground-level Track POV on outer track showing curved track, jump ramp, dial, NW/NE podiums & floating Jumbotron!
        render_camera("TrackPOVCam", (-4.0, -27.2, 4.5), (1.0, 12.0, 7.6), 19.5, out_pov)
        print(f"[Render] Track POV -> {out_pov}")

    if out_top:
        # Pure 90-deg Top-Down framing entire circular stadium dome with clean white margin (16:9 ortho_scale=205)
        render_camera("TopDownCam", (0.0, -0.01, 160.0), (0.0, 0.0, 0.0), 50.0, out_top, ortho_scale=205.0)
        print(f"[Render] Top-Down 90 -> {out_top}")

    if out_ext:
        # Exterior 3/4 framing entire circular stadium, stepped concrete plaza, Main Entrance & Jumbotron!
        render_camera("ExteriorCam", (22.0, -148.0, 48.0), (0.0, 0.0, 10.0), 40.0, out_ext)
        print(f"[Render] Exterior Side -> {out_ext}")


if __name__ == "__main__":
    main()
