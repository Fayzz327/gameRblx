#!/usr/bin/env python3
"""
Sculta V2.3 True-to-Concept 3D Generator for gameRblx — All 13 Stage-1 Watch Cars.

1. Emits 13 sharp multi-panel .sculta recipes (CSG-carved front & side air intakes,
   real painted roof + A/C pillars + separate tinted glass, big deep-dish turbine wheels,
   sculpted M-arched spoilers, and authentic per-car Stage-1 signatures — including
   Metal B: Chrome Valkyrie!).
2. Runs `sculta eval --scene --strict` on every car to export watertight PBR .glb meshes
   into assets/3d/cars/ (ready for Roblox Studio Import 3D) plus Sculta turnaround PNGs.
3. Unless --sculta-only is passed, invokes headless Blender Cycles PBR Studio Photographer
   on the EXACT Sculta-exported .glb meshes to produce glossy dark-studio PBR previews
   matching the concept art presentation, and composes a clean 13-car showcase sheet at
   docs/renders/sculta_cars_stage1_sheet.png.
"""

import glob
import json
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = "/home/antigravity/Fayzz327/gameRblx"
SCULTA_BIN = "/home/antigravity/.local/bin/sculta"
SCULTA_DIR = os.path.join(REPO_ROOT, "assets", "sculta", "cars")
GLB_DIR = os.path.join(REPO_ROOT, "assets", "3d", "cars")
RENDER_DIR = os.path.join(REPO_ROOT, "docs", "renders", "sculta_cars")
SHEET_PATH = os.path.join(REPO_ROOT, "docs", "renders", "sculta_cars_stage1_sheet.png")
STUDIO_SCRIPT = os.path.join(REPO_ROOT, "tools", "sculta", "render_glb_studio.py")

os.makedirs(SCULTA_DIR, exist_ok=True)
os.makedirs(GLB_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)


STAGE1_CARS = [
    # Class 1: Starter (4)
    dict(
        id="01_fire_phoenix_aero",
        title="Fire C — Phoenix Aero",
        klass="Class 1 · Starter",
        badge_rgb=(218, 56, 36),
        primary=(0.68, 0.055, 0.038),
        secondary=(0.86, 0.62, 0.16),
        rim_color=(0.88, 0.64, 0.16),
        accent=(1.00, 0.48, 0.08),
        metallic=0.76,
        roughness=0.18,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="phoenix_aero",
    ),
    dict(
        id="02_water_abyssal_manta",
        title="Water D — Abyssal Manta",
        klass="Class 1 · Starter",
        badge_rgb=(16, 136, 188),
        primary=(0.055, 0.145, 0.34),
        secondary=(0.08, 0.34, 0.56),
        rim_color=(0.12, 0.72, 0.86),
        accent=(0.12, 0.90, 1.00),
        metallic=0.82,
        roughness=0.16,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="abyssal_manta",
    ),
    dict(
        id="03_wind_zephyr_falcon",
        title="Wind A — Zephyr Falcon",
        klass="Class 1 · Starter",
        badge_rgb=(20, 164, 126),
        primary=(0.88, 0.92, 0.94),
        secondary=(0.08, 0.56, 0.48),
        rim_color=(0.24, 0.80, 0.68),
        accent=(0.20, 0.98, 0.76),
        metallic=0.38,
        roughness=0.15,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="zephyr_falcon",
    ),
    dict(
        id="04_earth_crystal_geode",
        title="Earth E — Crystal Geode",
        klass="Class 1 · Starter",
        badge_rgb=(184, 124, 34),
        primary=(0.18, 0.20, 0.23),
        secondary=(0.54, 0.38, 0.18),
        rim_color=(0.86, 0.62, 0.18),
        accent=(1.00, 0.66, 0.10),
        metallic=0.62,
        roughness=0.32,
        faceted=True,
        dome_mode=False,
        wheel_style="turbine5",
        signature="crystal_geode",
    ),
    # Class 2: Advanced (4 — COMPLETE WITH METAL B!)
    dict(
        id="05_lightning_voltspike",
        title="Lightning A — Voltspike",
        klass="Class 2 · Advanced",
        badge_rgb=(218, 168, 18),
        primary=(0.08, 0.14, 0.38),
        secondary=(0.18, 0.24, 0.42),
        rim_color=(0.94, 0.80, 0.16),
        accent=(1.00, 0.88, 0.12),
        metallic=0.78,
        roughness=0.18,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="voltspike",
    ),
    dict(
        id="06_metal_chrome_valkyrie",
        title="Metal B — Chrome Valkyrie",
        klass="Class 2 · Advanced",
        badge_rgb=(122, 138, 156),
        primary=(0.82, 0.85, 0.89),
        secondary=(0.56, 0.60, 0.66),
        rim_color=(0.86, 0.89, 0.93),
        accent=(0.74, 0.90, 1.00),
        metallic=0.95,
        roughness=0.12,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine5",
        signature="chrome_valkyrie",
    ),
    dict(
        id="07_nature_thornrunner",
        title="Nature A — Thornrunner",
        klass="Class 2 · Advanced",
        badge_rgb=(36, 156, 76),
        primary=(0.12, 0.44, 0.17),
        secondary=(0.56, 0.38, 0.18),
        rim_color=(0.62, 0.44, 0.20),
        accent=(0.24, 1.00, 0.54),
        metallic=0.58,
        roughness=0.22,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="thornrunner",
    ),
    dict(
        id="08_toxic_viper_striker",
        title="Toxic B — Viper Striker",
        klass="Class 2 · Advanced",
        badge_rgb=(112, 184, 24),
        primary=(0.08, 0.24, 0.11),
        secondary=(0.10, 0.12, 0.13),
        rim_color=(0.52, 0.94, 0.14),
        accent=(0.56, 1.00, 0.14),
        metallic=0.72,
        roughness=0.18,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="viper_striker",
    ),
    # Class 3: Eclipse (2)
    dict(
        id="09_shadow_spectral_wraith",
        title="Shadow F — Spectral Wraith",
        klass="Class 3 · Eclipse",
        badge_rgb=(78, 88, 100),
        primary=(0.075, 0.082, 0.095),
        secondary=(0.20, 0.22, 0.26),
        rim_color=(0.74, 0.84, 0.88),
        accent=(0.80, 0.92, 0.96),
        metallic=0.55,
        roughness=0.28,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="spectral_wraith",
    ),
    dict(
        id="10_light_photon_drifter",
        title="Light F — Photon Drifter",
        klass="Class 3 · Eclipse",
        badge_rgb=(204, 158, 48),
        primary=(0.92, 0.93, 0.95),
        secondary=(0.82, 0.65, 0.26),
        rim_color=(0.90, 0.74, 0.34),
        accent=(1.00, 0.88, 0.44),
        metallic=0.46,
        roughness=0.13,
        faceted=False,
        dome_mode=False,
        wheel_style="turbine6",
        signature="photon_drifter",
    ),
    # Class 4: Cosmic (3)
    dict(
        id="11_gravity_nebula_vortex",
        title="Gravity F — Nebula Vortex",
        klass="Class 4 · Cosmic",
        badge_rgb=(152, 54, 210),
        primary=(0.18, 0.13, 0.48),
        secondary=(0.68, 0.22, 0.74),
        rim_color=(0.30, 0.16, 0.56),
        accent=(0.92, 0.32, 1.00),
        metallic=0.84,
        roughness=0.15,
        faceted=False,
        dome_mode=False,
        wheel_style="gravity_rings",
        signature="nebula_vortex",
    ),
    dict(
        id="12_chrono_hourglass_hyper",
        title="Chrono B — Hourglass Hyper",
        klass="Class 4 · Cosmic",
        badge_rgb=(176, 134, 52),
        primary=(0.74, 0.57, 0.31),
        secondary=(0.08, 0.34, 0.42),
        rim_color=(0.18, 0.78, 0.86),
        accent=(0.16, 0.96, 1.00),
        metallic=0.86,
        roughness=0.19,
        faceted=False,
        dome_mode=True,
        wheel_style="chrono_hourglass",
        signature="hourglass_hyper",
    ),
    dict(
        id="13_void_tesseract_warp",
        title="Void E — Tesseract Warp",
        klass="Class 4 · Cosmic",
        badge_rgb=(28, 128, 148),
        primary=(0.09, 0.20, 0.26),
        secondary=(0.78, 0.62, 0.28),
        rim_color=(0.24, 0.84, 0.92),
        accent=(0.24, 0.94, 1.00),
        metallic=0.80,
        roughness=0.18,
        faceted=True,
        dome_mode=False,
        wheel_style="turbine6",
        signature="tesseract_warp",
    ),
]


def fmt_rgb(rgb):
    return f"({rgb[0]:.3f}, {rgb[1]:.3f}, {rgb[2]:.3f})"


def wheel_code(spec):
    style = spec["wheel_style"]
    rim_rgb = fmt_rgb(spec["rim_color"])
    acc_rgb = fmt_rgb(spec["accent"])

    if style == "turbine5":
        spokes_f = "\n  ".join([f"_blade_f | rot({a}, 0, 0)," for a in (0, 72, 144, 216, 288)])
        spokes_r = "\n  ".join([f"_blade_r | rot({a}, 0, 0)," for a in (0, 72, 144, 216, 288)])
        return f"""
_blade_f = extrude2d([(-0.025, 0.05), (0.042, 0.05), (0.072, 0.275), (0.012, 0.275)], z0=-0.06, z1=0.06) | rot(0, 90, 0) | rot(0, 0, 14)
_blade_r = extrude2d([(-0.028, 0.05), (0.046, 0.05), (0.078, 0.290), (0.014, 0.290)], z0=-0.065, z1=0.065) | rot(0, 90, 0) | rot(0, 0, 14)

_rim_f = union([
  cyl(0.295, 0.25, segs=28, axis=x) | cut(cyl(0.255, 0.32, segs=28, axis=x)),
  cyl(0.078, 0.19, segs=18, axis=x),
  {spokes_f.rstrip(',')}
]) | mat("alloy_rim", color={rim_rgb}, metallic=0.92, roughness=0.15)

_rim_r = union([
  cyl(0.310, 0.28, segs=28, axis=x) | cut(cyl(0.268, 0.34, segs=28, axis=x)),
  cyl(0.084, 0.21, segs=18, axis=x),
  {spokes_r.rstrip(',')}
]) | mat("alloy_rim", color={rim_rgb}, metallic=0.92, roughness=0.15)

_glow_f = union([
  pipe(0.296, 0.280, 0.272) | rot(0, 90, 0),
  pipe(0.055, 0.038, 0.220) | rot(0, 90, 0)
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.2)

_glow_r = union([
  pipe(0.311, 0.294, 0.298) | rot(0, 90, 0),
  pipe(0.060, 0.042, 0.242) | rot(0, 90, 0)
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.2)
"""

    if style == "gravity_rings":
        return f"""
_rim_f = union([
  cyl(0.295, 0.24, segs=28, axis=x) | cut(cyl(0.240, 0.32, segs=28, axis=x)),
  cyl(0.075, 0.18, segs=18, axis=x),
  box(0.14, 0.042, 0.50, rot=(0, 0, 0)),
  box(0.14, 0.042, 0.50, rot=(90, 0, 0))
]) | mat("alloy_rim", color={rim_rgb}, metallic=0.88, roughness=0.18)

_rim_r = union([
  cyl(0.310, 0.27, segs=28, axis=x) | cut(cyl(0.252, 0.34, segs=28, axis=x)),
  cyl(0.082, 0.20, segs=18, axis=x),
  box(0.16, 0.046, 0.53, rot=(0, 0, 0)),
  box(0.16, 0.046, 0.53, rot=(90, 0, 0))
]) | mat("alloy_rim", color={rim_rgb}, metallic=0.88, roughness=0.18)

# Iconic Gravity F twin concentric glowing neon energy rings!
_glow_f = union([
  pipe(0.298, 0.264, 0.278) | rot(0, 90, 0),
  pipe(0.182, 0.148, 0.286) | rot(0, 90, 0),
  cyl(0.065, 0.285, segs=16, axis=x)
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.8)

_glow_r = union([
  pipe(0.314, 0.278, 0.304) | rot(0, 90, 0),
  pipe(0.194, 0.158, 0.312) | rot(0, 90, 0),
  cyl(0.070, 0.310, segs=16, axis=x)
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.8)
"""

    if style == "chrono_hourglass":
        return f"""
_hg_f = extrude2d([(-0.14, -0.25), (0.14, -0.25), (0.04, 0.0), (0.14, 0.25), (-0.14, 0.25), (-0.04, 0.0)], z0=-0.055, z1=0.055) | rot(0, 90, 0)
_hg_r = extrude2d([(-0.15, -0.27), (0.15, -0.27), (0.045, 0.0), (0.15, 0.27), (-0.15, 0.27), (-0.045, 0.0)], z0=-0.060, z1=0.060) | rot(0, 90, 0)

_rim_f = union([
  cyl(0.295, 0.25, segs=28, axis=x) | cut(cyl(0.252, 0.32, segs=28, axis=x)),
  cyl(0.072, 0.20, segs=18, axis=x)
]) | mat("alloy_rim", color=(0.74, 0.57, 0.31), metallic=0.90, roughness=0.18)

_rim_r = union([
  cyl(0.310, 0.28, segs=28, axis=x) | cut(cyl(0.265, 0.34, segs=28, axis=x)),
  cyl(0.078, 0.22, segs=18, axis=x)
]) | mat("alloy_rim", color=(0.74, 0.57, 0.31), metallic=0.90, roughness=0.18)

# Signature Chrono B glowing cyan hourglass spokes + outer halo!
_glow_f = union([
  pipe(0.296, 0.272, 0.276) | rot(0, 90, 0),
  _hg_f
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.5)

_glow_r = union([
  pipe(0.311, 0.286, 0.302) | rot(0, 90, 0),
  _hg_r
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.5)
"""

    # Default: sleek 6-blade twisted forged turbine rims
    spokes_f = "\n  ".join([f"_blade_f | rot({a}, 0, 0)," for a in (0, 60, 120, 180, 240, 300)])
    spokes_r = "\n  ".join([f"_blade_r | rot({a}, 0, 0)," for a in (0, 60, 120, 180, 240, 300)])
    return f"""
_blade_f = extrude2d([(-0.022, 0.05), (0.036, 0.05), (0.064, 0.275), (0.012, 0.275)], z0=-0.055, z1=0.055) | rot(0, 90, 0) | rot(0, 0, 16)
_blade_r = extrude2d([(-0.024, 0.05), (0.040, 0.05), (0.070, 0.290), (0.014, 0.290)], z0=-0.060, z1=0.060) | rot(0, 90, 0) | rot(0, 0, 16)

_rim_f = union([
  cyl(0.295, 0.25, segs=28, axis=x) | cut(cyl(0.255, 0.32, segs=28, axis=x)),
  cyl(0.076, 0.19, segs=18, axis=x),
  {spokes_f.rstrip(',')}
]) | mat("alloy_rim", color={rim_rgb}, metallic=0.88, roughness=0.16)

_rim_r = union([
  cyl(0.310, 0.28, segs=28, axis=x) | cut(cyl(0.268, 0.34, segs=28, axis=x)),
  cyl(0.082, 0.21, segs=18, axis=x),
  {spokes_r.rstrip(',')}
]) | mat("alloy_rim", color={rim_rgb}, metallic=0.88, roughness=0.16)

_glow_f = union([
  pipe(0.296, 0.276, 0.274) | rot(0, 90, 0),
  pipe(0.052, 0.036, 0.220) | rot(0, 90, 0)
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.2)

_glow_r = union([
  pipe(0.311, 0.290, 0.300) | rot(0, 90, 0),
  pipe(0.058, 0.040, 0.242) | rot(0, 90, 0)
]) | mat("led_accent", color={acc_rgb}, emissive={acc_rgb}, emissive_strength=4.2)
"""


def build_signature(spec):
    """Return per-car extra geometry lists: (body_extra, trim_extra, dark_extra, light_extra, wing_style, fang_mat)."""
    sig = spec["signature"]
    body_extra = []
    trim_extra = []
    dark_extra = []
    light_extra = []
    wing_style = "standard_m"
    fang_on_trim = False  # if True, front splitter fangs get secondary color (like Fire/Earth/Nature/Light/Gravity/Chrono/Void)

    if sig == "phoenix_aero":
        wing_style = "phoenix"
        fang_on_trim = True
        # Golden hood V-crest + golden roof scoop + subtle Stage-1 flame-tip endplates
        trim_extra.extend([
            """extrude2d([
    ( 0.00, -1.52), ( 0.42, -0.96), ( 0.30, -0.86),
    ( 0.00, -1.24), (-0.30, -0.86), (-0.42, -0.96)
  ], z0=0.0, z1=0.042) | rot(10, 0, 0) | move(0, 0, 0.83)""",
            "box(0.30, 0.48, 0.10, at=(0, 0.42, 1.25), rot=(-6, 0, 0)) | bevel(all, 0.02)",
        ])
        light_extra.extend([
            # Subtle Stage-1 swept amber flame accent on side flank & wing endplates
            "box(0.04, 0.62, 0.055, at=(-0.97, 0.08, 0.48), rot=(-12, 0, -6))",
            "box(0.04, 0.62, 0.055, at=( 0.97, 0.08, 0.48), rot=(-12, 0,  6))",
            "cone(0.058, 0.008, 0.38, segs=4, at=(-1.04, 1.92, 1.38), rot=(32, -16, 0))",
            "cone(0.058, 0.008, 0.38, segs=4, at=( 1.04, 1.92, 1.38), rot=(32,  16, 0))",
        ])

    elif sig == "abyssal_manta":
        wing_style = "manta"
        fang_on_trim = True
        # Swept twin manta-ray rear deck arches + glowing bioluminescent cyan scoop trim
        body_extra.extend([
            "box(0.08, 0.92, 0.18, at=(-0.82, 1.32, 0.98), rot=(-16, 0,  8)) | bevel(all, 0.02)",
            "box(0.08, 0.92, 0.18, at=( 0.82, 1.32, 0.98), rot=(-16, 0, -8)) | bevel(all, 0.02)",
        ])
        light_extra.extend([
            "box(0.036, 0.88, 0.042, at=(-0.86, 1.32, 1.06), rot=(-16, 0,  8))",
            "box(0.036, 0.88, 0.042, at=( 0.86, 1.32, 1.06), rot=(-16, 0, -8))",
            "box(0.04, 0.72, 0.04, at=(-0.99, 0.36, 0.66), rot=(-16, 0, -10))",
            "box(0.04, 0.72, 0.04, at=( 0.99, 0.36, 0.66), rot=(-16, 0,  10))",
            "box(0.036, 0.62, 0.036, at=(-0.38, -1.26, 0.65), rot=(14, -8,  14))",
            "box(0.036, 0.62, 0.036, at=( 0.38, -1.26, 0.65), rot=(14,  8, -14))",
        ])

    elif sig == "zephyr_falcon":
        wing_style = "glider"
        fang_on_trim = True
        # Emerald-teal recessed hood panel + emerald roof scoop + door aero swoosh
        trim_extra.extend([
            """extrude2d([
    ( 0.00, -1.50), ( 0.32, -0.94), ( 0.24, -0.82),
    (-0.24, -0.82), (-0.32, -0.94)
  ], z0=0.0, z1=0.036) | rot(10, 0, 0) | move(0, 0, 0.825)""",
            "box(0.32, 0.56, 0.13, at=(0, 0.44, 1.26), rot=(-6, 0, 0)) | bevel(all, 0.025)",
            "box(0.045, 0.82, 0.10, at=(-0.95, 0.10, 0.48), rot=(-14, 0, -6)) | bevel(all, 0.01)",
            "box(0.045, 0.82, 0.10, at=( 0.95, 0.10, 0.48), rot=(-14, 0,  6)) | bevel(all, 0.01)",
        ])
        light_extra.append("box(0.20, 0.045, 0.055, at=(0, 0.16, 1.27))")

    elif sig == "crystal_geode":
        fang_on_trim = True
        # Restrained Stage-1 amber crystal clusters on rear haunches + glowing door crease
        trim_extra.append("box(0.32, 0.48, 0.11, at=(0, 0.40, 1.25), rot=(-6, 0, 0)) | bevel(all, 0.018)")
        light_extra.extend([
            # 2 faceted amber geode shards per rear haunch + amber crystal wingtip accent
            "cone(0.072, 0.010, 0.36, segs=5, at=(-0.94, 1.18, 0.98), rot=(26, -24, 0))",
            "cone(0.072, 0.010, 0.36, segs=5, at=( 0.94, 1.18, 0.98), rot=(26,  24, 0))",
            "cone(0.056, 0.010, 0.28, segs=5, at=(-0.97, 1.44, 0.94), rot=(34, -28, 0))",
            "cone(0.056, 0.010, 0.28, segs=5, at=( 0.97, 1.44, 0.94), rot=(34,  28, 0))",
            "box(0.04, 0.66, 0.04, at=(-0.96, 0.06, 0.46), rot=(-16, 0, -5))",
            "box(0.04, 0.66, 0.04, at=( 0.96, 0.06, 0.46), rot=(-16, 0,  5))",
        ])

    elif sig == "voltspike":
        # Electric yellow hood core + signature side bolt slash + Stage-1 volt endplate tips
        light_extra.extend([
            """extrude2d([
    ( 0.00, -1.44), ( 0.24, -1.04), (-0.24, -1.04)
  ], z0=0.0, z1=0.036) | rot(10, 0, 0) | move(0, 0, 0.825)""",
            # Sharp glowing yellow side lightning bolt slash along doors
            "box(0.04, 0.48, 0.06, at=(-0.96, -0.02, 0.50), rot=(-22, 0, -4))",
            "box(0.04, 0.48, 0.06, at=( 0.96, -0.02, 0.50), rot=(-22, 0,  4))",
            "box(0.04, 0.36, 0.05, at=(-0.97,  0.26, 0.54), rot=( 18, 0, -6))",
            "box(0.04, 0.36, 0.05, at=( 0.97,  0.26, 0.54), rot=( 18, 0,  6))",
            "cone(0.050, 0.008, 0.36, segs=4, at=(-1.04, 1.92, 1.38), rot=(30, -14, 0))",
            "cone(0.050, 0.008, 0.36, segs=4, at=( 1.04, 1.92, 1.38), rot=(30,  14, 0))",
        ])

    elif sig == "chrome_valkyrie":
        wing_style = "valkyrie"
        # Signature central Valkyrie dorsal shark fin behind roof scoop
        body_extra.append(
            """extrude2d([
    ( 0.90, 1.14), ( 1.62, 1.34), ( 1.46, 0.98), ( 0.88, 0.94)
  ], z0=-0.036, z1=0.036) | rot(90, 0, 90) | bevel(all, 0.008)"""
        )

    elif sig == "thornrunner":
        wing_style = "leaf"
        fang_on_trim = True
        # Sculpted warm bronze nose bridge plate + bronze roof cap + glowing circular emerald side core
        trim_extra.extend([
            "box(0.74, 0.34, 0.09, at=(0, -1.78, 0.49), rot=(18, 0, 0)) | bevel(all, 0.02)",
            "box(0.68, 0.72, 0.06, at=(0, 0.24, 1.24)) | bevel(all, 0.02)",
        ])
        light_extra.extend([
            """extrude2d([
    ( 0.00, -1.46), ( 0.24, -1.04), ( 0.00, -0.92), (-0.24, -1.04)
  ], z0=0.0, z1=0.040) | rot(10, 0, 0) | move(0, 0, 0.83)""",
            # Iconic glowing circular emerald Watch-core medallion on each door flank!
            "cyl(0.145, 0.06, segs=22, axis=x, at=(-0.95, 0.14, 0.50))",
            "cyl(0.145, 0.06, segs=22, axis=x, at=( 0.95, 0.14, 0.50))",
        ])

    elif sig == "viper_striker":
        wing_style = "viper"
        # Matte carbon hood panel + twin glowing lime viper fangs in front mouth + side gill slashes
        dark_extra.append(
            "box(0.56, 0.94, 0.04, at=(0, -1.24, 0.65), rot=(13, 0, 0)) | bevel(all, 0.01)"
        )
        light_extra.extend([
            # Twin glowing acid-lime viper fangs peeking inside front grille!
            "cone(0.044, 0.008, 0.20, segs=4, at=(-0.22, -2.01, 0.25), rot=(160, 0, 0))",
            "cone(0.044, 0.008, 0.20, segs=4, at=( 0.22, -2.01, 0.25), rot=(160, 0, 0))",
            # Glowing lime hood vent slats + 3 angled side-gill slashes on each door
            "box(0.14, 0.34, 0.032, at=(-0.44, -1.28, 0.69), rot=(14, -8,  14))",
            "box(0.14, 0.34, 0.032, at=( 0.44, -1.28, 0.69), rot=(14,  8, -14))",
            "box(0.04, 0.12, 0.18, at=(-0.96, -0.06, 0.48), rot=(-28, 0, -4))",
            "box(0.04, 0.12, 0.18, at=(-0.97,  0.10, 0.50), rot=(-28, 0, -4))",
            "box(0.04, 0.12, 0.18, at=(-0.98,  0.26, 0.52), rot=(-28, 0, -4))",
            "box(0.04, 0.12, 0.18, at=( 0.96, -0.06, 0.48), rot=(-28, 0,  4))",
            "box(0.04, 0.12, 0.18, at=( 0.97,  0.10, 0.50), rot=(-28, 0,  4))",
            "box(0.04, 0.12, 0.18, at=( 0.98,  0.26, 0.52), rot=(-28, 0,  4))",
        ])

    elif sig == "spectral_wraith":
        wing_style = "stealth"
        # Ultra-clean dark stealth silhouette + glowing silver-ash side-intake highlight
        light_extra.extend([
            "box(0.04, 0.34, 0.045, at=(-0.98, 0.44, 0.62), rot=(-22, 0, -12))",
            "box(0.04, 0.34, 0.045, at=( 0.98, 0.44, 0.62), rot=(-22, 0,  12))",
            "box(0.032, 0.98, 0.030, at=(-0.95, -0.02, 0.20))",
            "box(0.032, 0.98, 0.030, at=( 0.95, -0.02, 0.20))",
        ])

    elif sig == "photon_drifter":
        fang_on_trim = True
        # Dual champagne-gold roof stripes + gold hood vent frame + warm golden prism bar
        trim_extra.extend([
            "box(0.16, 1.18, 0.045, at=(-0.34, 0.30, 1.23)) | bevel(all, 0.01)",
            "box(0.16, 1.18, 0.045, at=( 0.34, 0.30, 1.23)) | bevel(all, 0.01)",
            "box(0.46, 0.10, 0.045, at=( 0.00, -1.46, 0.56), rot=(15, 0, 0)) | bevel(all, 0.01)",
        ])
        light_extra.extend([
            "box(0.42, 0.06, 0.042, at=(0, -1.48, 0.58), rot=(15, 0, 0))",
            "box(0.04, 0.44, 0.042, at=(-0.98, 0.46, 0.58), rot=(-22, 0, -12))",
            "box(0.04, 0.44, 0.042, at=( 0.98, 0.46, 0.58), rot=(-22, 0,  12))",
        ])

    elif sig == "nebula_vortex":
        wing_style = "curved_cosmic"
        fang_on_trim = True
        # Signature concentric glowing magenta-violet nebula vortex rings in side scoops!
        light_extra.extend([
            "pipe(0.24, 0.19, 0.055) | rot(0, 90, 0) | move(-0.96, 0.26, 0.54)",
            "pipe(0.14, 0.10, 0.065) | rot(0, 90, 0) | move(-0.97, 0.26, 0.54)",
            "cyl(0.055, 0.075, segs=16, axis=x, at=(-0.98, 0.26, 0.54))",
            "pipe(0.24, 0.19, 0.055) | rot(0, 90, 0) | move( 0.96, 0.26, 0.54)",
            "pipe(0.14, 0.10, 0.065) | rot(0, 90, 0) | move( 0.97, 0.26, 0.54)",
            "cyl(0.055, 0.075, segs=16, axis=x, at=( 0.98, 0.26, 0.54))",
        ])

    elif sig == "hourglass_hyper":
        wing_style = "chrono"
        fang_on_trim = True
        # Iconic 3D glowing cyan hourglass sculpted INSIDE the translucent glass dome + nose & tail gems!
        light_extra.extend([
            # Glowing 3D cyan hourglass (tips meeting cleanly at center!) visible through dome canopy!
            "cone(0.24, 0.045, 0.42, segs=20, at=(0, -0.02, 0.96), rot=(-90, 0, 0))",
            "cone(0.24, 0.045, 0.42, segs=20, at=(0,  0.46, 0.96), rot=( 90, 0, 0))",
            # Glowing cyan nose triangle gem + rear spine crystal
            """extrude2d([
    ( 0.00, -1.50), ( 0.22, -1.08), (-0.22, -1.08)
  ], z0=0.0, z1=0.040) | rot(10, 0, 0) | move(0, 0, 0.83)""",
            "box(0.22, 0.52, 0.10, at=(0, 1.46, 0.96), rot=(-18, 0, 0)) | bevel(all, 0.02)",
        ])

    elif sig == "tesseract_warp":
        fang_on_trim = True
        # Brushed gold geometric hood trim + glowing cyan geometric edge accents
        trim_extra.extend([
            "box(0.05, 0.96, 0.045, at=(0, -1.26, 0.65), rot=(12, 0, 0))",
            "box(0.05, 0.42, 0.045, at=(-0.98, 0.44, 0.54), rot=( 38, 0, -10))",
            "box(0.05, 0.42, 0.045, at=(-0.98, 0.44, 0.54), rot=(-38, 0, -10))",
            "box(0.05, 0.42, 0.045, at=( 0.98, 0.44, 0.54), rot=( 38, 0,  10))",
            "box(0.05, 0.42, 0.045, at=( 0.98, 0.44, 0.54), rot=(-38, 0,  10))",
        ])
        light_extra.extend([
            "box(0.036, 0.72, 0.036, at=(-0.95, 0.02, 0.64), rot=(-10, 0, -6))",
            "box(0.036, 0.72, 0.036, at=( 0.95, 0.02, 0.64), rot=(-10, 0,  6))",
        ])

    return body_extra, trim_extra, dark_extra, light_extra, wing_style, fang_on_trim


def build_wing_code(spec, wing_style):
    p_rgb = fmt_rgb(spec["primary"])
    s_rgb = fmt_rgb(spec["secondary"])
    mat_primary = f'mat("paint_primary", color={p_rgb}, metallic={spec["metallic"]}, roughness={spec["roughness"]})'
    mat_secondary = f'mat("paint_secondary", color={s_rgb}, metallic=0.82, roughness=0.22)'
    mat_carbon = 'mat("carbon_trim", color=(0.07, 0.08, 0.10), metallic=0.35, roughness=0.38)'

    if wing_style == "viper":
        wing_mat = mat_carbon
        ep_mat = f'mat("led_accent", color={fmt_rgb(spec["accent"])}, emissive={fmt_rgb(spec["accent"])}, emissive_strength=4.2)'
    elif wing_style == "chrono":
        wing_mat = mat_secondary
        ep_mat = mat_primary
    elif wing_style in ("phoenix", "glider", "leaf"):
        wing_mat = mat_primary
        ep_mat = mat_secondary
    else:
        wing_mat = mat_primary
        ep_mat = mat_primary

    span = 1.06 if wing_style in ("valkyrie", "glider") else 1.00
    dip = -1.11 if wing_style == "leaf" else (-1.13 if wing_style != "curved_cosmic" else -1.19)
    tip_z = -1.23 if wing_style != "curved_cosmic" else -1.15

    return f"""
_m_wing = loft([
  (-{span:.2f}, [({tip_z:.2f}, -0.06), ({tip_z - 0.04:.2f},  0.24), ({tip_z + 0.02:.2f},  0.24), ({tip_z + 0.05:.2f}, -0.06)]),
  (-0.46, [(-1.18, -0.14), (-1.22,  0.16), (-1.16,  0.16), (-1.13, -0.14)]),
  ( 0.00, [({dip:.2f}, -0.10), ({dip - 0.04:.2f},  0.18), ({dip + 0.02:.2f},  0.18), ({dip + 0.05:.2f}, -0.10)]),
  ( 0.46, [(-1.18, -0.14), (-1.22,  0.16), (-1.16,  0.16), (-1.13, -0.14)]),
  ( {span:.2f}, [({tip_z:.2f}, -0.06), ({tip_z - 0.04:.2f},  0.24), ({tip_z + 0.02:.2f},  0.24), ({tip_z + 0.05:.2f}, -0.06)])
], segs=4) | rot(0, 90, 0) | move(0, 1.72, 0)

_ep_base = extrude2d([
  (-0.24, -0.15), ( 0.30,  0.20), ( 0.24,  0.00), (-0.14, -0.22)
], z0=-0.030, z1=0.030) | rot(90, 0, 90) | bevel(all, 0.006)

_endplate_L = _ep_base | rot(0, -16, 0) | move(-{span:.2f}, 1.80, {-tip_z - 0.01:.2f})
_endplate_R = _ep_base | rot(0,  16, 0) | move( {span:.2f}, 1.80, {-tip_z - 0.01:.2f})

_pylon_L = extrude2d([(1.36, 0.80), (1.64, 1.15), (1.80, 1.15), (1.58, 0.80)], z0=-0.034, z1=0.034) | rot(90, 0, 90) | move(-0.46, 0, 0)
_pylon_R = extrude2d([(1.36, 0.80), (1.64, 1.15), (1.80, 1.15), (1.58, 0.80)], z0=-0.034, z1=0.034) | rot(90, 0, 90) | move( 0.46, 0, 0)

spoiler = union([_m_wing, _pylon_L, _pylon_R]) | {wing_mat}
spoiler_tips = union([_endplate_L, _endplate_R]) | {ep_mat}
"""


def build_sculta_source(spec):
    body_extra, trim_extra, dark_extra, light_extra, wing_style, fang_on_trim = build_signature(spec)
    hull_subsurf = 1 if spec["faceted"] else 2
    hull_shading = "| flat()" if spec["faceted"] else ""

    p_rgb = fmt_rgb(spec["primary"])
    s_rgb = fmt_rgb(spec["secondary"])
    a_rgb = fmt_rgb(spec["accent"])

    # Cabin structure: either standard painted roof + A/C pillars OR Chrono panoramic translucent glass dome!
    if spec["dome_mode"]:
        cabin_body_items = []
        canopy_block = """
def glass_ring(wb, wr, zb, zr) = [
  ( 0.0,       -zr),
  ( wr,        -(zr - 0.03)),
  ( wb,        -(zb + (zr - zb) * 0.56)),
  ( wb * 0.96, -zb),
  ( 0.0,       -(zb - 0.02)),
  (-wb * 0.96, -zb),
  (-wb,        -(zb + (zr - zb) * 0.56)),
  (-wr,        -(zr - 0.03))
]

canopy = loft([
  (-0.96, glass_ring(0.55, 0.34, 0.64, 0.76)),
  (-0.52, glass_ring(0.68, 0.48, 0.67, 1.06)),
  ( 0.04, glass_ring(0.71, 0.52, 0.69, 1.25)),
  ( 0.60, glass_ring(0.65, 0.46, 0.73, 1.21)),
  ( 1.06, glass_ring(0.49, 0.31, 0.76, 1.03)),
  ( 1.44, glass_ring(0.31, 0.17, 0.76, 0.87))
], segs=10) | rot(-90, 0, 0) | subsurf(levels=2)
  | mat("cockpit_glass_dome", color=(0.10, 0.58, 0.68), metallic=0.10, roughness=0.04, alpha=0.35, transmission=0.75, ior=1.45)
"""
    else:
        cabin_body_items = [
            "_roof_cap",
            "_apillar_L", "_apillar_R",
            "_cpillar_L", "_cpillar_R",
            "_roof_scoop",
        ]
        canopy_block = """
def glass_ring(wb, wr, zb, zr) = [
  ( 0.0,       -zr),
  ( wr,        -(zr - 0.03)),
  ( wb,        -(zb + (zr - zb) * 0.56)),
  ( wb * 0.96, -zb),
  ( 0.0,       -(zb - 0.02)),
  (-wb * 0.96, -zb),
  (-wb,        -(zb + (zr - zb) * 0.56)),
  (-wr,        -(zr - 0.03))
]

canopy = loft([
  (-0.92, glass_ring(0.55, 0.34, 0.64, 0.72)),
  (-0.52, glass_ring(0.67, 0.47, 0.68, 0.96)),
  (-0.10, glass_ring(0.70, 0.49, 0.70, 1.16)),
  ( 0.46, glass_ring(0.65, 0.45, 0.74, 1.15)),
  ( 0.94, glass_ring(0.49, 0.31, 0.77, 1.00)),
  ( 1.38, glass_ring(0.31, 0.17, 0.77, 0.86))
], segs=8) | rot(-90, 0, 0) | subsurf(levels=2)
  | mat("cockpit_glass", color=(0.04, 0.055, 0.08), metallic=0.20, roughness=0.04)
"""

    body_items = [
        "_hull_carved",
        "_scoop_L", "_scoop_R",
        "_mirror_L", "_mirror_R",
    ] + cabin_body_items + ([] if fang_on_trim else ["_fang_L", "_fang_R"]) + body_extra

    trim_items = ([
        "_fang_L", "_fang_R",
    ] if fang_on_trim else []) + [
        "_skirt_fin_f | move(-0.95, 0, 0)",
        "_skirt_fin_f | move( 0.95, 0, 0)",
        "_skirt_fin_r | move(-0.97, 0, 0)",
        "_skirt_fin_r | move( 0.97, 0, 0)",
        "box(0.74, 0.09, 0.045, at=(0, -2.04, 0.16)) | bevel(all, 0.01)",
        "cyl(0.068, 0.22, segs=16, axis=y, at=(-0.50, 2.00, 0.30))",
        "cyl(0.068, 0.22, segs=16, axis=y, at=(-0.34, 2.00, 0.30))",
        "cyl(0.068, 0.22, segs=16, axis=y, at=( 0.34, 2.00, 0.30))",
        "cyl(0.068, 0.22, segs=16, axis=y, at=( 0.50, 2.00, 0.30))",
    ] + trim_extra

    dark_items = [
        "box(0.72, 0.16, 0.15, at=( 0.00, -1.94, 0.23))",
        "box(0.46, 0.16, 0.20, at=(-0.60, -1.80, 0.29), rot=(0, 0,  22))",
        "box(0.46, 0.16, 0.20, at=( 0.60, -1.80, 0.29), rot=(0, 0, -22))",
        "_hood_vent_center",
        "box(0.14, 0.34, 0.022, at=(-0.44, -1.28, 0.665), rot=(14, -8,  14))",
        "box(0.14, 0.34, 0.022, at=( 0.44, -1.28, 0.665), rot=(14,  8, -14))",
        # Deep dark slatted side-intake backing + 3 angled horizontal louvers cleanly filling carved cavity!
        "box(0.10, 0.46, 0.42, at=(-0.95, 0.46, 0.54), rot=(-18, 0, -14))",
        "box(0.10, 0.46, 0.42, at=( 0.95, 0.46, 0.54), rot=(-18, 0,  14))",
        "box(0.12, 0.34, 0.04, at=(-0.98, 0.44, 0.44), rot=(0, 0, -14))",
        "box(0.12, 0.34, 0.04, at=(-0.99, 0.48, 0.54), rot=(0, 0, -14))",
        "box(0.12, 0.34, 0.04, at=(-1.00, 0.52, 0.64), rot=(0, 0, -14))",
        "box(0.12, 0.34, 0.04, at=( 0.98, 0.44, 0.44), rot=(0, 0,  14))",
        "box(0.12, 0.34, 0.04, at=( 0.99, 0.48, 0.54), rot=(0, 0,  14))",
        "box(0.12, 0.34, 0.04, at=( 1.00, 0.52, 0.64), rot=(0, 0,  14))",
        # Sleek lower side rockers & rear diffuser
        "box(0.11, 1.54, 0.07, at=(-0.91, -0.02, 0.17)) | bevel(all, 0.015)",
        "box(0.11, 1.54, 0.07, at=( 0.91, -0.02, 0.17)) | bevel(all, 0.015)",
        "box(1.48, 0.24, 0.22, at=(0, 1.94, 0.28)) | bevel(all, 0.02)",
        "box(0.05, 0.30, 0.18, at=(-0.44, 1.96, 0.26))",
        "box(0.05, 0.30, 0.18, at=( 0.00, 1.96, 0.26))",
        "box(0.05, 0.30, 0.18, at=( 0.44, 1.96, 0.26))",
    ] + ([] if spec["dome_mode"] else ["box(0.20, 0.07, 0.07, at=(0, 0.35, 1.24))"]) + dark_extra

    light_items = [
        "_hl_L", "_hl_R",
        # Sharp C-shaped glowing DRL bars hugging the twin front intakes
        "box(0.42, 0.04, 0.034, at=(-0.64, -1.91, 0.40), rot=(0, 0,  22))",
        "box(0.42, 0.04, 0.034, at=( 0.64, -1.91, 0.40), rot=(0, 0, -22))",
        "box(0.038, 0.04, 0.19, at=(-0.83, -1.83, 0.30), rot=(0, -18, 22))",
        "box(0.038, 0.04, 0.19, at=( 0.83, -1.83, 0.30), rot=(0,  18, -22))",
        "cyl(0.045, 0.04, segs=12, axis=y, at=(-0.50, 2.11, 0.30))",
        "cyl(0.045, 0.04, segs=12, axis=y, at=( 0.50, 2.11, 0.30))",
    ] + light_extra

    return f"""# ============================================================================
# gameRblx Watch Car V2.3 — Stage-1 Base Model: {spec['title']}
# {spec['klass']} | Built with Sculta 0.4.7 (watertight multi-part PBR CAD)
# Coordinate convention: -Y = Front (Nose), +Y = Rear (Tail), +Z = Up, +X = Right
# ============================================================================

smooth(38)

def hull_ring(wb, wl, wm, wt, zb, zl, zm, zf, zh, zc) = [
  ( 0.0,       -zc),
  ( wt * 0.28, -(zc * 0.55 + zh * 0.45)),
  ( wt * 0.46, -zh),
  ( wt * 0.78, -zf),
  ( wt * 0.96, -(zf - 0.03)),
  ( wm,        -zm),
  ( wl,        -zl),
  ( wb,        -zb),
  ( 0.0,       -zb),
  (-wb,        -zb),
  (-wl,        -zl),
  (-wm,        -zm),
  (-wt * 0.96, -(zf - 0.03)),
  (-wt * 0.78, -zf),
  (-wt * 0.46, -zh),
  (-wt * 0.28, -(zc * 0.55 + zh * 0.45))
]

# 1. Sculpted Hypercar Body Shell with Sharp V-Beak Nose & Unbroken High Fender Arches
_raw_hull = loft([
  (-2.12, hull_ring(0.22, 0.28, 0.34, 0.26, 0.20, 0.25, 0.33, 0.38, 0.37, 0.39)),
  (-1.90, hull_ring(0.70, 0.84, 0.93, 0.80, 0.19, 0.29, 0.45, 0.61, 0.47, 0.48)),
  (-1.58, hull_ring(0.90, 1.02, 1.12, 1.00, 0.18, 0.36, 0.59, 0.87, 0.58, 0.56)),
  (-1.24, hull_ring(0.92, 1.04, 1.15, 1.03, 0.17, 0.38, 0.64, 0.98, 0.64, 0.61)),
  (-0.84, hull_ring(0.86, 0.96, 1.06, 0.95, 0.17, 0.35, 0.58, 0.86, 0.69, 0.67)),
  (-0.20, hull_ring(0.84, 0.90, 0.98, 0.90, 0.17, 0.33, 0.54, 0.79, 0.72, 0.71)),
  ( 0.44, hull_ring(0.89, 1.00, 1.09, 0.98, 0.17, 0.37, 0.62, 0.90, 0.79, 0.77)),
  ( 0.96, hull_ring(0.95, 1.08, 1.18, 1.06, 0.19, 0.43, 0.70, 1.04, 0.87, 0.84)),
  ( 1.38, hull_ring(0.93, 1.06, 1.16, 1.04, 0.21, 0.45, 0.70, 1.02, 0.86, 0.83)),
  ( 1.76, hull_ring(0.83, 0.95, 1.04, 0.94, 0.25, 0.45, 0.65, 0.88, 0.81, 0.79)),
  ( 1.98, hull_ring(0.70, 0.80, 0.88, 0.80, 0.29, 0.44, 0.59, 0.74, 0.72, 0.71))
], segs=16) | rot(-90, 0, 0) | subsurf(levels={hull_subsurf}) {hull_shading}

# CSG-carve wheel wells, twin trapezoidal front air ducts, center chin & side boomerang scoops
_arch_f = cyl(0.432, 0.50, segs=32, axis=x)
_arch_r = cyl(0.452, 0.52, segs=32, axis=x)
_front_pocket_L = box(0.48, 0.42, 0.23, at=(-0.62, -1.90, 0.29), rot=(0, 0,  22))
_front_pocket_R = box(0.48, 0.42, 0.23, at=( 0.62, -1.90, 0.29), rot=(0, 0, -22))
_center_mouth   = box(0.68, 0.36, 0.18, at=( 0.00, -2.02, 0.23))
_side_pocket_L  = box(0.28, 0.52, 0.44, at=(-1.00,  0.46, 0.54), rot=(-18, 0, -14))
_side_pocket_R  = box(0.28, 0.52, 0.44, at=( 1.00,  0.46, 0.54), rot=(-18, 0,  14))

_hull_carved = _raw_hull
  | cut(_arch_f, at=[(-0.97, -1.24, 0.40), (0.97, -1.24, 0.40)])
  | cut(_arch_r, at=[(-0.99,  1.20, 0.42), (0.99,  1.20, 0.42)])
  | cut(_front_pocket_L) | cut(_front_pocket_R) | cut(_center_mouth)
  | cut(_side_pocket_L)  | cut(_side_pocket_R)

# 2. Supercar Cabin Roof, A-Pillars, C-Pillars, Splitter Fangs, Side Fairings & Mirrors
_roof_cap = loft([
  (-0.20, [(-0.46, -1.14), ( 0.0, -1.19), ( 0.46, -1.14), ( 0.51, -1.07), ( 0.0, -1.11), (-0.51, -1.07)]),
  ( 0.26, [(-0.52, -1.22), ( 0.0, -1.27), ( 0.52, -1.22), ( 0.58, -1.13), ( 0.0, -1.17), (-0.58, -1.13)]),
  ( 0.84, [(-0.46, -1.15), ( 0.0, -1.19), ( 0.46, -1.15), ( 0.54, -1.04), ( 0.0, -1.08), (-0.54, -1.04)]),
  ( 1.50, [(-0.34, -0.94), ( 0.0, -0.96), ( 0.34, -0.94), ( 0.44, -0.82), ( 0.0, -0.84), (-0.44, -0.82)])
], segs=6) | rot(-90, 0, 0) | subsurf(levels=2)

_apillar_L = loft([
  (-0.88, [(-0.62, -0.71), (-0.53, -0.70), (-0.55, -0.63), (-0.64, -0.64)]),
  (-0.52, [(-0.58, -0.95), (-0.50, -0.95), (-0.52, -0.89), (-0.60, -0.89)]),
  (-0.18, [(-0.50, -1.14), (-0.42, -1.15), (-0.44, -1.08), (-0.52, -1.07)]),
  ( 0.02, [(-0.49, -1.18), (-0.40, -1.19), (-0.42, -1.12), (-0.51, -1.11)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)

_apillar_R = loft([
  (-0.88, [( 0.53, -0.70), ( 0.62, -0.71), ( 0.64, -0.64), ( 0.55, -0.63)]),
  (-0.52, [( 0.50, -0.95), ( 0.58, -0.95), ( 0.60, -0.89), ( 0.52, -0.89)]),
  (-0.18, [( 0.42, -1.15), ( 0.50, -1.14), ( 0.52, -1.07), ( 0.44, -1.08)]),
  ( 0.02, [( 0.40, -1.19), ( 0.49, -1.18), ( 0.51, -1.11), ( 0.42, -1.12)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)

_cpillar_L = loft([
  ( 0.42, [(-0.54, -1.18), (-0.40, -1.21), (-0.42, -1.10), (-0.58, -1.08)]),
  ( 0.94, [(-0.67, -1.03), (-0.46, -1.08), (-0.48, -0.93), (-0.73, -0.89)]),
  ( 1.56, [(-0.74, -0.87), (-0.50, -0.89), (-0.52, -0.77), (-0.80, -0.76)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)

_cpillar_R = loft([
  ( 0.42, [( 0.40, -1.21), ( 0.54, -1.18), ( 0.58, -1.08), ( 0.42, -1.10)]),
  ( 0.94, [( 0.46, -1.08), ( 0.67, -1.03), ( 0.73, -0.89), ( 0.48, -0.93)]),
  ( 1.56, [( 0.50, -0.89), ( 0.74, -0.87), ( 0.80, -0.76), ( 0.52, -0.77)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)

_fang_L = extrude2d([
  (-0.34, -2.07), (-0.90, -1.94), (-0.98, -1.66),
  (-0.88, -1.66), (-0.81, -1.85), (-0.39, -1.97)
], z0=0.145, z1=0.205) | bevel(all, 0.014)

_fang_R = extrude2d([
  ( 0.34, -2.07), ( 0.90, -1.94), ( 0.98, -1.66),
  ( 0.88, -1.66), ( 0.81, -1.85), ( 0.39, -1.97)
], z0=0.145, z1=0.205) | bevel(all, 0.014)

_scoop_L = loft([
  ( 0.16, [(-0.92, -0.75), (-0.98, -0.72), (-0.97, -0.65), (-0.90, -0.67)]),
  ( 0.56, [(-0.96, -0.86), (-1.07, -0.82), (-1.05, -0.73), (-0.94, -0.76)]),
  ( 0.88, [(-0.98, -0.92), (-1.08, -0.88), (-1.06, -0.78), (-0.96, -0.82)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)

_scoop_R = loft([
  ( 0.16, [( 0.98, -0.72), ( 0.92, -0.75), ( 0.90, -0.67), ( 0.97, -0.65)]),
  ( 0.56, [( 1.07, -0.82), ( 0.96, -0.86), ( 0.94, -0.76), ( 1.05, -0.73)]),
  ( 0.88, [( 1.08, -0.88), ( 0.98, -0.92), ( 0.96, -0.82), ( 1.06, -0.78)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)

_roof_scoop = loft([
  ( 0.36, [(-0.14, -1.29), ( 0.14, -1.29), ( 0.19, -1.20), (-0.19, -1.20)]),
  ( 0.84, [(-0.11, -1.25), ( 0.11, -1.25), ( 0.16, -1.14), (-0.16, -1.14)]),
  ( 1.38, [(-0.05, -1.04), ( 0.05, -1.04), ( 0.10, -0.92), (-0.10, -0.92)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)

_mirror_L = union([
  box(0.16, 0.05, 0.035, at=(-0.73, -0.46, 0.85), rot=(0, -14, 18)),
  box(0.19, 0.10, 0.068, at=(-0.85, -0.42, 0.88), rot=(0, -8, 16)) | bevel(all, 0.018)
])
_mirror_R = union([
  box(0.16, 0.05, 0.035, at=( 0.73, -0.46, 0.85), rot=(0,  14, -18)),
  box(0.19, 0.10, 0.068, at=( 0.85, -0.42, 0.88), rot=(0,  8, -16)) | bevel(all, 0.018)
])

body = union([
  {',\n  '.join(body_items)}
]) | mat("paint_primary", color={p_rgb}, metallic={spec['metallic']}, roughness={spec['roughness']})

# 3. Separate Tinted Glass Greenhouse
{canopy_block}

# 4. Recessed Dark Intakes, Hood Vents, Slatted Side Louvers & Rear Diffuser
_hood_vent_center = extrude2d([
  ( 0.00, -1.48), ( 0.27, -0.96), ( 0.21, -0.84),
  (-0.21, -0.84), (-0.27, -0.96)
], z0=0.0, z1=0.028) | rot(10, 0, 0) | move(0, 0, 0.82)

aero_dark = union([
  {',\n  '.join(dark_items)}
]) | mat("carbon_trim", color=(0.07, 0.08, 0.10), metallic=0.35, roughness=0.38)

# 5. Secondary Metallic Trim (Swept Skirt Winglets, Chin Bar, Quad Exhausts & Signatures)
_skirt_fin_f = extrude2d([(-0.78, 0.16), (-0.54, 0.16), (-0.70, 0.42), (-0.78, 0.36)], z0=-0.024, z1=0.024) | rot(90, 0, 90) | bevel(all, 0.006)
_skirt_fin_r = extrude2d([( 0.48, 0.16), ( 0.74, 0.16), ( 0.74, 0.42), ( 0.64, 0.42)], z0=-0.024, z1=0.024) | rot(90, 0, 90) | bevel(all, 0.006)

trim_secondary = union([
  {',\n  '.join(trim_items)}
]) | mat("paint_secondary", color={s_rgb}, metallic=0.82, roughness=0.20)

# 6. Sculpted M-Arched Rear Wing + Endplates
{build_wing_code(spec, wing_style)}

# 7. Swept Cat-Eye Predator LED Headlights & Elemental Accent Glow
_hl_L = loft([
  (-1.89, [(-0.38, -0.53), (-0.50, -0.57), (-0.50, -0.51), (-0.38, -0.48)]),
  (-1.62, [(-0.60, -0.73), (-0.75, -0.77), (-0.75, -0.71), (-0.60, -0.67)]),
  (-1.36, [(-0.79, -0.86), (-0.87, -0.87), (-0.87, -0.81), (-0.79, -0.80)])
], segs=4) | rot(-90, 0, 0)

_hl_R = loft([
  (-1.89, [( 0.50, -0.57), ( 0.38, -0.53), ( 0.38, -0.48), ( 0.50, -0.51)]),
  (-1.62, [( 0.75, -0.77), ( 0.60, -0.73), ( 0.60, -0.67), ( 0.75, -0.71)]),
  (-1.36, [( 0.87, -0.87), ( 0.79, -0.86), ( 0.79, -0.80), ( 0.87, -0.81)])
], segs=4) | rot(-90, 0, 0)

lights = union([
  {',\n  '.join(light_items)}
]) | mat("led_accent", color={a_rgb}, emissive={a_rgb}, emissive_strength=4.2)

taillight = union([
  box(0.56, 0.06, 0.065, at=(-0.56, 1.98, 0.66), rot=(0, 0, -8)) | bevel(all, 0.012),
  box(0.56, 0.06, 0.065, at=( 0.56, 1.98, 0.66), rot=(0, 0,  8)) | bevel(all, 0.012)
]) | mat("led_tail", color=(1.0, 0.14, 0.10), emissive=(1.0, 0.12, 0.08), emissive_strength=3.2)

# 8. Big Deep-Dish Forged Hypercar Wheels (R=0.40 Front, R=0.42 Rear)
_tire_f = cyl(0.40, 0.29, segs=32, axis=x)
  | bevel(all, 0.034)
  | cut(cyl(0.29, 0.36, segs=28, axis=x))
  | mat("tire_rubber", color=(0.05, 0.055, 0.065), metallic=0.05, roughness=0.80)

_tire_r = cyl(0.42, 0.32, segs=32, axis=x)
  | bevel(all, 0.036)
  | cut(cyl(0.305, 0.38, segs=28, axis=x))
  | mat("tire_rubber", color=(0.05, 0.055, 0.065), metallic=0.05, roughness=0.80)
{wheel_code(spec)}
tires_f = inst(_tire_f, at=[(-0.89, -1.24, 0.40), (0.89, -1.24, 0.40)])
tires_r = inst(_tire_r, at=[(-0.91,  1.20, 0.42), (0.91,  1.20, 0.42)])
rims_f  = inst(_rim_f,  at=[(-0.89, -1.24, 0.40), (0.89, -1.24, 0.40)])
rims_r  = inst(_rim_r,  at=[(-0.91,  1.20, 0.42), (0.91,  1.20, 0.42)])
glow_f  = inst(_glow_f, at=[(-0.89, -1.24, 0.40), (0.89, -1.24, 0.40)])
glow_r  = inst(_glow_r, at=[(-0.91,  1.20, 0.42), (0.91,  1.20, 0.42)])
"""


def compose_showcase_sheet(rendered_entries):
    """Compose all 13 Stage-1 Watch Cars cleanly into a structured 4-Class Studio Showcase Sheet."""
    # Row 1: Class 1 Starter (4)
    # Row 2: Class 2 Advanced (4)
    # Row 3: Class 3 Eclipse (2) + Class 4 Cosmic (3) -> 5 cards centered cleanly on bottom row, OR 4+4+5 grid!
    row_groups = [
        rendered_entries[0:4],   # 4 Starters
        rendered_entries[4:8],   # 4 Advanced (incl. Metal B!)
        rendered_entries[8:13],  # 2 Eclipse + 3 Cosmic = 5
    ]

    pad = 22
    header_h = 112
    footer_h = 44
    sheet_w = 2560
    row_h_4 = 460
    row_h_5 = 385
    sheet_h = header_h + pad + row_h_4 + pad + row_h_4 + pad + row_h_5 + pad + footer_h

    canvas = Image.new("RGB", (sheet_w, sheet_h), (12, 18, 28))
    draw = ImageDraw.Draw(canvas)

    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    font_card = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    font_card_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    font_foot = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)

    draw.rectangle([0, 0, sheet_w, header_h], fill=(8, 13, 22))
    draw.line([0, header_h - 2, sheet_w, header_h - 2], fill=(56, 198, 245), width=3)
    draw.text((pad, 18), "gameRblx — All 13 Selected Watch Cars (Stage-1 3D Models via Sculta V2)", fill=(242, 247, 255), font=font_title)
    draw.text(
        (pad, 68),
        "Chiseled Multi-Panel Sculta CAD (.sculta → .glb) · Painted Roof & A/C Pillars · Carved Intakes · Forged Turbine Wheels · PBR Studio Renders",
        fill=(148, 178, 210),
        font=font_sub,
    )

    cur_y = header_h + pad
    for r_idx, group in enumerate(row_groups):
        n = len(group)
        cell_h = row_h_5 if n == 5 else row_h_4
        cell_w = (sheet_w - (n + 1) * pad) // n
        c_font = font_card_sm if n == 5 else font_card

        for c_idx, (spec, png_path) in enumerate(group):
            x0 = pad + c_idx * (cell_w + pad)
            y0 = cur_y
            x1 = x0 + cell_w
            y1 = y0 + cell_h

            draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(18, 27, 41), outline=(56, 76, 106), width=2)

            im = Image.open(png_path).convert("RGB")
            img_h = cell_h - 76
            img_w = cell_w - 8
            # Scale to fill card cleanly (cover-crop)
            src_ratio = im.width / im.height
            dst_ratio = img_w / img_h
            if src_ratio > dst_ratio:
                new_h = img_h
                new_w = int(new_h * src_ratio)
                resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
                left = (new_w - img_w) // 2
                cropped = resized.crop((left, 0, left + img_w, img_h))
            else:
                new_w = img_w
                new_h = int(new_w / src_ratio)
                resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
                top = (new_h - img_h) // 2
                cropped = resized.crop((0, top, img_w, top + img_h))

            canvas.paste(cropped, (x0 + 4, y0 + 4))

            # Bottom nameplate bar
            bar_y0 = y1 - 72
            draw.rounded_rectangle([x0 + 2, bar_y0, x1 - 2, y1 - 2], radius=12, fill=(13, 20, 32))
            draw.rectangle([x0 + 2, bar_y0, x1 - 2, bar_y0 + 14], fill=(13, 20, 32))
            draw.line([x0 + 2, bar_y0, x1 - 2, bar_y0], fill=spec["badge_rgb"], width=3)

            badge_txt = spec["klass"]
            bb = draw.textbbox((0, 0), badge_txt, font=font_badge)
            bw = bb[2] - bb[0] + 16
            draw.rounded_rectangle([x0 + 12, bar_y0 + 8, x0 + 12 + bw, bar_y0 + 30], radius=9, fill=spec["badge_rgb"])
            draw.text((x0 + 20, bar_y0 + 10), badge_txt, fill=(255, 255, 255), font=font_badge)

            draw.text((x0 + 14, bar_y0 + 39), spec["title"], fill=(242, 248, 255), font=c_font)

        cur_y += cell_h + pad

    draw.text(
        (pad, sheet_h - 32),
        "3D CAD: Sculta 0.4.7 (Strict Watertight Manifold WT=ok NM=0) · PBR Studio Photography of Exact assets/3d/cars/*.glb (Roblox Studio Ready)",
        fill=(124, 150, 182),
        font=font_foot,
    )
    canvas.save(SHEET_PATH, quality=95)
    print(f"Saved unified 13-car PBR studio showcase sheet -> {SHEET_PATH}")


def clean_stale_files():
    valid_ids = {s["id"] for s in STAGE1_CARS}
    for folder, suffix in ((SCULTA_DIR, ".sculta"), (GLB_DIR, ".glb")):
        for path in glob.glob(os.path.join(folder, f"*{suffix}")):
            stem = os.path.basename(path)[: -len(suffix)]
            if stem not in valid_ids:
                os.remove(path)
    for path in glob.glob(os.path.join(RENDER_DIR, "*.png")):
        base = os.path.basename(path)
        if not any(base.startswith(vid + "_") for vid in valid_ids):
            os.remove(path)


def main():
    sculta_only = "--sculta-only" in sys.argv
    compose_only = "--compose-only" in sys.argv
    if compose_only:
        rendered_entries = [(spec, os.path.join(RENDER_DIR, f"{spec['id']}_studio.png")) for spec in STAGE1_CARS]
        compose_showcase_sheet(rendered_entries)
        return

    clean_stale_files()

    hero_quad_ids = {"01_fire_phoenix_aero", "06_metal_chrome_valkyrie", "09_shadow_spectral_wraith", "12_chrono_hourglass_hyper"}
    render_jobs = []
    rendered_entries = []

    for spec in STAGE1_CARS:
        cid = spec["id"]
        sculta_path = os.path.join(SCULTA_DIR, f"{cid}.sculta")
        glb_path = os.path.join(GLB_DIR, f"{cid}.glb")
        studio_png = os.path.join(RENDER_DIR, f"{cid}_studio.png")

        with open(sculta_path, "w", encoding="utf-8") as f:
            f.write(build_sculta_source(spec))

        cmd = [SCULTA_BIN, "eval", "--scene", "--strict", "--out", glb_path, sculta_path]
        if cid in hero_quad_ids:
            quad_path = os.path.join(RENDER_DIR, f"{cid}_quad.png")
            cmd += ["--render", quad_path, "--view", "quad", "--size", "1024"]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"FAILED Sculta {cid}:\n{res.stdout}\n{res.stderr}", file=sys.stderr)
            sys.exit(1)
        first_line = res.stdout.splitlines()[0] if res.stdout else "OK"
        print(f"[SCULTA OK] {cid}: {first_line}")

        render_jobs.append(dict(
            glb=glb_path,
            png=studio_png,
            accent=list(spec["accent"]),
            res_x=640,
            res_y=440,
            samples=22,
            faceted=spec["faceted"],
        ))
        rendered_entries.append((spec, studio_png))

    if sculta_only:
        print("All 13 Sculta .sculta -> .glb builds succeeded (--sculta-only).")
        return

    jobs_path = "/tmp/sculta_pbr_jobs.json"
    with open(jobs_path, "w", encoding="utf-8") as f:
        json.dump(render_jobs, f, indent=2)

    print(f"Launching Cycles PBR Studio batch render for all {len(render_jobs)} Sculta .glb cars...")
    bres = subprocess.run(
        ["blender", "--background", "--python-exit-code", "1", "--python", STUDIO_SCRIPT, "--", "--batch", jobs_path],
        capture_output=True,
        text=True,
    )
    if bres.returncode != 0:
        print("FAILED Blender PBR render:", bres.stdout[-2000:], bres.stderr[-2000:], file=sys.stderr)
        sys.exit(1)

    compose_showcase_sheet(rendered_entries)


if __name__ == "__main__":
    main()
