#!/usr/bin/env python3
"""
gameRblx — Sculta 0.4.7 Class-A V4 Watch Car CAD Generator (All 13 Stage-1 Cars).

Generates strict watertight manifold (.sculta -> .glb, WT=ok NM=0) Roblox-ready
Watch Cars directly faithful to the 13 approved Stage-1 concept drawings in
docs/concepts/selected_13_input/*.png.

Key V4 CAD upgrades over V2/V3:
  1. Silky 40-station Catmull-Rom parametric body hulls (4 distinct archetypes:
     razor, fluid, chrono_gt, faceted) with exact double-knot character creases
     and ZERO blobby subsurf or jagged CSG door/bumper cuts.
  2. Exact surface projection (hull_top_z / hull_flank_x / canopy_eval) using
     Sculta's `sheet()` and `sweep(profile, nurbs(...))` so roof caps, A/C
     pillars, headlights, LED DRLs, hood crests, louver vents, and side blades
     hug the curving bodywork with 0.0mm floating gap.
  3. True closed-profile `revolve()` concave deep-dish tires & forged alloy rims
     with 6 distinct spoke designs + vented brake rotors & calipers, tucked
     flush inside swept wheel-arch fender flares (all 4 tires sit at Z = 0.0).
  4. Unique hand-crafted wings, fender fins, front intake motifs, and side-scoop
     sculptures tailored specifically to each of the 13 concept art drawings.

Usage:
  python3 tools/sculta/build_all_stage1_cars_v4.py [--only 06_metal,01_fire] [--render-quad] [--no-build]
"""

import argparse
import json
import math
import os
import subprocess
import sys

SCULTA_DIR = "assets/sculta/cars"
GLB_DIR = "assets/3d/cars"
QUAD_DIR = "docs/renders/sculta_cars"

# Exact axle & wheel stance (Z-up, meters, Watch Car bold muscular proportions)
YF = -1.24
YR = 1.18
RF_TIRE = 0.430
RR_TIRE = 0.455
RF_RIM = 0.322
RR_RIM = 0.342
WF_TIRE = 0.285
WR_TIRE = 0.325
XF_OUT = 1.045  # Flush front fender stance
XR_OUT = 1.095  # Staggered wide rear haunch stance


# ---------------------------------------------------------------------------
# Formatting & Catmull-Rom Interpolation Helpers
# ---------------------------------------------------------------------------

def f4(v):
    return f"{v:.4f}"


def pt2(x, y):
    return f"({x:.4f},{y:.4f})"


def pt3(x, y, z):
    return f"({x:.4f},{y:.4f},{z:.4f})"


def rgb_str(c):
    return f"({c[0]:.3f},{c[1]:.3f},{c[2]:.3f})"


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def catmull_rom(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def eval_curve(keys, x, linear=False):
    """Evaluate a sorted list of (x_i, tuple_or_float) with Catmull-Rom (or linear) interpolation."""
    if x <= keys[0][0]:
        return keys[0][1]
    if x >= keys[-1][0]:
        return keys[-1][1]
    i = 0
    while i < len(keys) - 2 and x > keys[i + 1][0]:
        i += 1
    x1, v1 = keys[i]
    x2, v2 = keys[i + 1]
    t = (x - x1) / max(x2 - x1, 1e-9)
    if linear:
        if isinstance(v1, (tuple, list)):
            return tuple(lerp(a, b, t) for a, b in zip(v1, v2))
        return lerp(v1, v2, t)
    v0 = keys[max(0, i - 1)][1]
    v3 = keys[min(len(keys) - 1, i + 2)][1]
    if isinstance(v1, (tuple, list)):
        return tuple(catmull_rom(a, b, c, d, t) for a, b, c, d in zip(v0, v1, v2, v3))
    return catmull_rom(v0, v1, v2, v3, t)


# ---------------------------------------------------------------------------
# Parametric Body Hull Surface (4 Distinct Archetypes)
# Key tuple per station y:
#   (x_val, x_peak, x_shld, x_mid, x_rock, x_bel, z_ctr, z_val, z_peak, z_shld, z_mid, z_bel)
# ---------------------------------------------------------------------------

HULL_KEYS_RAZOR = [
    (-2.08, (0.12, 0.22, 0.28, 0.28, 0.22, 0.16, 0.37, 0.36, 0.40, 0.37, 0.31, 0.26)),
    (-1.98, (0.28, 0.56, 0.72, 0.76, 0.66, 0.52, 0.42, 0.40, 0.49, 0.44, 0.34, 0.26)),
    (-1.82, (0.38, 0.74, 0.91, 0.96, 0.88, 0.74, 0.48, 0.45, 0.65, 0.59, 0.44, 0.22)),
    (-1.58, (0.42, 0.82, 1.00, 1.05, 0.96, 0.84, 0.54, 0.50, 0.84, 0.78, 0.54, 0.15)),
    (-1.24, (0.43, 0.84, 1.03, 1.09, 0.99, 0.87, 0.59, 0.55, 0.93, 0.88, 0.59, 0.145)),
    (-0.90, (0.41, 0.80, 0.98, 1.03, 0.94, 0.85, 0.64, 0.60, 0.86, 0.80, 0.55, 0.145)),
    (-0.56, (0.40, 0.76, 0.94, 0.93, 0.90, 0.83, 0.68, 0.65, 0.77, 0.72, 0.52, 0.145)),
    (-0.10, (0.40, 0.75, 0.92, 0.87, 0.86, 0.81, 0.71, 0.69, 0.76, 0.71, 0.52, 0.145)),
    ( 0.36, (0.41, 0.76, 0.93, 0.84, 0.85, 0.81, 0.74, 0.72, 0.80, 0.75, 0.54, 0.145)),
    ( 0.52, (0.42, 0.79, 0.97, 0.89, 0.90, 0.83, 0.75, 0.73, 0.84, 0.79, 0.56, 0.148)),
    ( 0.68, (0.44, 0.85, 1.06, 1.09, 1.01, 0.90, 0.77, 0.75, 0.92, 0.87, 0.61, 0.155)),
    ( 1.18, (0.45, 0.88, 1.10, 1.15, 1.06, 0.93, 0.83, 0.80, 1.01, 0.96, 0.65, 0.175)),
    ( 1.62, (0.42, 0.83, 1.04, 1.08, 0.97, 0.85, 0.82, 0.79, 0.95, 0.89, 0.61, 0.22)),
    ( 1.88, (0.36, 0.73, 0.91, 0.93, 0.84, 0.72, 0.78, 0.76, 0.86, 0.79, 0.54, 0.27)),
    ( 1.98, (0.30, 0.64, 0.80, 0.81, 0.72, 0.60, 0.75, 0.73, 0.80, 0.73, 0.50, 0.30)),
]

HULL_KEYS_FLUID = [
    (-2.06, (0.14, 0.28, 0.36, 0.36, 0.28, 0.20, 0.36, 0.35, 0.40, 0.37, 0.30, 0.25)),
    (-1.95, (0.30, 0.60, 0.76, 0.80, 0.70, 0.54, 0.42, 0.40, 0.50, 0.45, 0.35, 0.24)),
    (-1.76, (0.40, 0.78, 0.95, 1.00, 0.91, 0.76, 0.49, 0.46, 0.68, 0.62, 0.45, 0.20)),
    (-1.52, (0.44, 0.85, 1.04, 1.09, 0.99, 0.86, 0.55, 0.52, 0.875, 0.815, 0.55, 0.15)),
    (-1.24, (0.45, 0.86, 1.06, 1.11, 1.01, 0.88, 0.59, 0.56, 0.950, 0.900, 0.59, 0.145)),
    (-0.88, (0.42, 0.81, 1.00, 1.03, 0.95, 0.85, 0.63, 0.60, 0.865, 0.805, 0.54, 0.145)),
    (-0.48, (0.40, 0.76, 0.95, 0.92, 0.89, 0.82, 0.67, 0.64, 0.76, 0.71, 0.52, 0.145)),
    ( 0.00, (0.40, 0.75, 0.94, 0.86, 0.86, 0.80, 0.70, 0.68, 0.76, 0.71, 0.52, 0.145)),
    ( 0.42, (0.42, 0.78, 0.98, 0.89, 0.89, 0.82, 0.74, 0.72, 0.83, 0.78, 0.55, 0.148)),
    ( 0.72, (0.45, 0.87, 1.08, 1.11, 1.03, 0.91, 0.78, 0.75, 0.93, 0.88, 0.62, 0.158)),
    ( 1.18, (0.46, 0.90, 1.12, 1.16, 1.07, 0.94, 0.82, 0.79, 1.01, 0.96, 0.66, 0.175)),
    ( 1.64, (0.43, 0.85, 1.06, 1.10, 1.00, 0.86, 0.81, 0.78, 0.96, 0.90, 0.62, 0.22)),
    ( 1.90, (0.36, 0.74, 0.92, 0.95, 0.85, 0.72, 0.76, 0.74, 0.87, 0.80, 0.54, 0.27)),
    ( 1.99, (0.30, 0.64, 0.80, 0.82, 0.72, 0.60, 0.73, 0.71, 0.81, 0.74, 0.50, 0.30)),
]

HULL_KEYS_FACETED = [
    (-2.10, (0.10, 0.20, 0.26, 0.26, 0.20, 0.14, 0.39, 0.37, 0.41, 0.38, 0.31, 0.26)),
    (-1.96, (0.28, 0.58, 0.74, 0.78, 0.68, 0.54, 0.46, 0.42, 0.52, 0.47, 0.36, 0.26)),
    (-1.74, (0.40, 0.78, 0.96, 1.01, 0.92, 0.78, 0.54, 0.48, 0.73, 0.67, 0.47, 0.19)),
    (-1.48, (0.43, 0.84, 1.03, 1.08, 0.99, 0.86, 0.60, 0.53, 0.905, 0.855, 0.57, 0.155)),
    (-1.24, (0.44, 0.86, 1.06, 1.11, 1.01, 0.88, 0.63, 0.56, 0.965, 0.915, 0.61, 0.15)),
    (-1.00, (0.43, 0.83, 1.02, 1.06, 0.97, 0.86, 0.66, 0.60, 0.920, 0.870, 0.58, 0.15)),
    (-0.78, (0.42, 0.80, 0.98, 1.00, 0.93, 0.85, 0.68, 0.62, 0.86, 0.80, 0.55, 0.15)),
    (-0.20, (0.41, 0.76, 0.94, 0.89, 0.88, 0.82, 0.72, 0.68, 0.79, 0.74, 0.54, 0.15)),
    ( 0.42, (0.42, 0.78, 0.95, 0.87, 0.88, 0.82, 0.76, 0.73, 0.85, 0.80, 0.56, 0.15)),
    ( 0.68, (0.45, 0.87, 1.08, 1.11, 1.02, 0.91, 0.79, 0.76, 0.94, 0.89, 0.62, 0.16)),
    ( 1.18, (0.46, 0.90, 1.12, 1.16, 1.06, 0.94, 0.85, 0.81, 1.02, 0.97, 0.66, 0.18)),
    ( 1.68, (0.42, 0.84, 1.04, 1.08, 0.98, 0.86, 0.84, 0.80, 0.96, 0.90, 0.62, 0.23)),
    ( 1.98, (0.30, 0.65, 0.82, 0.84, 0.74, 0.62, 0.77, 0.74, 0.83, 0.76, 0.52, 0.30)),
]

ARCH_KEYS = {
    "razor": (HULL_KEYS_RAZOR, False, True),      # (keys, linear_y, double_crease)
    "fluid": (HULL_KEYS_FLUID, False, False),
    "chrono_gt": (HULL_KEYS_FLUID, False, False),
    "faceted": (HULL_KEYS_FACETED, True, False),
}


def eval_hull_params(y, arch="razor"):
    keys, linear_y, _ = ARCH_KEYS[arch]
    vals = list(eval_curve(keys, y, linear=linear_y))
    # Clamp strictly to prevent any Catmull-Rom overshoot self-intersection
    x_val = max(0.06, vals[0])
    x_peak = max(x_val + 0.06, vals[1])
    x_shld = max(x_peak + 0.04, vals[2])
    x_mid = max(0.10, vals[3])
    x_rock = max(0.09, vals[4])
    x_bel = max(0.06, min(x_rock - 0.01, vals[5]))
    z_bel = clamp(vals[11], 0.12, 0.36)
    z_ctr = max(z_bel + 0.08, vals[6])
    z_val = max(z_bel + 0.07, vals[7])
    z_peak = max(z_bel + 0.10, vals[8])
    z_shld = max(z_bel + 0.08, vals[9])
    z_mid = clamp(vals[10], z_bel + 0.04, z_shld - 0.03)
    return (x_val, x_peak, x_shld, x_mid, x_rock, x_bel, z_ctr, z_val, z_peak, z_shld, z_mid, z_bel)


def hull_half_profile(y, arch="razor"):
    """Return ordered (x, z) half-profile from top-center (x=0) down to bottom-center (x=0)."""
    _, _, crease = ARCH_KEYS[arch]
    xv, xp, xs, xm, xr, xb, zc, zv, zp, zs, zm, zb = eval_hull_params(y, arch)
    z_rock = zb + 0.075
    if arch == "faceted":
        # Crisp angular diamond-cut stealth planes!
        return [
            (0.0, zc),
            (xv, zv),
            (lerp(xv, xp, 0.60), lerp(zv, zp, 0.72)),
            (xp, zp),
            (xs, zs),
            (xm, zm),
            (xr, z_rock),
            (xb, zb),
            (0.0, zb),
        ]
    # Smooth Class-A automotive cross-section with gentle rounded crown + optional micro-crease
    c_dx = 0.012 if crease else 0.045
    return [
        (0.0, zc),
        (xv * 0.48, lerp(zc, zv, 0.42)),
        (xv - c_dx, lerp(zc, zv, 0.96)),
        (xv + c_dx, lerp(zv, zp, 0.06)),
        (lerp(xv, xp, 0.42), lerp(zv, zp, 0.56)),
        (lerp(xv, xp, 0.76), lerp(zv, zp, 0.92)),
        (xp, zp),
        (lerp(xp, xs, 0.55), lerp(zp, zs, 0.40)),
        (xs, zs),
        (lerp(xs, xm, 0.45), lerp(zs, zm, 0.48)),
        (xm, zm),
        (lerp(xm, xr, 0.58), lerp(zm, z_rock, 0.55)),
        (xr, z_rock),
        (xb, zb),
        (0.0, zb),
    ]


def hull_top_z(x, y, arch="razor"):
    """Exact height Z on the upper hull surface at (x, y) for flush sheet/sweep projection."""
    ax = abs(x)
    prof = hull_half_profile(y, arch)
    # Upper surface runs from index 0 (x=0) until x stops increasing (shoulder)
    for i in range(len(prof) - 1):
        x0, z0 = prof[i]
        x1, z1 = prof[i + 1]
        if x1 < x0 - 1e-5:
            return z0
        if ax <= x1 + 1e-6:
            t = (ax - x0) / max(x1 - x0, 1e-9)
            return lerp(z0, z1, clamp(t, 0.0, 1.0))
    return prof[0][1]


def hull_flank_x(y, z, arch="razor"):
    """Exact outer flank |X| at (y, z) for flush side-door blades, slashes, & scoops."""
    prof = hull_half_profile(y, arch)
    # Find shoulder apex index (max x before going down)
    sh_idx = max(range(len(prof) - 1), key=lambda k: prof[k][0])
    flank = prof[max(0, sh_idx - 2) : len(prof) - 1]
    if z >= flank[0][1]:
        return flank[0][0]
    if z <= flank[-1][1]:
        return flank[-1][0]
    for i in range(len(flank) - 1):
        x0, z0 = flank[i]
        x1, z1 = flank[i + 1]
        if z1 <= z <= z0:
            t = (z0 - z) / max(z0 - z1, 1e-9)
            return lerp(x0, x1, t)
    return flank[-1][0]


# ---------------------------------------------------------------------------
# Parametric Greenhouse Canopy Surface (Standard vs Chrono Bubble Dome)
# Key tuple: (y, x_base, x_roof, z_base, z_roof_edge, z_roof_ctr)
# ---------------------------------------------------------------------------

CANOPY_KEYS_STD = [
    (-0.92, (0.58, 0.42, 0.62, 0.66, 0.68)),
    (-0.76, (0.64, 0.47, 0.65, 0.76, 0.80)),
    (-0.54, (0.70, 0.51, 0.68, 0.93, 0.98)),
    (-0.30, (0.73, 0.53, 0.70, 1.08, 1.14)),
    (-0.08, (0.74, 0.54, 0.71, 1.155, 1.215)),
    ( 0.18, (0.73, 0.53, 0.72, 1.185, 1.245)),
    ( 0.46, (0.71, 0.50, 0.74, 1.165, 1.225)),
    ( 0.74, (0.66, 0.44, 0.76, 1.105, 1.165)),
    ( 1.02, (0.58, 0.36, 0.78, 1.015, 1.065)),
    ( 1.28, (0.48, 0.28, 0.79, 0.925, 0.960)),
    ( 1.48, (0.38, 0.22, 0.79, 0.855, 0.875)),
]

CANOPY_KEYS_CHRONO = [
    (-0.98, (0.62, 0.42, 0.62, 0.68, 0.72)),
    (-0.78, (0.69, 0.50, 0.65, 0.84, 0.92)),
    (-0.50, (0.75, 0.56, 0.68, 1.06, 1.18)),
    (-0.18, (0.78, 0.59, 0.70, 1.20, 1.325)),
    ( 0.16, (0.77, 0.58, 0.72, 1.225, 1.345)),
    ( 0.52, (0.73, 0.53, 0.74, 1.185, 1.295)),
    ( 0.86, (0.65, 0.44, 0.76, 1.095, 1.185)),
    ( 1.18, (0.54, 0.33, 0.78, 0.975, 1.035)),
    ( 1.46, (0.40, 0.22, 0.79, 0.865, 0.895)),
]


def eval_canopy(y, bubble=False):
    keys = CANOPY_KEYS_CHRONO if bubble else CANOPY_KEYS_STD
    xb, xr, zb, zre, zrc = eval_curve(keys, y, linear=False)
    xb = max(0.18, xb)
    xr = clamp(xr, 0.10, xb - 0.04)
    zb = max(0.56, zb)
    zre = max(zb + 0.02, zre)
    zrc = max(zre + 0.01, zrc)
    return (xb, xr, zb, zre, zrc)


def canopy_roof_z(x, y, bubble=False):
    xb, xr, zb, zre, zrc = eval_canopy(y, bubble=bubble)
    u = clamp(abs(x) / max(xr, 1e-6), 0.0, 1.0)
    return lerp(zrc, zre, u * u)


# ---------------------------------------------------------------------------
# Sculta Code Emission Primitives
# ---------------------------------------------------------------------------

def emit_loft(stations_xz, y_list):
    """Build Sculta loft([(y, [(x, -z), ...])]) | rot(-90, 0, 0)."""
    rows = []
    segs = len(stations_xz[0])
    for y, pts in zip(y_list, stations_xz):
        pstr = ", ".join(pt2(x, -z) for (x, z) in pts)
        rows.append(f"  ({y:.4f}, [{pstr}])")
    return f"loft([\n" + ",\n".join(rows) + f"\n], segs={segs}) | rot(-90, 0, 0)"


def emit_sheet(grid_rows, thickness=0.018):
    """Build Sculta watertight curved sheet([[(x,y,z),...],...], t=thickness)."""
    lines = []
    for row in grid_rows:
        lines.append("  [" + ", ".join(pt3(x, y, z) for (x, y, z) in row) + "]")
    return f"sheet([\n" + ",\n".join(lines) + f"\n], t={thickness:.4f})"


def emit_sweep(profile_2d, path_3d, segs=24, scale_end=1.0, twist=0.0):
    p2 = "[" + ", ".join(pt2(x, y) for (x, y) in profile_2d) + "]"
    p3 = "[" + ", ".join(pt3(x, y, z) for (x, y, z) in path_3d) + "]"
    if len(path_3d) >= 4:
        return f"sweep({p2}, nurbs({p3}, segs={segs}), scale_end={scale_end:.3f}, twist={twist:.2f})"
    return f"sweep({p2}, {p3}, scale_end={scale_end:.3f}, twist={twist:.2f})"


def emit_oct_profile(rx, rz):
    return [(rx * math.cos(a), rz * math.sin(a)) for a in [i * math.pi / 4.0 + math.pi / 8.0 for i in range(8)]]


def emit_rect_profile(rx, rz, ch=0.25):
    cx, cz = rx * ch, rz * ch
    return [
        (-rx + cx, -rz), (rx - cx, -rz), (rx, -rz + cz), (rx, rz - cz),
        (rx - cx, rz), (-rx + cx, rz), (-rx, rz - cz), (-rx, -rz + cz),
    ]


def emit_extrude_2d(pts, z0, z1, bevel_w=0.0):
    pstr = "[" + ", ".join(pt2(x, y) for (x, y) in pts) + "]"
    s = f"extrude2d({pstr}, z0={z0:.4f}, z1={z1:.4f})"
    if bevel_w > 0:
        s += f" | bevel(all, {bevel_w:.4f})"
    return s


def emit_surface_patch_top(quad_xy, arch, nu=8, nv=6, z_off=0.008, thickness=0.016, mirror_x=False):
    """Project a 2D quad [p00, p10, p11, p01] onto hull_top_z(x, y) as a watertight curved sheet."""
    p00, p10, p11, p01 = quad_xy
    sx = -1.0 if mirror_x else 1.0
    grid = []
    for iv in range(nv):
        v = iv / float(nv - 1)
        row = []
        for iu in range(nu):
            u = iu / float(nu - 1)
            x = lerp(lerp(p00[0], p10[0], u), lerp(p01[0], p11[0], u), v) * sx
            y = lerp(lerp(p00[1], p10[1], u), lerp(p01[1], p11[1], u), v)
            z = hull_top_z(x, y, arch) + z_off
            row.append((x, y, z))
        grid.append(row)
    return emit_sheet(grid, thickness=thickness)


def emit_surface_patch_flank(quad_yz, arch, nu=8, nv=5, x_off=0.010, thickness=0.016, side=1.0):
    """Project a 2D (y, z) quad onto outer flank |x| = hull_flank_x(y, z)."""
    p00, p10, p11, p01 = quad_yz
    grid = []
    for iv in range(nv):
        v = iv / float(nv - 1)
        row = []
        for iu in range(nu):
            u = iu / float(nu - 1)
            y = lerp(lerp(p00[0], p10[0], u), lerp(p01[0], p11[0], u), v)
            z = lerp(lerp(p00[1], p10[1], u), lerp(p01[1], p11[1], u), v)
            x = (hull_flank_x(y, z, arch) + x_off) * side
            row.append((x, y, z))
        grid.append(row)
    return emit_sheet(grid, thickness=thickness)


def emit_mat(name, color, metallic=0.2, roughness=0.3, emissive=None, alpha=1.0, transmission=0.0):
    parts = [f'"{name}"', f"color={rgb_str(color)}", f"metallic={metallic:.3f}", f"roughness={roughness:.3f}"]
    if emissive is not None:
        parts.append(f"emissive={rgb_str(emissive)}")
    if alpha < 0.999:
        parts.append(f"alpha={alpha:.3f}")
    if transmission > 0.001:
        parts.append(f"transmission={transmission:.3f}")
    return f"mat({', '.join(parts)})"


# ---------------------------------------------------------------------------
# True Concave Deep-Dish Wheels (`revolve` + 6 Custom Spoke Styles)
# ---------------------------------------------------------------------------

def emit_wheel_assembly(prefix, r_tire, r_rim, width, x_out, y_ax, side, style, mat_tire, mat_rim, mat_accent, mat_glow, mat_dark, mat_caliper):
    """Emit closed-profile revolve tire, deep-dish concave rim barrel, spokes, brake rotor & caliper."""
    lines = []
    hw = width * 0.5
    xc = side * (x_out - hw)
    rot_y = 90 if side > 0 else -90  # Local +Z points OUTWARD from car!

    # 1. Closed-profile rubber tire (rounded tread shoulders, subtle sidewall bulge, flush bead)
    tire_prof = [
        (r_rim - 0.005, -hw + 0.012),
        (r_tire - 0.022, -hw),
        (r_tire, -hw + 0.036),
        (r_tire,  hw - 0.036),
        (r_tire - 0.022,  hw),
        (r_rim - 0.005,  hw - 0.012),
        (r_rim - 0.005, -hw + 0.012),
    ]
    tp = "[" + ", ".join(pt2(r, z) for (r, z) in tire_prof) + "]"
    lines.append(
        f'{prefix}_tire = revolve({tp}, segs=40) | rot(0, {rot_y}, 0) | move({xc:.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_tire}'
    )

    # 2. Closed-profile concave forged alloy rim barrel (stepped outer lip!)
    rim_in = r_rim - 0.028
    rim_prof = [
        (rim_in, -hw + 0.018),
        (r_rim,  -hw + 0.018),
        (r_rim + 0.004, hw - 0.014),
        (r_rim - 0.012, hw - 0.006),
        (r_rim - 0.024, hw - 0.022),
        (rim_in, hw - 0.055),
        (rim_in, -hw + 0.018),
    ]
    rp = "[" + ", ".join(pt2(r, z) for (r, z) in rim_prof) + "]"
    lines.append(
        f'{prefix}_rim_barrel = revolve({rp}, segs=40) | rot(0, {rot_y}, 0) | move({xc:.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_rim}'
    )

    # 3. Recessed dark inner hub disc + vented brake rotor + brake caliper
    lines.append(
        f'{prefix}_brake = cyl({r_rim*0.76:.4f}, 0.028, segs=32) | rot(0, {rot_y}, 0) | move({xc - side*0.028:.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_dark}'
    )
    cal_y = y_ax - 0.14 if y_ax < 0 else y_ax + 0.14
    lines.append(
        f'{prefix}_caliper = box(0.055, 0.14, 0.19, at=({xc + side*0.008:.4f}, {cal_y:.4f}, {r_tire + 0.09:.4f})) | bevel(all, 0.012) | {mat_caliper}'
    )

    # 4. Center-lock hub cap
    lines.append(
        f'{prefix}_hub = cone(0.088, 0.058, 0.052, segs=18) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.068):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_accent}'
    )

    # 5. Custom concave 3D spokes (built as watertight swept bars from deep center hub out to rim lip!)
    z_hub_out = hw - 0.072
    z_lip_out = hw - 0.026
    r0 = 0.055
    r1 = r_rim - 0.016

    def emit_spoke_bar(sname, a0_deg, a1_deg, w_in, w_out, d_thick, mat_s):
        a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
        p_in = (r0 * math.cos(a0), r0 * math.sin(a0), z_hub_out)
        p_out = (r1 * math.cos(a1), r1 * math.sin(a1), z_lip_out)
        prof = [(-w_in, -d_thick), (w_in, -d_thick), (w_in, d_thick), (-w_in, d_thick)]
        se = w_out / max(w_in, 1e-4)
        # Map local (x_wheel, y_wheel, z_out) -> world via rot(0, rot_y, 0) | move(xc, y_ax, r_tire)
        return f'{sname} = {emit_sweep(prof, [p_in, p_out], scale_end=se)} | rot(0, {rot_y}, 0) | move({xc:.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_s}'

    if style == "twin_5_spoke":
        for k in range(5):
            base = k * 72.0 + 18.0
            lines.append(emit_spoke_bar(f"{prefix}_sp_{k}a", base - 10, base - 7, 0.017, 0.013, 0.015, mat_rim))
            lines.append(emit_spoke_bar(f"{prefix}_sp_{k}b", base + 10, base + 7, 0.017, 0.013, 0.015, mat_rim))
    elif style == "turbine_10":
        for k in range(10):
            base = k * 36.0
            lines.append(emit_spoke_bar(f"{prefix}_sp_{k}", base, base + 26.0, 0.020, 0.012, 0.013, mat_rim))
    elif style == "volt_5y":
        for k in range(5):
            base = k * 72.0
            lines.append(emit_spoke_bar(f"{prefix}_sp_{k}a", base, base - 16.0, 0.020, 0.013, 0.015, mat_rim))
            lines.append(emit_spoke_bar(f"{prefix}_sp_{k}b", base, base + 16.0, 0.020, 0.013, 0.015, mat_rim))
        lines.append(
            f'{prefix}_glowlip = torus({r_rim - 0.008:.4f}, 0.013, segs=40, rings=10) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.012):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_glow}'
        )
    elif style == "manta_disc":
        for k in range(5):
            base = k * 72.0 + 10.0
            lines.append(emit_spoke_bar(f"{prefix}_sp_{k}", base, base + 22.0, 0.026, 0.015, 0.014, mat_dark))
        lines.append(
            f'{prefix}_glowin = torus({r_rim * 0.72:.4f}, 0.022, segs=40, rings=12) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.036):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_glow}'
        )
        lines.append(
            f'{prefix}_glowout = torus({r_rim - 0.006:.4f}, 0.014, segs=40, rings=10) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.012):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_glow}'
        )
    elif style == "dual_ring_orbital":
        lines.append(
            f'{prefix}_ring1 = torus({r_rim - 0.006:.4f}, 0.016, segs=44, rings=12) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.010):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_glow}'
        )
        lines.append(
            f'{prefix}_ring2 = torus({r_rim * 0.62:.4f}, 0.016, segs=40, rings=12) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.032):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_glow}'
        )
        for k in range(4):
            base = k * 90.0 + 45.0
            lines.append(emit_spoke_bar(f"{prefix}_sp_{k}", base, base + 12.0, 0.016, 0.010, 0.012, mat_rim))
    elif style == "chrono_hourglass":
        lines.append(
            f'{prefix}_cring1 = torus({r_rim - 0.006:.4f}, 0.014, segs=40, rings=10) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.010):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_glow}'
        )
        lines.append(
            f'{prefix}_cring2 = torus({r_rim * 0.56:.4f}, 0.012, segs=36, rings=10) | rot(0, {rot_y}, 0) | move({xc + side*(hw - 0.028):.4f}, {y_ax:.4f}, {r_tire:.4f}) | {mat_glow}'
        )
        # Iconic gold X-hourglass twin blades
        for a0, a1 in ((0, 22), (0, -22), (180, 158), (180, 202), (90, 90), (270, 270)):
            lines.append(emit_spoke_bar(f"{prefix}_hg_{a0}_{a1 % 360}", a0, a1, 0.018, 0.014, 0.014, mat_accent))

    return lines


# ---------------------------------------------------------------------------
# All 13 Stage-1 Watch Car Specifications (Exact Concept Art Matching)
# ---------------------------------------------------------------------------

CARS = [
    {
        "id": "01_fire_phoenix_aero",
        "name": "Fire C — Phoenix Aero",
        "cls": "Class 1 · Starter",
        "arch": "razor",
        "wheel": "turbine_10",
        "primary": (0.76, 0.08, 0.06), "p_met": 0.78, "p_rough": 0.18,
        "secondary": (0.94, 0.68, 0.14), "s_met": 0.90, "s_rough": 0.18,
        "rim": (0.95, 0.68, 0.14), "r_met": 0.92, "r_rough": 0.18,
        "led": (1.00, 0.74, 0.14), "accent": (1.00, 0.44, 0.08),
        "pillar_secondary": True, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": False, "wing_type": "phoenix_wings", "side_motif": "fire_flame",
        "hood_motif": "gold_phoenix_crest", "fender_fins": "fire_feathers",
        "faceted": False, "bubble": False, "roof_scoop": True, "shadow_lip_glow": False,
    },
    {
        "id": "02_water_abyssal_manta",
        "name": "Water D — Abyssal Manta",
        "cls": "Class 1 · Starter",
        "arch": "fluid",
        "wheel": "manta_disc",
        "primary": (0.05, 0.18, 0.42), "p_met": 0.76, "p_rough": 0.16,
        "secondary": (0.08, 0.48, 0.76), "s_met": 0.72, "s_rough": 0.20,
        "rim": (0.12, 0.22, 0.34), "r_met": 0.85, "r_rough": 0.22,
        "led": (0.10, 0.94, 1.00), "accent": (0.08, 0.86, 1.00),
        "pillar_secondary": False, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": True, "wing_type": "manta_fins", "side_motif": "water_gills",
        "hood_motif": "cyan_wave_lines", "fender_fins": None,
        "faceted": False, "bubble": False, "roof_scoop": True, "shadow_lip_glow": False,
    },
    {
        "id": "03_wind_zephyr_falcon",
        "name": "Wind A — Zephyr Falcon",
        "cls": "Class 1 · Starter",
        "arch": "razor",
        "wheel": "twin_5_spoke",
        "primary": (0.91, 0.94, 0.96), "p_met": 0.36, "p_rough": 0.16,
        "secondary": (0.10, 0.78, 0.62), "s_met": 0.72, "s_rough": 0.20,
        "rim": (0.12, 0.84, 0.66), "r_met": 0.84, "r_rough": 0.18,
        "led": (0.36, 1.00, 0.86), "accent": (0.16, 0.96, 0.72),
        "pillar_secondary": False, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": True, "wing_type": "falcon_swan", "side_motif": "mint_aero_blade",
        "hood_motif": "mint_v_cowl", "fender_fins": None,
        "faceted": False, "bubble": False, "roof_scoop": True, "shadow_lip_glow": False,
    },
    {
        "id": "04_earth_crystal_geode",
        "name": "Earth E — Crystal Geode",
        "cls": "Class 1 · Starter",
        "arch": "faceted",
        "wheel": "twin_5_spoke",
        "primary": (0.24, 0.25, 0.28), "p_met": 0.42, "p_rough": 0.52,
        "secondary": (0.72, 0.50, 0.16), "s_met": 0.82, "s_rough": 0.30,
        "rim": (0.92, 0.66, 0.14), "r_met": 0.90, "r_rough": 0.20,
        "led": (1.00, 0.72, 0.12), "accent": (1.00, 0.66, 0.12),
        "pillar_secondary": False, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": True, "wing_type": "crystal_geode_wing", "side_motif": "amber_veins",
        "hood_motif": "dark_louvers", "fender_fins": "earth_crystals",
        "faceted": True, "bubble": False, "roof_scoop": True, "shadow_lip_glow": False,
    },
    {
        "id": "05_lightning_voltspike",
        "name": "Lightning A — Voltspike",
        "cls": "Class 2 · Advanced",
        "arch": "razor",
        "wheel": "volt_5y",
        "primary": (0.10, 0.14, 0.40), "p_met": 0.74, "p_rough": 0.20,
        "secondary": (0.98, 0.84, 0.10), "s_met": 0.72, "s_rough": 0.22,
        "rim": (0.98, 0.84, 0.12), "r_met": 0.88, "r_rough": 0.18,
        "led": (1.00, 0.94, 0.24), "accent": (1.00, 0.88, 0.12),
        "pillar_secondary": False, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": True, "wing_type": "volt_bolt_wing", "side_motif": "lightning_bolt",
        "hood_motif": "yellow_bolt_stripes", "fender_fins": "tesla_coils",
        "faceted": False, "bubble": False, "roof_scoop": True, "shadow_lip_glow": False,
    },
    {
        "id": "06_metal_chrome_valkyrie",
        "name": "Metal B — Chrome Valkyrie",
        "cls": "Class 2 · Advanced",
        "arch": "razor",
        "wheel": "twin_5_spoke",
        "primary": (0.85, 0.88, 0.92), "p_met": 0.95, "p_rough": 0.13,
        "secondary": (0.72, 0.76, 0.82), "s_met": 0.94, "s_rough": 0.16,
        "rim": (0.88, 0.91, 0.94), "r_met": 0.96, "r_rough": 0.12,
        "led": (0.52, 0.90, 1.00), "accent": (0.45, 0.85, 1.00),
        "pillar_secondary": False, "splitter_secondary": False, "skirt_secondary": False,
        "drl_intake": True, "wing_type": "valkyrie_split", "side_motif": "chrome_strake",
        "hood_motif": "dark_louvers", "fender_fins": "dorsal_fin",
        "faceted": False, "bubble": False, "roof_scoop": True, "shadow_lip_glow": False,
    },
    {
        "id": "07_nature_thornrunner",
        "name": "Nature A — Thornrunner",
        "cls": "Class 2 · Advanced",
        "arch": "razor",
        "wheel": "volt_5y",
        "primary": (0.14, 0.48, 0.16), "p_met": 0.56, "p_rough": 0.24,
        "secondary": (0.64, 0.42, 0.16), "s_met": 0.78, "s_rough": 0.30,
        "rim": (0.70, 0.46, 0.18), "r_met": 0.86, "r_rough": 0.24,
        "led": (0.28, 1.00, 0.38), "accent": (0.25, 0.96, 0.34),
        "pillar_secondary": False, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": False, "wing_type": "leaf_branch_wing", "side_motif": "nature_orb",
        "hood_motif": "bronze_cowl", "fender_fins": "nature_thorns",
        "faceted": False, "bubble": False, "roof_scoop": True, "roof_secondary": True, "shadow_lip_glow": False,
    },
    {
        "id": "08_toxic_viper_striker",
        "name": "Toxic B — Viper Striker",
        "cls": "Class 2 · Advanced",
        "arch": "razor",
        "wheel": "manta_disc",
        "primary": (0.09, 0.18, 0.10), "p_met": 0.64, "p_rough": 0.24,
        "secondary": (0.14, 0.30, 0.14), "s_met": 0.62, "s_rough": 0.26,
        "rim": (0.08, 0.09, 0.10), "r_met": 0.78, "r_rough": 0.26,
        "led": (0.46, 1.00, 0.12), "accent": (0.42, 1.00, 0.10),
        "pillar_secondary": False, "splitter_secondary": False, "skirt_secondary": False,
        "drl_intake": True, "wing_type": "viper_blade_wing", "side_motif": "toxic_slashes",
        "hood_motif": "toxic_hood_vents", "fender_fins": "viper_fangs",
        "faceted": False, "bubble": False, "roof_scoop": False, "shadow_lip_glow": True,
    },
    {
        "id": "09_shadow_spectral_wraith",
        "name": "Shadow F — Spectral Wraith",
        "cls": "Class 3 · Eclipse",
        "arch": "razor",
        "wheel": "twin_5_spoke",
        "primary": (0.055, 0.060, 0.072), "p_met": 0.72, "p_rough": 0.16,
        "secondary": (0.16, 0.18, 0.22), "s_met": 0.80, "s_rough": 0.22,
        "rim": (0.58, 0.64, 0.72), "r_met": 0.90, "r_rough": 0.18,
        "led": (0.80, 0.88, 0.96), "accent": (0.72, 0.82, 0.92),
        "pillar_secondary": False, "splitter_secondary": False, "skirt_secondary": False,
        "drl_intake": True, "wing_type": "wraith_low", "side_motif": "shadow_trim",
        "hood_motif": "dark_louvers", "fender_fins": None,
        "faceted": False, "bubble": False, "roof_scoop": False, "shadow_lip_glow": True,
    },
    {
        "id": "10_light_photon_drifter",
        "name": "Light F — Photon Drifter",
        "cls": "Class 3 · Eclipse",
        "arch": "razor",
        "wheel": "twin_5_spoke",
        "primary": (0.94, 0.93, 0.90), "p_met": 0.34, "p_rough": 0.15,
        "secondary": (0.88, 0.72, 0.34), "s_met": 0.90, "s_rough": 0.18,
        "rim": (0.90, 0.74, 0.34), "r_met": 0.92, "r_rough": 0.16,
        "led": (1.00, 0.92, 0.62), "accent": (1.00, 0.86, 0.42),
        "pillar_secondary": True, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": True, "wing_type": "photon_gt", "side_motif": "gold_boomerang",
        "hood_motif": "gold_intake_bezel", "fender_fins": None,
        "faceted": False, "bubble": False, "roof_scoop": False, "shadow_lip_glow": False,
    },
    {
        "id": "11_gravity_nebula_vortex",
        "name": "Gravity F — Nebula Vortex",
        "cls": "Class 4 · Cosmic",
        "arch": "fluid",
        "wheel": "dual_ring_orbital",
        "primary": (0.28, 0.10, 0.56), "p_met": 0.78, "p_rough": 0.16,
        "secondary": (0.68, 0.18, 0.86), "s_met": 0.80, "s_rough": 0.18,
        "rim": (0.18, 0.12, 0.30), "r_met": 0.86, "r_rough": 0.20,
        "led": (0.96, 0.34, 1.00), "accent": (0.86, 0.28, 1.00),
        "pillar_secondary": False, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": True, "wing_type": "nebula_halo", "side_motif": "gravity_vortex",
        "hood_motif": "magenta_wave_lines", "fender_fins": None,
        "faceted": False, "bubble": False, "roof_scoop": False, "shadow_lip_glow": True,
    },
    {
        "id": "12_chrono_hourglass_hyper",
        "name": "Chrono B — Hourglass Hyper",
        "cls": "Class 4 · Cosmic",
        "arch": "chrono_gt",
        "wheel": "chrono_hourglass",
        "primary": (0.82, 0.68, 0.44), "p_met": 0.86, "p_rough": 0.18,
        "secondary": (0.62, 0.46, 0.24), "s_met": 0.88, "s_rough": 0.22,
        "rim": (0.82, 0.66, 0.38), "r_met": 0.90, "r_rough": 0.18,
        "led": (0.16, 0.96, 0.98), "accent": (0.18, 0.94, 0.96),
        "pillar_secondary": False, "splitter_secondary": False, "skirt_secondary": False,
        "drl_intake": True, "wing_type": "chrono_arch", "side_motif": "cyan_strake",
        "hood_motif": "cyan_wave_lines", "fender_fins": None,
        "faceted": False, "bubble": True, "roof_scoop": False, "shadow_lip_glow": False,
    },
    {
        "id": "13_void_tesseract_warp",
        "name": "Void E — Tesseract Warp",
        "cls": "Class 4 · Cosmic",
        "arch": "faceted",
        "wheel": "turbine_10",
        "primary": (0.08, 0.16, 0.24), "p_met": 0.72, "p_rough": 0.24,
        "secondary": (0.78, 0.64, 0.32), "s_met": 0.88, "s_rough": 0.24,
        "rim": (0.14, 0.26, 0.36), "r_met": 0.86, "r_rough": 0.22,
        "led": (0.24, 0.94, 1.00), "accent": (0.26, 0.88, 1.00),
        "pillar_secondary": False, "splitter_secondary": True, "skirt_secondary": True,
        "drl_intake": True, "wing_type": "void_prism_wing", "side_motif": "void_prism",
        "hood_motif": "void_gold_ribs", "fender_fins": "void_emblem",
        "faceted": True, "bubble": False, "roof_scoop": True, "shadow_lip_glow": True,
    },
]


# ---------------------------------------------------------------------------
# Signature Wing & Motif Builders
# ---------------------------------------------------------------------------

def emit_local_fin(pts_yz, half_thick, tilt_deg, pos_xyz, bevel_w=0.0):
    """Build a vertical 2D (y, z) fin extruded along X, rotated around its own centroid, then placed at pos_xyz."""
    cy = sum(p[0] for p in pts_yz) / len(pts_yz)
    cz = sum(p[1] for p in pts_yz) / len(pts_yz)
    local_pts = [(p[0] - cy, p[1] - cz) for p in pts_yz]
    # extrude2d is in XY extruded along Z; rot(90, 0, 90) maps local (u, v, w) -> world (w, u, v)
    px, py, pz = pos_xyz
    return (
        f"{emit_extrude_2d(local_pts, -half_thick, half_thick, bevel_w=bevel_w)}"
        f" | rot(90, 0, 90) | rot(0, {tilt_deg:.1f}, 0) | move({px:.4f}, {py:.4f}, {pz:.4f})"
    )


def emit_wing(spec, mat_p, mat_s, mat_d, mat_led):
    wtype = spec["wing_type"]
    lines = []

    if wtype == "valkyrie_split":
        # Metal B: Iconic bold twin-tier split chrome Valkyrie rear wing (low sleek gull-V!) + sharp angled endplates!
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(
                f"wing_strut_{tag} = {emit_sweep(emit_rect_profile(0.032, 0.13), [(sx*0.36, 1.50, 0.84), (sx*0.44, 1.72, 1.12), (sx*0.48, 1.84, 1.21)], segs=12)} | {mat_p}"
            )
            wing_path = [
                (sx * 0.12, 1.82, 1.19),
                (sx * 0.44, 1.84, 1.21),
                (sx * 0.80, 1.81, 1.24),
                (sx * 1.10, 1.76, 1.27),
            ]
            foil = [(-0.14, -0.020), (0.04, -0.026), (0.16, 0.006), (0.14, 0.026), (-0.12, 0.016)]
            lines.append(f"wing_blade_{tag} = {emit_sweep(foil, wing_path, segs=14, scale_end=0.90)} | {mat_p}")
            # Upper secondary sleek aero flap
            flap_path = [(sx * 0.42, 1.90, 1.27), (sx * 0.78, 1.87, 1.30), (sx * 1.06, 1.82, 1.33)]
            lines.append(f"wing_flap_{tag} = {emit_sweep(emit_rect_profile(0.065, 0.013), flap_path, segs=10)} | {mat_s}")
            # Crisp slanted Valkyrie endplate anchored exactly at wing tip (local centroid pivot!)
            ep = [(-0.24, -0.11), (0.20, -0.06), (0.30, 0.20), (-0.02, 0.14)]
            lines.append(f"wing_ep_{tag} = {emit_local_fin(ep, 0.018, sx * 18.0, (sx * 1.10, 1.78, 1.30), bevel_w=0.005)} | {mat_p}")

    elif wtype == "phoenix_wings":
        # Fire C: Bold sculpted fanning GOLDEN phoenix wings rising gracefully from rear haunches + crimson/gold GT wing!
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"wing_strut_{tag} = {emit_sweep(emit_rect_profile(0.036, 0.11), [(sx*0.42, 1.54, 0.86), (sx*0.48, 1.78, 1.24)], segs=8)} | {mat_s}")
            # Sculpted layered 3-feather golden phoenix wing fan rising from rear haunch (strictly convex quads!)
            f_top = [(-0.42, -0.16), (0.60, 0.42), (0.34, 0.16), (-0.26, -0.24)]
            f_mid = [(-0.36, -0.18), (0.54, 0.22), (0.30, 0.02), (-0.22, -0.25)]
            f_bot = [(-0.28, -0.20), (0.42, 0.04), (0.16, -0.10), (-0.14, -0.24)]
            lines.append(f"phx_f0_{tag} = {emit_local_fin(f_top, 0.020, sx * 24.0, (sx * 1.12, 1.62, 1.30))} | {mat_s}")
            lines.append(f"phx_f1_{tag} = {emit_local_fin(f_mid, 0.022, sx * 20.0, (sx * 1.10, 1.56, 1.19))} | {mat_s}")
            lines.append(f"phx_f2_{tag} = {emit_local_fin(f_bot, 0.020, sx * 16.0, (sx * 1.07, 1.48, 1.09))} | {mat_s}")
            phx_in = [(-0.28, -0.12), (0.40, 0.28), (0.24, 0.10), (-0.16, -0.18)]
            lines.append(f"phx_glow_{tag} = {emit_local_fin(phx_in, 0.012, sx * 24.0, (sx * 1.132, 1.62, 1.30))} | {mat_led}")
        # Main bold crimson airfoil bridging struts flush into the phoenix wing fans
        main_p = [(-1.08, 1.76, 1.24), (-0.50, 1.84, 1.25), (0.0, 1.86, 1.26), (0.50, 1.84, 1.25), (1.08, 1.76, 1.24)]
        lines.append(f"wing_main = {emit_sweep(emit_rect_profile(0.15, 0.028), main_p, segs=16)} | {mat_p}")

    elif wtype == "manta_fins":
        # Water D: Twin sweeping curved vertical hydro-manta tailfins rising directly from rear haunches + low curved cyan-lit bridge!
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            fin_poly = [(-0.56, -0.18), (-0.12, -0.12), (0.58, 0.24), (0.30, -0.04), (-0.36, -0.22)]
            lines.append(f"manta_fin_{tag} = {emit_local_fin(fin_poly, 0.024, sx * 16.0, (sx * 1.07, 1.62, 1.14), bevel_w=0.006)} | {mat_p}")
            led_p = [(sx*1.04, 1.34, 1.04), (sx*1.10, 1.68, 1.18), (sx*1.16, 2.08, 1.36)]
            lines.append(f"manta_led_{tag} = {emit_sweep(emit_oct_profile(0.014, 0.014), led_p, segs=12, scale_end=0.32)} | {mat_led}")
        bridge = [(-1.02, 1.72, 1.14), (-0.52, 1.80, 1.09), (0.0, 1.82, 1.08), (0.52, 1.80, 1.09), (1.02, 1.72, 1.14)]
        lines.append(f"manta_bridge = {emit_sweep(emit_rect_profile(0.12, 0.024), bridge, segs=16)} | {mat_s}")

    elif wtype == "nebula_halo":
        # Gravity F: Smooth continuous wrap-around curved halo wing flowing seamlessly into both rear fenders!
        halo = [
            (-1.02, 1.32, 0.96), (-1.08, 1.64, 1.08), (-0.98, 1.84, 1.19),
            (-0.54, 1.91, 1.24), ( 0.00, 1.93, 1.26), ( 0.54, 1.91, 1.24),
            ( 0.98, 1.84, 1.19), ( 1.08, 1.64, 1.08), ( 1.02, 1.32, 0.96),
        ]
        lines.append(f"wing_halo = {emit_sweep(emit_rect_profile(0.11, 0.030), halo, segs=28)} | {mat_s}")
        halo_led = [(p[0], p[1] + 0.065, p[2] + 0.01) for p in halo[1:-1]]
        lines.append(f"wing_halo_led = {emit_sweep(emit_oct_profile(0.013, 0.013), halo_led, segs=20)} | {mat_led}")

    elif wtype == "chrono_arch":
        # Chrono B: Sleek low swept twin-arch golden hypercar rear wing with glowing cyan inner blades!
        arch_p = [
            (-1.02, 1.54, 0.99), (-0.96, 1.80, 1.15), (-0.50, 1.86, 1.18),
            ( 0.00, 1.88, 1.16), ( 0.50, 1.86, 1.18), ( 0.96, 1.80, 1.15), (1.02, 1.54, 0.99),
        ]
        lines.append(f"wing_chrono = {emit_sweep(emit_rect_profile(0.085, 0.022), arch_p, segs=24)} | {mat_p}")
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"wing_st_{tag} = {emit_sweep(emit_rect_profile(0.026, 0.095), [(sx*0.42, 1.56, 0.89), (sx*0.48, 1.82, 1.16)], segs=8)} | {mat_s}")
            c_led = [(sx*0.52, 1.82, 1.15), (sx*0.86, 1.78, 1.13), (sx*0.97, 1.58, 1.00)]
            lines.append(f"wing_cled_{tag} = {emit_sweep(emit_oct_profile(0.012, 0.012), c_led, segs=10, scale_end=0.5)} | {mat_led}")

    elif wtype == "crystal_geode_wing":
        # Earth E: Rugged split dark-titanium/gold wing flanked by erupting amber-gold quartz crystals!
        main_p = [(-1.02, 1.80, 1.24), (-0.48, 1.86, 1.26), (0.0, 1.88, 1.26), (0.48, 1.86, 1.26), (1.02, 1.80, 1.24)]
        lines.append(f"wing_main = {emit_sweep(emit_rect_profile(0.14, 0.032), main_p, segs=12)} | {mat_d}")
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"wing_st_{tag} = box(0.075, 0.24, 0.34, at=({sx*0.46:.3f}, 1.72, 1.07), rot=(18, 0, 0)) | bevel(all, 0.01) | {mat_d}")
            crystals = [
                (0.98, 1.18, 1.06, 0.115, 0.52, -34, sx*22),
                (1.06, 1.46, 1.04, 0.100, 0.58, -42, sx*28),
                (0.92, 1.68, 1.04, 0.085, 0.42, -28, sx*16),
                (1.08, 1.28, 0.98, 0.080, 0.36, -50, sx*34),
            ]
            for ci, (cx, cy, cz, cr, ch, rx, ry) in enumerate(crystals):
                lines.append(f"crys_{ci}_{tag} = cone({cr:.3f}, 0.008, {ch:.3f}, segs=6, at=({sx*cx:.3f}, {cy:.3f}, {cz:.3f}), rot=({rx}, {ry:.1f}, 0)) | {mat_led}")

    elif wtype == "volt_bolt_wing":
        # Lightning A: Cobalt/yellow GT wing with jagged lightning-bolt endplates (local centroid pivot!)
        main_p = [(-1.04, 1.80, 1.25), (-0.48, 1.86, 1.26), (0.0, 1.88, 1.26), (0.48, 1.86, 1.26), (1.04, 1.80, 1.25)]
        lines.append(f"wing_main = {emit_sweep(emit_rect_profile(0.13, 0.026), main_p, segs=14)} | {mat_p}")
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"wing_st_{tag} = box(0.06, 0.22, 0.38, at=({sx*0.44:.3f}, 1.72, 1.07), rot=(20, 0, 0)) | {mat_s}")
            bolt = [(-0.28, -0.14), (0.04, 0.02), (-0.08, 0.06), (0.34, 0.28), (0.14, 0.08), (0.26, 0.04), (-0.06, -0.12)]
            lines.append(f"wing_bolt_{tag} = {emit_local_fin(bolt, 0.018, sx * 20.0, (sx * 1.07, 1.82, 1.32))} | {mat_led}")

    elif wtype == "leaf_branch_wing":
        # Nature A: Organic curved green-bronze twin-leaf sculpted rear spoiler!
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"wing_st_{tag} = {emit_sweep(emit_rect_profile(0.032, 0.11), [(sx*0.42, 1.54, 0.88), (sx*0.48, 1.78, 1.24)], segs=8)} | {mat_s}")
            leaf_p = [(sx*0.02, 1.84, 1.24), (sx*0.48, 1.82, 1.26), (sx*0.92, 1.76, 1.32), (sx*1.18, 1.92, 1.44)]
            lines.append(f"wing_leaf_{tag} = {emit_sweep(emit_rect_profile(0.12, 0.024), leaf_p, segs=14, scale_end=0.18)} | {mat_p}")
            vein_p = [(p[0], p[1] - 0.04, p[2] + 0.018) for p in leaf_p]
            lines.append(f"wing_vein_{tag} = {emit_sweep(emit_oct_profile(0.012, 0.012), vein_p, segs=12, scale_end=0.2)} | {mat_led}")

    elif wtype == "viper_blade_wing":
        # Toxic B: Low stealth black GT wing with glowing acid-lime swept viper blade endplates!
        main_p = [(-1.02, 1.80, 1.20), (0.0, 1.86, 1.22), (1.02, 1.80, 1.20)]
        lines.append(f"wing_main = {emit_sweep(emit_rect_profile(0.13, 0.024), main_p, segs=12)} | {mat_d}")
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"wing_st_{tag} = box(0.055, 0.22, 0.30, at=({sx*0.44:.3f}, 1.72, 1.03), rot=(18, 0, 0)) | {mat_d}")
            vp = [(-0.22, -0.08), (0.28, 0.22), (0.14, 0.02), (-0.12, -0.10)]
            lines.append(f"wing_vp_{tag} = {emit_local_fin(vp, 0.018, sx * 18.0, (sx * 1.06, 1.82, 1.26))} | {mat_led}")

    else:
        # Clean elevated GT wings: falcon_swan (Wind), photon_gt (Light), wraith_low (Shadow), void_prism_wing (Void)
        z_w = 1.16 if wtype == "wraith_low" else 1.27
        span = 1.08 if wtype == "falcon_swan" else 1.04
        w_mat = mat_p if wtype in ("falcon_swan", "photon_gt") else mat_d
        ep_mat = mat_s
        main_p = [(-span, 1.78, z_w + 0.02), (-span*0.45, 1.85, z_w), (0.0, 1.87, z_w), (span*0.45, 1.85, z_w), (span, 1.78, z_w + 0.02)]
        lines.append(f"wing_main = {emit_sweep(emit_rect_profile(0.14, 0.024), main_p, segs=16)} | {w_mat}")
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"wing_st_{tag} = {emit_sweep(emit_rect_profile(0.030, 0.12), [(sx*0.42, 1.54, 0.88), (sx*0.46, 1.78, z_w - 0.02)], segs=8)} | {ep_mat}")
            ep = [(-0.20, -0.10), (0.20, -0.05), (0.28, 0.16), (-0.02, 0.11)]
            lines.append(f"wing_ep_{tag} = {emit_local_fin(ep, 0.016, sx * 16.0, (sx * span, 1.80, z_w + 0.04), bevel_w=0.004)} | {ep_mat}")

    return lines


def emit_side_and_hood_motifs(spec, mat_p, mat_s, mat_d, mat_led):
    arch = spec["arch"]
    lines = []

    # 1. Flush contoured Hood V-cowl / motif
    hm = spec["hood_motif"]
    cowl_quad = [(0.0, -1.62), (0.04, -1.62), (0.28, -0.88), (0.0, -0.88)]
    if hm == "gold_phoenix_crest":
        for mx, tag in ((False, "R"), (True, "L")):
            lines.append(f"hood_crest_{tag} = {emit_surface_patch_top([(0.0,-1.70),(0.13,-1.46),(0.38,-0.92),(0.0,-0.90)], arch, 8, 6, z_off=0.009, thickness=0.018, mirror_x=mx)} | {mat_s}")
    elif hm in ("mint_v_cowl", "bronze_cowl", "gold_intake_bezel"):
        for mx, tag in ((False, "R"), (True, "L")):
            lines.append(f"hood_cowl_{tag} = {emit_surface_patch_top(cowl_quad, arch, 6, 5, z_off=0.007, thickness=0.014, mirror_x=mx)} | {mat_s}")
            lines.append(f"hood_in_{tag} = {emit_surface_patch_top([(0.0,-1.44),(0.03,-1.44),(0.21,-0.92),(0.0,-0.92)], arch, 5, 4, z_off=0.012, thickness=0.012, mirror_x=mx)} | {mat_d}")
    else:
        # Dark recessed center V-cowl + flush thin slatted fender louver vents (projected right onto hull curve!)
        vent_mat = mat_led if hm == "toxic_hood_vents" else mat_d
        for mx, tag in ((False, "R"), (True, "L")):
            lines.append(f"hood_cowl_{tag} = {emit_surface_patch_top(cowl_quad, arch, 6, 5, z_off=0.006, thickness=0.014, mirror_x=mx)} | {mat_d}")
            # 3 sleek thin flush hood louver vents per fender slope (ZERO floating boxes!)
            for vi in range(3):
                vy = -1.42 + vi * 0.13
                vx = 0.42 + vi * 0.035
                p_a = (vx * (-1 if mx else 1), vy, hull_top_z(vx, vy, arch) + 0.006)
                p_b = ((vx + 0.16) * (-1 if mx else 1), vy - 0.04, hull_top_z(vx + 0.16, vy - 0.04, arch) + 0.006)
                lines.append(f"hvent_{vi}_{tag} = {emit_sweep(emit_rect_profile(0.020, 0.009), [p_a, p_b], segs=4)} | {vent_mat}")

    if hm in ("cyan_wave_lines", "magenta_wave_lines"):
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            pts = [(sx * xv, yv, hull_top_z(xv, yv, arch) + 0.018) for yv, xv in ((-1.84, 0.34), (-1.52, 0.44), (-1.18, 0.48), (-0.88, 0.46))]
            lines.append(f"hood_glow_{tag} = {emit_sweep(emit_oct_profile(0.012, 0.011), pts, segs=16)} | {mat_led}")
    elif hm == "yellow_bolt_stripes":
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            pts = [(sx * xv, yv, hull_top_z(xv, yv, arch) + 0.016) for yv, xv in ((-1.84, 0.22), (-1.54, 0.38), (-1.42, 0.28), (-1.08, 0.48), (-0.90, 0.40))]
            for bi in range(len(pts) - 1):
                lines.append(f"hood_bolt{bi}_{tag} = {emit_sweep(emit_oct_profile(0.014, 0.011), [pts[bi], pts[bi+1]], segs=2)} | {mat_led}")
    elif hm == "void_gold_ribs":
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            pts = [(sx * xv, yv, hull_top_z(xv, yv, arch) + 0.014) for yv, xv in ((-2.02, 0.14), (-1.66, 0.44), (-1.20, 0.46), (-0.86, 0.44))]
            for ri in range(len(pts) - 1):
                lines.append(f"hood_rib{ri}_{tag} = {emit_sweep(emit_oct_profile(0.013, 0.011), [pts[ri], pts[ri+1]], segs=2)} | {mat_s}")

    # 2. Signature Side-Door Sculpted Motifs (hugging exact hull_flank_x(y, z)!)
    sm = spec["side_motif"]
    for sx, tag in ((-1.0, "L"), (1.0, "R")):
        if sm == "fire_flame":
            # Sweeping tapered glowing golden-orange racing flame blades racing back along the door!
            f1 = [(sx*(hull_flank_x(y, z, arch)+0.014), y, z) for y, z in ((-0.54, 0.30), (-0.12, 0.40), (0.28, 0.56), (0.58, 0.66))]
            f2 = [(sx*(hull_flank_x(y, z, arch)+0.014), y, z) for y, z in ((-0.36, 0.24), (0.04, 0.32), (0.38, 0.44), (0.58, 0.50))]
            f3 = [(sx*(hull_flank_x(y, z, arch)+0.015), y, z) for y, z in ((-0.16, 0.48), (0.18, 0.58), (0.48, 0.68))]
            lines.append(f"side_fl1_{tag} = {emit_sweep(emit_rect_profile(0.014, 0.042), f1, segs=16, scale_end=0.18)} | {mat_led}")
            lines.append(f"side_fl2_{tag} = {emit_sweep(emit_rect_profile(0.013, 0.032), f2, segs=14, scale_end=0.16)} | {mat_s}")
            lines.append(f"side_fl3_{tag} = {emit_sweep(emit_rect_profile(0.012, 0.024), f3, segs=10, scale_end=0.14)} | {mat_s}")
        elif sm == "lightning_bolt":
            # Razor-sharp jagged electric-yellow zigzag lightning bolt across the door (straight 2-pt segments!)
            pts_yz = [(-0.56, 0.26), (-0.08, 0.50), (-0.18, 0.52), (0.36, 0.72), (0.10, 0.48), (0.22, 0.46), (-0.18, 0.28)]
            p3 = [(sx * (hull_flank_x(y, z, arch) + 0.018), y, z) for y, z in pts_yz]
            for bi in range(len(p3) - 1):
                lines.append(f"bolt_{bi}_{tag} = {emit_sweep(emit_oct_profile(0.018, 0.028), [p3[bi], p3[bi+1]], segs=2)} | {mat_led}")
        elif sm == "nature_orb":
            # Glowing emerald energy orb core nestled inside the deep side intake + bronze ring bezel!
            oy, oz = 0.22, 0.46
            ox = sx * (hull_flank_x(oy, oz, arch) + 0.018)
            lines.append(f"nat_orb_{tag} = sphere(0.115, segs=24, rings=16, at=({ox:.4f}, {oy:.4f}, {oz:.4f})) | {mat_led}")
            lines.append(f"nat_ring_{tag} = torus(0.145, 0.024, segs=28, rings=10) | rot(0, 90, 0) | move({ox:.4f}, {oy:.4f}, {oz:.4f}) | {mat_s}")
        elif sm == "toxic_slashes":
            # Triple glowing acid-lime diagonal viper slash vents on the door!
            for si in range(3):
                y0 = -0.26 + si * 0.22
                pts = [(sx*(hull_flank_x(y0, 0.30, arch)+0.014), y0, 0.30), (sx*(hull_flank_x(y0+0.14, 0.58, arch)+0.014), y0+0.14, 0.58)]
                lines.append(f"tox_sl{si}_{tag} = {emit_sweep(emit_rect_profile(0.014, 0.024), pts, segs=4)} | {mat_led}")
        elif sm == "gravity_vortex":
            # Recessed glowing concentric cosmic vortex core inside the deep rear door!
            vy, vz = 0.20, 0.47
            vx = sx * (hull_flank_x(vy, vz, arch) + 0.016)
            lines.append(f"grav_r1_{tag} = torus(0.16, 0.022, segs=32, rings=10) | rot(0, 90, 0) | move({vx:.4f}, {vy:.4f}, {vz:.4f}) | {mat_led}")
            lines.append(f"grav_r2_{tag} = torus(0.085, 0.018, segs=24, rings=10) | rot(0, 90, 0) | move({vx + sx*0.008:.4f}, {vy:.4f}, {vz:.4f}) | {mat_s}")
        elif sm == "void_prism":
            # Glowing cyan triangular diamond prism inlay framed by 4 crisp gold trim ribs on the door!
            pts_g = [(sx*(hull_flank_x(y, z, arch)+0.014), y, z) for y, z in ((-0.42, 0.36), (0.04, 0.62), (0.50, 0.44), (0.04, 0.26))]
            for ei in range(4):
                lines.append(f"void_d{ei}_{tag} = {emit_sweep(emit_oct_profile(0.013, 0.013), [pts_g[ei], pts_g[(ei+1)%4]], segs=2)} | {mat_s}")
            vy, vz = 0.04, 0.44
            vx = sx * (hull_flank_x(vy, vz, arch) + 0.014)
            lines.append(f"void_c_{tag} = box(0.032, 0.16, 0.16, at=({vx:.4f}, {vy:.4f}, {vz:.4f}), rot=(45, 0, 0)) | {mat_led}")
        elif sm in ("chrome_strake", "gold_boomerang", "mint_aero_blade", "cyan_strake", "shadow_trim", "amber_veins", "water_gills"):
            bmat = mat_led if sm in ("shadow_trim", "amber_veins", "water_gills", "cyan_strake") else mat_s
            pts_yz = [(-0.46, 0.30), (-0.08, 0.44), (0.34, 0.64), (0.64, 0.72)]
            p3 = [(sx * (hull_flank_x(y, z, arch) + 0.015), y, z) for y, z in pts_yz]
            lines.append(f"side_bld_{tag} = {emit_sweep(emit_oct_profile(0.016, 0.016), p3, segs=16, scale_end=0.72)} | {bmat}")
            if sm == "gold_boomerang":
                p3_low = [(sx * (hull_flank_x(y, z, arch) + 0.018), y, z) for y, z in ((0.64, 0.72), (0.56, 0.48), (0.44, 0.26))]
                lines.append(f"side_bml_{tag} = {emit_sweep(emit_oct_profile(0.019, 0.019), p3_low, segs=12)} | {mat_s}")
            elif sm == "mint_aero_blade":
                # Wind A: Sleek mint-teal rear haunch aero accent panel sweeping above the rear intake
                wq = [(0.58, 0.62), (0.98, 0.78), (0.96, 0.90), (0.54, 0.74)]
                lines.append(f"wind_haunch_{tag} = {emit_surface_patch_flank(wq, arch, 6, 4, x_off=0.010, thickness=0.014, side=sx)} | {mat_s}")
            elif sm == "amber_veins":
                # Earth E: Glowing amber geode fissure on lower rocker & upper front fender
                ev = [(sx*(hull_flank_x(y, z, arch)+0.015), y, z) for y, z in ((-0.26, 0.56), (0.08, 0.62), (0.38, 0.50))]
                lines.append(f"earth_vein_{tag} = {emit_sweep(emit_oct_profile(0.013, 0.013), ev, segs=6)} | {mat_led}")
            elif sm == "shadow_trim":
                # Shadow F: Luminous pale silver-gray ("abu menyala") upper shoulder pinstripe
                sp = [(sx*(hull_flank_x(y, z, arch)+0.012), y, z) for y, z in ((-0.74, 0.72), (-0.16, 0.68), (0.48, 0.74), (0.96, 0.88))]
                lines.append(f"shd_pin_{tag} = {emit_sweep(emit_oct_profile(0.009, 0.009), sp, segs=16, scale_end=0.65)} | {mat_led}")

    # 3. Special Fender Fins / Dorsal Fin / Viper Fangs / Tesla Coils / Chrono Hourglass Core
    ff = spec["fender_fins"]
    if ff == "dorsal_fin":
        fin = [(0.80, 1.04), (1.64, 1.24), (1.48, 0.90), (0.80, 0.86)]
        lines.append(f"dorsal_fin = {emit_extrude_2d(fin, -0.022, 0.022, bevel_w=0.006)} | rot(90, 0, 90) | {mat_p}")
    elif ff == "fire_feathers":
        # Sculpted dual golden flame blades hugging each front fender peak (matching Fire C concept!)
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            z0 = hull_top_z(0.88, -1.26, arch)
            blade1 = [(-0.22, -0.08), (0.28, 0.16), (0.08, -0.01), (-0.15, -0.10)]
            blade2 = [(-0.18, -0.07), (0.24, 0.14), (0.06, -0.01), (-0.12, -0.09)]
            lines.append(f"ff_fin0_{tag} = {emit_local_fin(blade1, 0.015, sx * 18.0, (sx * 0.90, -1.32, z0 + 0.04))} | {mat_s}")
            lines.append(f"ff_fin1_{tag} = {emit_local_fin(blade2, 0.013, sx * 22.0, (sx * 0.92, -1.06, z0 + 0.03))} | {mat_led}")
    elif ff == "nature_thorns":
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            for fi, fy in enumerate((-1.48, -1.24, -1.00)):
                z0 = hull_top_z(0.88, fy, arch)
                p3 = [(sx*0.88, fy, z0 - 0.01), (sx*0.94, fy + 0.20, z0 + 0.13)]
                lines.append(f"thorn_{fi}_{tag} = {emit_sweep(emit_oct_profile(0.026, 0.026), p3, segs=6, scale_end=0.10)} | {mat_s}")
    elif ff == "viper_fangs":
        # Twin glowing acid-lime viper fang tusks inside the front bumper intake!
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            lines.append(f"fang_tusk_{tag} = cone(0.042, 0.006, 0.18, segs=8, at=({sx*0.36:.3f}, -2.02, 0.30), rot=(172, 0, 0)) | {mat_led}")
    elif ff == "tesla_coils":
        # Compact angled twin Tesla-coil rods on rear engine deck + crisp yellow front-fender lightning fins!
        for sx, tag in ((-1.0, "L"), (1.0, "R")):
            p3 = [(sx*0.46, 0.96, 0.92), (sx*0.58, 1.48, 1.38)]
            lines.append(f"tesla_rod_{tag} = {emit_sweep(emit_oct_profile(0.020, 0.020), p3, segs=6, scale_end=0.55)} | {mat_d}")
            lines.append(f"tesla_tip_{tag} = sphere(0.042, segs=14, rings=10, at=({sx*0.58:.3f}, 1.48, 1.38)) | {mat_led}")
            lines.append(f"tesla_rng_{tag} = torus(0.045, 0.012, segs=16, rings=8) | rot(42, {sx*18:.1f}, 0) | move({sx*0.52:.3f}, 1.22, 1.15) | {mat_led}")
            zf = hull_top_z(0.88, -1.24, arch)
            lfin = [(-0.18, -0.06), (0.26, 0.15), (0.06, -0.01), (-0.12, -0.08)]
            lines.append(f"volt_ffin_{tag} = {emit_local_fin(lfin, 0.014, sx * 18.0, (sx * 0.90, -1.26, zf + 0.03))} | {mat_led}")
    elif ff == "void_emblem":
        lines.append(f"void_gem = sphere(0.11, segs=8, rings=4, at=(0, -1.26, {hull_top_z(0, -1.26, arch)+0.06:.3f})) | {mat_led}")

    if spec["bubble"]:
        # Chrono B: Iconic visible glowing cyan 3D Hourglass chronometer core inside the panoramic glass bubble canopy!
        lines.append(f"hg_top = cone(0.022, 0.21, 0.21, segs=24, at=(0, 0.10, 1.05)) | {mat_led}")
        lines.append(f"hg_bot = cone(0.21, 0.022, 0.21, segs=24, at=(0, 0.10, 0.84)) | {mat_led}")
        lines.append(f"hg_mid = torus(0.045, 0.014, segs=20, rings=8, at=(0, 0.10, 0.945)) | {mat_s}")
        lines.append(f"hg_r1 = torus(0.23, 0.020, segs=28, rings=10, at=(0, 0.10, 1.16)) | {mat_s}")
        lines.append(f"hg_r2 = torus(0.23, 0.020, segs=28, rings=10, at=(0, 0.10, 0.73)) | {mat_s}")

    return lines


# ---------------------------------------------------------------------------
# Complete Car Sculta Recipe Generator
# ---------------------------------------------------------------------------

def generate_car_sculta(spec):
    arch = spec["arch"]
    bubble = spec["bubble"]
    faceted = spec["faceted"]

    mat_p = emit_mat("paint_primary", spec["primary"], spec["p_met"], spec["p_rough"])
    mat_s = emit_mat("paint_secondary", spec["secondary"], spec["s_met"], spec["s_rough"])
    mat_d = emit_mat("carbon_trim", (0.048, 0.055, 0.070), 0.35, 0.42)
    mat_tire = emit_mat("tire_rubber", (0.042, 0.044, 0.048), 0.04, 0.80)
    mat_rim = emit_mat("alloy_rim", spec["rim"], spec["r_met"], spec["r_rough"])
    mat_led = emit_mat("led_accent", spec["led"], 0.10, 0.12, emissive=spec["led"])
    mat_tail = emit_mat("led_tail", (1.00, 0.10, 0.08), 0.10, 0.12, emissive=(1.00, 0.10, 0.08))
    mat_glass = (
        emit_mat("cockpit_glass_dome", (0.14, 0.72, 0.86), 0.12, 0.03, alpha=0.34, transmission=0.80)
        if bubble
        else emit_mat("cockpit_glass", (0.028, 0.040, 0.062), 0.22, 0.03)
    )
    mat_pillar = mat_s if spec["pillar_secondary"] else mat_p
    mat_split = mat_s if spec["splitter_secondary"] else mat_p
    mat_skirt = mat_s if spec["skirt_secondary"] else mat_p
    mat_cal = mat_s

    lines = [
        f"# ============================================================================",
        f"# gameRblx V4 Class-A Watch Car CAD — {spec['name']} ({spec['cls']})",
        f"# Archetype: {arch} | Wheel: {spec['wheel']} | Built with Sculta 0.4.7",
        f"# ============================================================================",
        "",
        "smooth(58)",
        "",
    ]

    # 1. Silky-smooth 38-station Catmull-Rom Main Body Hull (or exact 11-station faceted hull)
    if faceted:
        y_stations = [k[0] for k in HULL_KEYS_FACETED]
    else:
        y_stations = [
            -2.06, -2.01, -1.94, -1.85, -1.74, -1.60, -1.44, -1.24,
            -1.06, -0.88, -0.68, -0.46, -0.22,  0.02,  0.24,  0.40,
             0.50,  0.58,  0.68,  0.84,  1.02,  1.18,  1.36,  1.54,
             1.70,  1.84,  1.93,  1.98,
        ]
    hull_loops = []
    for y in y_stations:
        hp = hull_half_profile(y, arch)
        full = list(hp) + [(-x, z) for (x, z) in reversed(hp[1:-1])]
        hull_loops.append(full)

    lines.append("# 1. Class-A Parametric Body Hull + Clean Circular Wheel Arch Cutouts")
    body_shade = "flat()" if faceted else "smooth(58)"
    lines.append(f"_raw_hull = {emit_loft(hull_loops, y_stations)}")
    lines.append(f"_arch_f = cyl({RF_TIRE + 0.022:.4f}, 0.42, segs=44, axis=x)")
    lines.append(f"_arch_r = cyl({RR_TIRE + 0.024:.4f}, 0.47, segs=44, axis=x)")
    lines.append(
        f"body_hull = _raw_hull | cut(_arch_f, at=[({-(XF_OUT-0.080):.4f}, {YF:.4f}, {RF_TIRE:.4f}), ({XF_OUT-0.080:.4f}, {YF:.4f}, {RF_TIRE:.4f})])"
        f" | cut(_arch_r, at=[({-(XR_OUT-0.095):.4f}, {YR:.4f}, {RR_TIRE:.4f}), ({XR_OUT-0.095:.4f}, {YR:.4f}, {RR_TIRE:.4f})])"
        f" | {body_shade} | {mat_p}"
    )

    # Dark inner wheel-well tubs so you never see daylight through the arches + slim flush wheel-arch lip eyebrows!
    for tag_ax, y_ax, r_t, x_o in (("f", YF, RF_TIRE, XF_OUT), ("r", YR, RR_TIRE, XR_OUT)):
        r_lip = r_t + 0.028
        for sx, st in ((-1.0, "L"), (1.0, "R")):
            # Swept crisp painted wheel-arch fender-lip eyebrow (symmetric octagon avoids Frenet twist!)
            arc_pts = []
            for k in range(15):
                ang = math.radians(8.0 + k * (164.0 / 14.0))
                ay = y_ax - r_lip * math.cos(ang)
                az = r_t + r_lip * math.sin(ang)
                if az >= 0.18:
                    ax = sx * (min(x_o + 0.018, hull_flank_x(clamp(ay, -1.98, 1.92), az, arch) + 0.002))
                    arc_pts.append((ax, ay, az))
            if len(arc_pts) >= 4:
                lines.append(f"arch_lip_{tag_ax}_{st} = {emit_sweep(emit_oct_profile(0.015, 0.015), arc_pts, segs=22)} | {mat_p}")
            # Dark recessed inner wheel-well backing cylinder (tucked safely behind tire & below fender crown!)
            lines.append(f"arch_tub_{tag_ax}_{st} = cyl({r_t - 0.045:.4f}, 0.05, segs=32, axis=x, at=({sx*(x_o - 0.29):.4f}, {y_ax:.4f}, {r_t:.4f})) | {mat_d}")

    # 2. Wrap-Around Glass Greenhouse Canopy + Flush Sheet Roof Cap + Continuous NURBS A/C Pillars + Mirrors
    lines.append("\n# 2. Wrap-Around Greenhouse Canopy, Flush Sheet Roof Cap & NURBS A/C Pillars")
    cy_list = [-0.92 + i * (2.38 / 21.0) for i in range(22)]
    can_loops = []
    for y in cy_list:
        xb, xr, zb, zre, zrc = eval_canopy(y, bubble=bubble)
        hp = [
            (0.0, zrc),
            (xr * 0.42, lerp(zrc, zre, 0.18)),
            (xr * 0.78, lerp(zrc, zre, 0.62)),
            (xr, zre),
            (lerp(xr, xb, 0.38), lerp(zre, zb, 0.28)),
            (lerp(xr, xb, 0.74), lerp(zre, zb, 0.64)),
            (xb, zb),
            (xb * 0.90, zb - 0.06),
            (0.0, zb - 0.06),
        ]
        full = list(hp) + [(-x, z) for (x, z) in reversed(hp[1:-1])]
        can_loops.append(full)
    lines.append(f"canopy_glass = {emit_loft(can_loops, cy_list)} | smooth(60) | {mat_glass}")

    if not bubble:
        # Flush curved painted roof cap hugging the exact glass canopy top surface!
        mat_roof = mat_s if spec.get("roof_secondary", False) else mat_p
        ry_list = [-0.14 + i * (1.50 / 13.0) for i in range(14)]
        rgrid = []
        for y in ry_list:
            _, xr, _, _, _ = eval_canopy(y, bubble=False)
            row = []
            for iu in range(11):
                u = -1.0 + 2.0 * (iu / 10.0)
                x = u * (xr + 0.016)
                z = canopy_roof_z(x, y, bubble=False) + 0.016
                row.append((x, y, z))
            rgrid.append(row)
        lines.append(f"body_roof_cap = {emit_sheet(rgrid, thickness=0.034)} | smooth(60) | {mat_roof}")

        # Continuous silky-smooth A-pillar -> roof rail -> widening C-pillar arch via NURBS sweep!
        for sx, st in ((-1.0, "L"), (1.0, "R")):
            a_pts = []
            for y in (-0.88, -0.68, -0.44, -0.20, 0.06, 0.34, 0.62, 0.92, 1.24):
                xb, xr, zb, zre, _ = eval_canopy(y, bubble=False)
                a_pts.append((sx * (xr + 0.008), y, zre + 0.008))
            lines.append(f"pillar_arch_{st} = {emit_sweep(emit_rect_profile(0.034, 0.022), a_pts, segs=26, scale_end=1.30)} | smooth(60) | {mat_pillar}")
            # Sculpted C-pillar rear buttress fin blending roof rail seamlessly into rear haunch
            c_pts = []
            for y in (0.48, 0.72, 0.98, 1.26, 1.46):
                xb, xr, zb, zre, _ = eval_canopy(y, bubble=False)
                t = (y - 0.48) / 0.98
                c_pts.append((sx * lerp(xr + 0.012, xb + 0.016, t), y, lerp(zre - 0.012, zb + 0.018, t)))
            lines.append(f"c_pillar_{st} = {emit_sweep(emit_rect_profile(0.052, 0.038), c_pts, segs=16, scale_end=1.25)} | smooth(55) | {mat_p}")
    else:
        # Chrono B: Sleek slender curved golden frame collar hugging the bubble dome beltline!
        for sx, st in ((-1.0, "L"), (1.0, "R")):
            b_pts = []
            for y in (-0.86, -0.50, -0.10, 0.30, 0.72, 1.18):
                xb, _, zb, _, _ = eval_canopy(y, True)
                bx = xb + 0.016
                bz = max(zb + 0.056, hull_top_z(bx, y, arch) + 0.016)
                b_pts.append((sx * bx, y, bz))
            lines.append(f"dome_rim_{st} = {emit_sweep(emit_oct_profile(0.022, 0.022), b_pts, segs=22)} | {mat_p}")

    # Compact sculpted aerodynamic roof air scoop (where present in concept)
    if spec["roof_scoop"] and not bubble:
        sc_y = [0.28, 0.56, 0.92, 1.28]
        sc_l = []
        for i, y in enumerate(sc_y):
            zc = canopy_roof_z(0, y, False) + 0.025
            hw = [0.16, 0.15, 0.11, 0.045][i]
            hh = [0.095, 0.088, 0.062, 0.022][i]
            sc_l.append([(-hw, zc - 0.02), (-hw*0.82, zc + hh), (0.0, zc + hh + 0.012), (hw*0.82, zc + hh), (hw, zc - 0.02)])
        lines.append(f"roof_scoop = {emit_loft(sc_l, sc_y)} | smooth(45) | {mat_p}")
        lines.append(f"roof_scoop_in = box(0.22, 0.06, 0.065, at=(0, 0.275, {canopy_roof_z(0, 0.28, False)+0.068:.4f})) | {mat_d}")

    # Aerodynamic teardrop wing mirrors on slender curved stalks
    for sx, st in ((-1.0, "L"), (1.0, "R")):
        lines.append(f"mirror_stk_{st} = {emit_sweep(emit_oct_profile(0.016, 0.014), [(sx*0.68, -0.44, 0.78), (sx*0.84, -0.40, 0.85)], segs=6)} | {mat_p}")
        lines.append(f"mirror_cap_{st} = sphere(0.095, segs=18, rings=12) | scale(1.25, 0.72, 0.52) | move({sx*0.87:.4f}, -0.39, 0.86) | {mat_p}")

    # 3. Fierce Sculpted Front Fascia (V-Prow Beak, Twin Trapezoidal Intakes, Outer Cheeks, Lower Fang Splitters & Side Skirts)
    lines.append("\n# 3. Sculpted Front Fascia, Twin Intakes, Lower Fang Splitters & Side Skirts")
    # Forward-jutting center V-prow nose bridge
    nose_l = [
        [(-0.20, 0.23), (-0.24, 0.36), (0.0, 0.40), (0.24, 0.36), (0.20, 0.23), (0.0, 0.21)],
        [(-0.34, 0.20), (-0.38, 0.42), (0.0, 0.46), (0.38, 0.42), (0.34, 0.20), (0.0, 0.18)],
        [(-0.42, 0.18), (-0.46, 0.46), (0.0, 0.50), (0.46, 0.46), (0.42, 0.18), (0.0, 0.16)],
    ]
    lines.append(f"nose_beak = {emit_loft(nose_l, [-2.14, -1.98, -1.78])} | smooth(32) | {mat_p}")
    # Tiny metallic nose crest emblem
    lines.append(f"nose_badge = cone(0.055, 0.045, 0.018, segs=6, at=(0, -2.01, 0.435), rot=(26, 0, 0)) | {mat_s}")

    # Recessed dark curved honeycomb grille backing behind the twin trapezoidal intakes
    grille_pts = [(-0.22, -2.02), (0.22, -2.02), (0.90, -1.84), (0.92, -1.58), (-0.92, -1.58), (-0.90, -1.84)]
    lines.append(f"front_grille = {emit_extrude_2d(grille_pts, 0.145, 0.435)} | {mat_d}")
    # Center chin under-splitter lip
    lines.append(f"chin_center = {emit_extrude_2d([(-0.38,-2.09),(0.38,-2.09),(0.44,-1.94),(-0.44,-1.94)], 0.125, 0.175)} | {mat_d}")

    for sx, st in ((-1.0, "L"), (1.0, "R")):
        # Bold sweeping lower front splitter fang framing each trapezoidal intake
        fang_pts = [
            (sx*0.30, -2.08), (sx*0.42, -2.13), (sx*0.98, -1.96), (sx*1.07, -1.66),
            (sx*0.93, -1.66), (sx*0.86, -1.87), (sx*0.44, -2.00), (sx*0.32, -1.95),
        ]
        if sx < 0:
            fang_pts = list(reversed(fang_pts))
        lines.append(f"splitter_fang_{st} = {emit_extrude_2d(fang_pts, 0.122, 0.195, bevel_w=0.012)} | {mat_split}")

        # Outer sculpted cheek intake pillar sweeping down from front fender flare to splitter corner
        chk_p = [(sx*0.92, -1.86, 0.48), (sx*0.97, -1.92, 0.34), (sx*1.00, -1.90, 0.18)]
        lines.append(f"cheek_pillar_{st} = {emit_sweep(emit_rect_profile(0.055, 0.085), chk_p, segs=10)} | smooth(40) | {mat_p}")
        # Inner trapezoidal intake vertical splitter strut bridging nose beak down to fang
        in_p = [(sx*0.26, -2.06, 0.34), (sx*0.38, -2.08, 0.18)]
        lines.append(f"intake_strut_{st} = {emit_sweep(emit_rect_profile(0.042, 0.055), in_p, segs=6)} | {mat_p}")

        # Glowing U-bracket / L-blade intake DRL accent tube framing the trapezoidal intake!
        if spec["drl_intake"]:
            drl_pts = [
                (sx*0.38, -2.04, 0.34),
                (sx*0.78, -1.94, 0.33),
                (sx*0.92, -1.87, 0.21),
            ]
            lines.append(f"intake_drl_{st} = {emit_sweep(emit_oct_profile(0.016, 0.016), drl_pts, segs=12)} | {mat_led}")

        # Continuous sweeping aerodynamic side skirt blade linking front & rear wheel arches
        sk_pts = [
            (sx*0.96, -0.78, 0.17),
            (sx*0.94, -0.30, 0.16),
            (sx*0.94,  0.34, 0.16),
            (sx*1.02,  0.70, 0.21),
        ]
        lines.append(f"side_skirt_{st} = {emit_sweep(emit_rect_profile(0.072, 0.048), sk_pts, segs=16, scale_end=1.18)} | {mat_skirt}")

        # Recessed dark predatory boomerang side-intake baffle nestled deep inside the waist-to-haunch flare!
        sv_quad = [(0.34, 0.22), (0.64, 0.28), (0.68, 0.72), (0.48, 0.62)]
        lines.append(f"side_intake_{st} = {emit_surface_patch_flank(sv_quad, arch, 6, 5, x_off=0.004, thickness=0.032, side=sx)} | {mat_d}")

    # 4. Flush Surface-Projected Headlights, Glowing LED Eyebrows & Rear Diffuser/Taillights
    lines.append("\n# 4. Flush Projected Headlights, LED Eyebrows & Rear Diffuser / Taillights")
    hl_quad = [(0.34, -1.94), (0.50, -1.91), (0.72, -1.52), (0.56, -1.52)]
    for mx, st in ((False, "R"), (True, "L")):
        sx = -1.0 if mx else 1.0
        # Smoked curved glass headlight housing tucked cleanly inside inner hood-to-fender pocket
        lines.append(f"hl_housing_{st} = {emit_surface_patch_top(hl_quad, arch, 8, 5, z_off=0.006, thickness=0.014, mirror_x=mx)} | {mat_d}")
        # Fierce slanted glowing LED headlight brow & lower blade
        brow = [(sx*xv, yv, hull_top_z(xv, yv, arch) + 0.016) for yv, xv in ((-1.92, 0.36), (-1.78, 0.49), (-1.62, 0.60), (-1.51, 0.69))]
        low_b = [(sx*xv, yv, hull_top_z(xv, yv, arch) + 0.016) for yv, xv in ((-1.90, 0.43), (-1.75, 0.57), (-1.58, 0.67))]
        lines.append(f"hl_led_top_{st} = {emit_sweep(emit_oct_profile(0.017, 0.012), brow, segs=14, scale_end=0.45)} | {mat_led}")
        lines.append(f"hl_led_bot_{st} = {emit_sweep(emit_oct_profile(0.014, 0.010), low_b, segs=10, scale_end=0.35)} | {mat_led}")
        # Sleek wrap-around rear LED taillight strip
        tl_pts = [(sx*0.26, 1.98, 0.70), (sx*0.64, 1.93, 0.72), (sx*0.86, 1.82, 0.75)]
        lines.append(f"taillight_{st} = {emit_sweep(emit_oct_profile(0.022, 0.018), tl_pts, segs=12, scale_end=0.6)} | {mat_tail}")
        # Twin quad-style exhaust tips
        lines.append(f"exh_{st}1 = pipe(0.068, 0.052, 0.22) | rot(90, 0, 0) | move({sx*0.42:.3f}, 1.98, 0.28) | {mat_s}")
        lines.append(f"exh_{st}2 = pipe(0.068, 0.052, 0.22) | rot(90, 0, 0) | move({sx*0.58:.3f}, 1.96, 0.28) | {mat_s}")

    # Aggressive rear diffuser & 4 vertical aero strakes
    lines.append(f"rear_diffuser = box(1.52, 0.28, 0.24, at=(0, 1.90, 0.27)) | bevel(all, 0.02) | {mat_d}")
    for dx in (-0.52, -0.18, 0.18, 0.52):
        lines.append(f"diff_fin_{int(abs(dx)*100)}{'L' if dx<0 else 'R'} = box(0.042, 0.34, 0.20, at=({dx:.2f}, 1.94, 0.25)) | {mat_d}")

    # 5. Signature Wing, Hood Crest & Side-Door Motifs (Unique to Each of the 13 Concepts!)
    lines.append(f"\n# 5. Signature Wing ({spec['wing_type']}), Hood & Side Motifs")
    lines.extend(emit_wing(spec, mat_p, mat_s, mat_d, mat_led))
    lines.extend(emit_side_and_hood_motifs(spec, mat_p, mat_s, mat_d, mat_led))

    # 6. Four True Concave Deep-Dish Forged Supercar Wheels (Z = 0.000 ground contact!)
    lines.append(f"\n# 6. Concave Deep-Dish Wheels ({spec['wheel']}) — Exact Z=0.000 Contact")
    lines.extend(emit_wheel_assembly("wheel_fl", RF_TIRE, RF_RIM, WF_TIRE, XF_OUT, YF, -1.0, spec["wheel"], mat_tire, mat_rim, mat_s, mat_led, mat_d, mat_cal))
    lines.extend(emit_wheel_assembly("wheel_fr", RF_TIRE, RF_RIM, WF_TIRE, XF_OUT, YF,  1.0, spec["wheel"], mat_tire, mat_rim, mat_s, mat_led, mat_d, mat_cal))
    lines.extend(emit_wheel_assembly("wheel_rl", RR_TIRE, RR_RIM, WR_TIRE, XR_OUT, YR, -1.0, spec["wheel"], mat_tire, mat_rim, mat_s, mat_led, mat_d, mat_cal))
    lines.extend(emit_wheel_assembly("wheel_rr", RR_TIRE, RR_RIM, WR_TIRE, XR_OUT, YR,  1.0, spec["wheel"], mat_tire, mat_rim, mat_s, mat_led, mat_d, mat_cal))

    if spec["shadow_lip_glow"]:
        for tag, r_rim, y_ax, x_o in (("fl", RF_RIM, YF, XF_OUT), ("fr", RF_RIM, YF, XF_OUT), ("rl", RR_RIM, YR, XR_OUT), ("rr", RR_RIM, YR, XR_OUT)):
            sx = -1.0 if tag.endswith("l") else 1.0
            lines.append(f"lip_glow_{tag} = torus({r_rim - 0.006:.4f}, 0.011, segs=40, rings=8) | rot(0, 90, 0) | move({sx*(x_o - 0.012):.4f}, {y_ax:.4f}, {RF_TIRE if tag.startswith('f') else RR_TIRE:.4f}) | {mat_led}")

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Build all 13 Stage-1 Watch Cars in Sculta V4.")
    parser.add_argument("--only", default="", help="Comma-separated substring filter (e.g. 06_metal,01_fire)")
    parser.add_argument("--render-quad", action="store_true", help="Also emit Sculta 4-view quad turnaround PNGs")
    parser.add_argument("--no-build", action="store_true", help="Write .sculta scripts only without running sculta eval")
    args = parser.parse_args()

    os.makedirs(SCULTA_DIR, exist_ok=True)
    os.makedirs(GLB_DIR, exist_ok=True)
    os.makedirs(QUAD_DIR, exist_ok=True)

    filters = [x.strip() for x in args.only.split(",") if x.strip()]
    targets = [c for c in CARS if not filters or any(f in c["id"] for f in filters)]

    jobs_manifest = []
    for idx, spec in enumerate(targets, 1):
        cid = spec["id"]
        sc_path = os.path.join(SCULTA_DIR, f"{cid}.sculta")
        glb_path = os.path.join(GLB_DIR, f"{cid}.glb")
        quad_path = os.path.join(QUAD_DIR, f"{cid}_quad.png")
        studio_path = os.path.join(QUAD_DIR, f"{cid}_studio.png")

        code = generate_car_sculta(spec)
        with open(sc_path, "w", encoding="utf-8") as f:
            f.write(code)

        if not args.no_build:
            cmd = ["sculta", "eval", "--strict", "--scene", "--out", glb_path]
            if args.render_quad:
                cmd += ["--render", quad_path, "--view", "quad", "--size", "720"]
            cmd.append(sc_path)
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                print(f"[FAIL] {cid} (exit {res.returncode}):\n{res.stderr[:1200]}\n{res.stdout[:800]}")
                sys.exit(1)
            first_line = res.stdout.splitlines()[0] if res.stdout else "OK"
            kb = os.path.getsize(glb_path) / 1024.0
            print(f"[{idx:02d}/{len(targets):02d}] {cid:28s} | {first_line:28s} | {kb:6.1f} KB")

        jobs_manifest.append({
            "id": cid,
            "name": spec["name"],
            "cls": spec["cls"],
            "glb": glb_path,
            "png": studio_path,
            "accent": list(spec["accent"]),
            "faceted": spec["faceted"],
            "res_x": 760,
            "res_y": 500,
            "samples": 28,
        })

    manifest_path = "/tmp/v4_render_jobs.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(jobs_manifest, f, indent=2)
    print(f"Wrote {len(jobs_manifest)} jobs to {manifest_path}")


if __name__ == "__main__":
    main()
