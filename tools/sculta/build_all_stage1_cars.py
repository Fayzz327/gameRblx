#!/usr/bin/env python3
"""
Sculta 3D generator for gameRblx — 12 User-Selected Stage-1 Watch Cars.

Emits clean, standalone .sculta recipes in assets/sculta/cars/, runs `sculta eval --scene --strict`
to export Roblox-ready .glb meshes in assets/3d/cars/ and studio isometric PNGs in
docs/renders/sculta_cars/, then composes a unified labeled 4x3 showcase sheet at
docs/renders/sculta_cars_stage1_sheet.png.
"""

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

os.makedirs(SCULTA_DIR, exist_ok=True)
os.makedirs(GLB_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)


STAGE1_CARS = [
    # Class 1: Starter (4)
    dict(
        id="01_fire_phoenix_aero",
        title="Fire C — Phoenix Aero",
        klass="Class 1 · Starter",
        badge_rgb=(220, 62, 42),
        primary=(0.76, 0.10, 0.08),
        secondary=(0.86, 0.62, 0.18),
        accent=(1.00, 0.52, 0.10),
        metallic=0.72,
        roughness=0.22,
        faceted=False,
        canopy=(0.07, 0.09, 0.13),
        canopy_emissive=None,
        signature="phoenix_aero",
    ),
    dict(
        id="02_water_abyssal_manta",
        title="Water D — Abyssal Manta",
        klass="Class 1 · Starter",
        badge_rgb=(18, 138, 186),
        primary=(0.07, 0.22, 0.48),
        secondary=(0.08, 0.42, 0.64),
        accent=(0.14, 0.90, 1.00),
        metallic=0.78,
        roughness=0.18,
        faceted=False,
        canopy=(0.04, 0.12, 0.20),
        canopy_emissive=None,
        signature="abyssal_manta",
    ),
    dict(
        id="03_wind_zephyr_falcon",
        title="Wind A — Zephyr Falcon",
        klass="Class 1 · Starter",
        badge_rgb=(22, 168, 128),
        primary=(0.88, 0.92, 0.93),
        secondary=(0.10, 0.58, 0.48),
        accent=(0.18, 0.96, 0.72),
        metallic=0.36,
        roughness=0.18,
        faceted=False,
        canopy=(0.06, 0.12, 0.14),
        canopy_emissive=None,
        signature="zephyr_falcon",
    ),
    dict(
        id="04_earth_crystal_geode",
        title="Earth E — Crystal Geode",
        klass="Class 1 · Starter",
        badge_rgb=(186, 128, 36),
        primary=(0.20, 0.22, 0.26),
        secondary=(0.56, 0.40, 0.20),
        accent=(1.00, 0.68, 0.12),
        metallic=0.58,
        roughness=0.34,
        faceted=True,
        canopy=(0.12, 0.10, 0.08),
        canopy_emissive=None,
        signature="crystal_geode",
    ),
    # Class 2: Advanced (3 selected)
    dict(
        id="05_lightning_voltspike",
        title="Lightning A — Voltspike",
        klass="Class 2 · Advanced",
        badge_rgb=(218, 168, 18),
        primary=(0.10, 0.18, 0.46),
        secondary=(0.18, 0.30, 0.62),
        accent=(1.00, 0.88, 0.12),
        metallic=0.76,
        roughness=0.20,
        faceted=False,
        canopy=(0.05, 0.08, 0.16),
        canopy_emissive=None,
        signature="voltspike",
    ),
    dict(
        id="06_nature_thornrunner",
        title="Nature A — Thornrunner",
        klass="Class 2 · Advanced",
        badge_rgb=(36, 156, 76),
        primary=(0.12, 0.46, 0.20),
        secondary=(0.56, 0.40, 0.20),
        accent=(0.24, 0.98, 0.50),
        metallic=0.55,
        roughness=0.25,
        faceted=False,
        canopy=(0.05, 0.12, 0.08),
        canopy_emissive=None,
        signature="thornrunner",
    ),
    dict(
        id="07_toxic_viper_striker",
        title="Toxic B — Viper Striker",
        klass="Class 2 · Advanced",
        badge_rgb=(112, 182, 24),
        primary=(0.10, 0.28, 0.14),
        secondary=(0.11, 0.13, 0.14),
        accent=(0.52, 1.00, 0.12),
        metallic=0.66,
        roughness=0.22,
        faceted=False,
        canopy=(0.05, 0.10, 0.06),
        canopy_emissive=None,
        signature="viper_striker",
    ),
    # Class 3: Eclipse (2)
    dict(
        id="08_shadow_spectral_wraith",
        title="Shadow F — Spectral Wraith",
        klass="Class 3 · Eclipse",
        badge_rgb=(78, 86, 96),
        primary=(0.075, 0.08, 0.095),
        secondary=(0.24, 0.26, 0.30),
        accent=(0.82, 0.88, 0.92),
        metallic=0.38,
        roughness=0.44,
        faceted=False,
        canopy=(0.04, 0.045, 0.055),
        canopy_emissive=None,
        signature="spectral_wraith",
    ),
    dict(
        id="09_light_photon_drifter",
        title="Light F — Photon Drifter",
        klass="Class 3 · Eclipse",
        badge_rgb=(204, 158, 48),
        primary=(0.92, 0.93, 0.95),
        secondary=(0.82, 0.66, 0.28),
        accent=(1.00, 0.88, 0.44),
        metallic=0.44,
        roughness=0.14,
        faceted=False,
        canopy=(0.07, 0.08, 0.10),
        canopy_emissive=None,
        signature="photon_drifter",
    ),
    # Class 4: Cosmic (3)
    dict(
        id="10_gravity_nebula_vortex",
        title="Gravity F — Nebula Vortex",
        klass="Class 4 · Cosmic",
        badge_rgb=(146, 56, 206),
        primary=(0.20, 0.14, 0.50),
        secondary=(0.62, 0.18, 0.64),
        accent=(0.90, 0.34, 1.00),
        metallic=0.80,
        roughness=0.17,
        faceted=False,
        canopy=(0.09, 0.06, 0.18),
        canopy_emissive=None,
        signature="nebula_vortex",
    ),
    dict(
        id="11_chrono_hourglass_hyper",
        title="Chrono B — Hourglass Hyper",
        klass="Class 4 · Cosmic",
        badge_rgb=(176, 134, 52),
        primary=(0.74, 0.58, 0.32),
        secondary=(0.10, 0.36, 0.44),
        accent=(0.16, 0.94, 0.98),
        metallic=0.84,
        roughness=0.22,
        faceted=False,
        canopy=(0.14, 0.66, 0.74),
        canopy_emissive=(0.12, 0.72, 0.80),
        signature="hourglass_hyper",
    ),
    dict(
        id="12_void_tesseract_warp",
        title="Void E — Tesseract Warp",
        klass="Class 4 · Cosmic",
        badge_rgb=(28, 128, 148),
        primary=(0.09, 0.20, 0.26),
        secondary=(0.78, 0.62, 0.28),
        accent=(0.24, 0.94, 0.98),
        metallic=0.78,
        roughness=0.20,
        faceted=True,
        canopy=(0.05, 0.10, 0.14),
        canopy_emissive=None,
        signature="tesseract_warp",
    ),
]


def fmt_rgb(rgb):
    return f"({rgb[0]:.3f}, {rgb[1]:.3f}, {rgb[2]:.3f})"


def signature_snippets(sig):
    """Return (extra_trim, extra_dark, extra_lights, extra_primary, wing_variant, dome_mode)."""
    extra_trim = []
    extra_dark = []
    extra_lights = []
    extra_primary = []
    wing_variant = "standard"
    dome_mode = False

    if sig == "phoenix_aero":
        extra_trim.append(
            """extrude2d([
    ( 0.00, -0.34), ( 0.34,  0.04),
    ( 0.24,  0.14), ( 0.00, -0.14),
    (-0.24,  0.14), (-0.34,  0.04)
  ], z0=0.0, z1=0.042) | rot(11, 0, 0) | move(0, -1.24, 0.575)"""
        )
        extra_lights.extend([
            "box(0.032, 0.28, 0.045, at=(-0.84, 1.88, 1.03), rot=(18, -10, 8))",
            "box(0.032, 0.28, 0.045, at=( 0.84, 1.88, 1.03), rot=(18,  10, -8))",
        ])

    elif sig == "abyssal_manta":
        wing_variant = "manta"
        extra_primary.extend([
            "box(0.08, 0.94, 0.17, at=(-0.74, 1.32, 0.84), rot=(-16, 0, 11)) | bevel(all, 0.02)",
            "box(0.08, 0.94, 0.17, at=( 0.74, 1.32, 0.84), rot=(-16, 0, -11)) | bevel(all, 0.02)",
        ])
        extra_lights.extend([
            "box(0.035, 0.88, 0.038, at=(-0.77, 1.32, 0.91), rot=(-16, 0, 11))",
            "box(0.035, 0.88, 0.038, at=( 0.77, 1.32, 0.91), rot=(-16, 0, -11))",
        ])

    elif sig == "zephyr_falcon":
        wing_variant = "glider"
        extra_trim.extend([
            # Clean aerodynamic roof scoop + twin hood wind stripes
            "box(0.28, 0.44, 0.13, at=(0, 0.12, 1.09), rot=(6, 0, 0)) | bevel(all, 0.025)",
            "box(0.09, 0.92, 0.035, at=(-0.18, -1.30, 0.56), rot=(13, 0, 0)) | bevel(all, 0.008)",
            "box(0.09, 0.92, 0.035, at=( 0.18, -1.30, 0.56), rot=(13, 0, 0)) | bevel(all, 0.008)",
        ])
        extra_lights.append(
            "box(0.18, 0.04, 0.06, at=(0, -0.10, 1.09))"
        )

    elif sig == "crystal_geode":
        # Restrained Stage-1 twin amber crystal shards tucked neatly on each rear haunch
        extra_lights.extend([
            "cone(0.075, 0.01, 0.32, segs=5, at=(-0.86, 1.24, 0.86), rot=(32, -22, 0))",
            "cone(0.075, 0.01, 0.32, segs=5, at=( 0.86, 1.24, 0.86), rot=(32,  22, 0))",
            "cone(0.055, 0.01, 0.24, segs=5, at=(-0.89, 1.48, 0.81), rot=(38, -28, 0))",
            "cone(0.055, 0.01, 0.24, segs=5, at=( 0.89, 1.48, 0.81), rot=(38,  28, 0))",
        ])
        extra_trim.append(
            "box(0.40, 0.56, 0.04, at=(0, -1.32, 0.56), rot=(13, 0, 0)) | bevel(all, 0.01)"
        )

    elif sig == "voltspike":
        # Sharp electric hood core + compact lightning rear micro-fins
        extra_lights.extend([
            """extrude2d([
    ( 0.06, -0.34), (-0.14,  0.02), ( 0.02,  0.02),
    (-0.08,  0.34), ( 0.16, -0.04), ( 0.00, -0.04)
  ], z0=0.0, z1=0.045) | rot(12, 0, 0) | move(0, -1.26, 0.57)""",
            "cone(0.052, 0.008, 0.34, segs=4, at=(-0.84, 1.76, 1.02), rot=(32, -16, 0))",
            "cone(0.052, 0.008, 0.34, segs=4, at=( 0.84, 1.76, 1.02), rot=(32,  16, 0))",
        ])

    elif sig == "thornrunner":
        # Bronze organic nose crest + luminous circular Watch-core side medallions
        extra_trim.append(
            """extrude2d([
    ( 0.00, -0.36), ( 0.30,  0.14),
    ( 0.00,  0.02), (-0.30,  0.14)
  ], z0=0.0, z1=0.042) | rot(13, 0, 0) | move(0, -1.34, 0.555)"""
        )
        extra_lights.extend([
            "cyl(0.115, 0.055, segs=20, axis=x, at=(-0.92, 0.24, 0.46))",
            "cyl(0.115, 0.055, segs=20, axis=x, at=( 0.92, 0.24, 0.46))",
        ])

    elif sig == "viper_striker":
        # Matte carbon hood inlay + twin glowing acid-lime viper fangs inside front mouth
        extra_dark.append(
            "box(0.58, 0.86, 0.048, at=(0, -1.24, 0.585), rot=(12, 0, 0)) | bevel(all, 0.01)"
        )
        extra_lights.extend([
            "cone(0.042, 0.008, 0.17, segs=4, at=(-0.22, -2.14, 0.26), rot=(155, 0, 0))",
            "cone(0.042, 0.008, 0.17, segs=4, at=( 0.22, -2.14, 0.26), rot=(155, 0, 0))",
            "box(0.034, 0.84, 0.045, at=(-0.29, -1.24, 0.595), rot=(12, 0, 0))",
            "box(0.034, 0.84, 0.045, at=( 0.29, -1.24, 0.595), rot=(12, 0, 0))",
        ])

    elif sig == "spectral_wraith":
        wing_variant = "stealth"
        # Razor-clean matte black silhouette with glowing ash-gray pinstripes
        extra_lights.extend([
            "box(0.032, 1.48, 0.028, at=(-0.90, -0.02, 0.21))",
            "box(0.032, 1.48, 0.028, at=( 0.90, -0.02, 0.21))",
            "box(0.032, 0.82, 0.042, at=(-0.38, -1.24, 0.595), rot=(12, 0, -6))",
            "box(0.032, 0.82, 0.042, at=( 0.38, -1.24, 0.595), rot=(12, 0,  6))",
        ])

    elif sig == "photon_drifter":
        # Pristine pearl-white & gold hypercar with carbon hood inlay + radiant prism bar
        extra_dark.append(
            "box(0.48, 0.78, 0.048, at=(0, -1.22, 0.590), rot=(12, 0, 0)) | bevel(all, 0.01)"
        )
        extra_lights.extend([
            "box(0.50, 0.10, 0.048, at=(0, -1.62, 0.515), rot=(16, 0, 0)) | bevel(all, 0.008)",
            "box(0.040, 0.76, 0.045, at=(0, -1.20, 0.610), rot=(12, 0, 0))",
        ])

    elif sig == "nebula_vortex":
        wing_variant = "halo"
        # Twin glowing circular gravity-vortex rings recessed into rear haunches
        extra_lights.extend([
            "pipe(0.165, 0.115, 0.055) | rot(0, 90, 0) | move(-0.94, 0.34, 0.47)",
            "pipe(0.165, 0.115, 0.055) | rot(0, 90, 0) | move( 0.94, 0.34, 0.47)",
            "box(0.045, 0.74, 0.048, at=(0, -1.24, 0.595), rot=(12, 0, 0))",
        ])

    elif sig == "hourglass_hyper":
        dome_mode = True
        # Glowing cyan hourglass motif on hood + rear spine
        extra_lights.extend([
            """extrude2d([
    (-0.20, -0.26), ( 0.20, -0.26), ( 0.05,  0.00),
    ( 0.20,  0.26), (-0.20,  0.26), (-0.05,  0.00)
  ], z0=0.0, z1=0.048) | rot(12, 0, 0) | move(0, -1.24, 0.585)""",
            "box(0.18, 0.46, 0.055, at=(0, 1.48, 0.74), rot=(-14, 0, 0)) | bevel(all, 0.01)",
        ])

    elif sig == "tesseract_warp":
        # Crisp golden center hood crease + dimensional cyan geometric edge lines
        extra_trim.append(
            "box(0.055, 0.96, 0.050, at=(0, -1.24, 0.595), rot=(12, 0, 0))"
        )
        extra_lights.extend([
            "box(0.035, 1.12, 0.035, at=(-0.86, -0.34, 0.68), rot=(0, 0, -5))",
            "box(0.035, 1.12, 0.035, at=( 0.86, -0.34, 0.68), rot=(0, 0,  5))",
            "box(0.46, 0.040, 0.048, at=(0, -1.56, 0.525), rot=(15, 0, 0))",
        ])

    return extra_trim, extra_dark, extra_lights, extra_primary, wing_variant, dome_mode


def build_sculta_source(spec):
    extra_trim, extra_dark, extra_lights, extra_primary, wing_variant, dome_mode = signature_snippets(spec["signature"])
    subsurf_lvl = 1 if spec["faceted"] else 2
    body_shading = "| flat()" if spec["faceted"] else ""
    canopy_top_offset = 0.05 if dome_mode else 0.0

    canopy_mat_extra = ""
    if spec["canopy_emissive"] is not None:
        canopy_mat_extra = f", emissive={fmt_rgb(spec['canopy_emissive'])}, emissive_strength=1.4"

    # Rear wing variants (all clean & restrained for Stage 1)
    if wing_variant == "stealth":
        spoiler_block = f"""spoiler = union([
  box(1.58, 0.22, 0.040, at=(0, 1.82, 0.89), rot=(6, 0, 0)) | bevel(all, 0.010),
  box(0.045, 0.44, 0.16, at=(-0.78, 1.78, 0.90), rot=(10, 0, 12)) | bevel(all, 0.010),
  box(0.045, 0.44, 0.16, at=( 0.78, 1.78, 0.90), rot=(10, 0, -12)) | bevel(all, 0.010)
]) | mat("paint_primary", color={fmt_rgb(spec['primary'])}, metallic={spec['metallic']}, roughness={spec['roughness']})"""
    elif wing_variant == "glider":
        spoiler_block = f"""spoiler = box(1.78, 0.24, 0.040, at=(0, 1.80, 0.94), rot=(6, 0, 0))
  | bevel(all, 0.010)
  | mat("paint_primary", color={fmt_rgb(spec['primary'])}, metallic={spec['metallic']}, roughness={spec['roughness']})"""
    elif wing_variant == "manta":
        spoiler_block = f"""spoiler = union([
  box(1.52, 0.24, 0.044, at=(0, 1.84, 0.88), rot=(10, 0, 0)) | bevel(all, 0.012),
  {','.join(chr(10) + '  ' + item for item in extra_primary)}
]) | mat("paint_primary", color={fmt_rgb(spec['primary'])}, metallic={spec['metallic']}, roughness={spec['roughness']})"""
    elif wing_variant == "halo":
        spoiler_block = f"""spoiler = union([
  box(1.66, 0.23, 0.044, at=(0, 1.80, 0.93), rot=(8, 0, 0)) | bevel(all, 0.012),
  box(0.54, 0.08, 0.036, at=(0, 1.84, 0.99), rot=(8, 0, 0)) | bevel(all, 0.008)
]) | mat("paint_primary", color={fmt_rgb(spec['primary'])}, metallic={spec['metallic']}, roughness={spec['roughness']})"""
    else:
        spoiler_block = f"""spoiler = box(1.64, 0.25, 0.046, at=(0, 1.80, 0.92), rot=(8, 0, 0))
  | bevel(all, 0.012)
  | mat("paint_primary", color={fmt_rgb(spec['primary'])}, metallic={spec['metallic']}, roughness={spec['roughness']})"""

    dark_items = [
        "_splitter_base",
        "box(0.84, 0.20, 0.14, at=(0, -2.14, 0.235)) | bevel(all, 0.02)",
        "box(0.12, 0.64, 0.20, at=(-0.91, 0.22, 0.45), rot=(0, 0, -8)) | bevel(all, 0.02)",
        "box(0.12, 0.64, 0.20, at=( 0.91, 0.22, 0.45), rot=(0, 0,  8)) | bevel(all, 0.02)",
        "box(1.42, 0.24, 0.17, at=(0, 1.94, 0.26)) | bevel(all, 0.02)",
        "box(0.05, 0.28, 0.15, at=(-0.42, 1.96, 0.24))",
        "box(0.05, 0.28, 0.15, at=( 0.00, 1.96, 0.24))",
        "box(0.05, 0.28, 0.15, at=( 0.42, 1.96, 0.24))",
        "box(0.05, 0.22, 0.26, at=(-0.44, 1.72, 0.80), rot=(16, 0, 0))",
        "box(0.05, 0.22, 0.26, at=( 0.44, 1.72, 0.80), rot=(16, 0, 0))",
        "box(0.15, 0.09, 0.055, at=(-0.74, -0.36, 0.76), rot=(0, -10,  16)) | bevel(all, 0.012)",
        "box(0.15, 0.09, 0.055, at=( 0.74, -0.36, 0.76), rot=(0,  10, -16)) | bevel(all, 0.012)",
    ] + extra_dark

    trim_items = [
        "_splitter_lip",
        "box(0.11, 1.54, 0.072, at=(-0.84, -0.02, 0.165)) | bevel(all, 0.015)",
        "box(0.11, 1.54, 0.072, at=( 0.84, -0.02, 0.165)) | bevel(all, 0.015)",
        "cyl(0.072, 0.20, segs=16, axis=y, at=(-0.44, 2.01, 0.27))",
        "cyl(0.072, 0.20, segs=16, axis=y, at=( 0.44, 2.01, 0.27))",
    ]
    if wing_variant != "stealth":
        endplate_x = 0.89 if wing_variant == "glider" else (0.76 if wing_variant == "manta" else 0.82)
        trim_items.extend([
            f"box(0.045, 0.34, 0.18, at=(-{endplate_x:.2f}, 1.82, 0.95), rot=(8, 0,  8)) | bevel(all, 0.01)",
            f"box(0.045, 0.34, 0.18, at=( {endplate_x:.2f}, 1.82, 0.95), rot=(8, 0, -8)) | bevel(all, 0.01)",
        ])
    trim_items += extra_trim

    light_items = [
        "_hl_L",
        "_hl_R",
        "box(0.24, 0.055, 0.038, at=(-0.56, -2.10, 0.25), rot=(0, 0,  28))",
        "box(0.24, 0.055, 0.038, at=( 0.56, -2.10, 0.25), rot=(0, 0, -28))",
        "box(0.05, 0.48, 0.042, at=(-0.95, 0.22, 0.45), rot=(-5, 0, -8))",
        "box(0.05, 0.48, 0.042, at=( 0.95, 0.22, 0.45), rot=(-5, 0,  8))",
        "cyl(0.050, 0.04, segs=14, axis=y, at=(-0.44, 2.11, 0.27))",
        "cyl(0.050, 0.04, segs=14, axis=y, at=( 0.44, 2.11, 0.27))",
    ] + extra_lights

    dark_str = ",\n  ".join(dark_items)
    trim_str = ",\n  ".join(trim_items)
    light_str = ",\n  ".join(light_items)

    return f"""# ============================================================================
# gameRblx Watch Car — Stage-1 Base Model: {spec['title']}
# {spec['klass']} | Built with Sculta (watertight multi-part PBR mesh)
# Coordinate convention: -Y = Front (Nose), +Y = Rear (Tail), +Z = Up, +X = Right
# ============================================================================

smooth(55)

def profile(wb, wm, wt, zb, zm, zf, zc) = [
  ( 0.0,       -zc),
  ( wt * 0.44, -(zc * 0.72 + zf * 0.28)),
  ( wt * 0.82, -(zf * 0.96 + zc * 0.04)),
  ( wt,        -(zf * 0.90)),
  ( wm,        -zm),
  ( wb,        -(zb + 0.05)),
  ( wb * 0.55, -zb),
  ( 0.0,       -zb),
  (-wb * 0.55, -zb),
  (-wb,        -(zb + 0.05)),
  (-wm,        -zm),
  (-wt,        -(zf * 0.90)),
  (-wt * 0.82, -(zf * 0.96 + zc * 0.04)),
  (-wt * 0.44, -(zc * 0.72 + zf * 0.28))
]

# 1. Sculpted Stage-1 Watch Car Coupe Body (enclosed muscular fender arches)
_raw_body = loft([
  (-2.26, profile(0.32, 0.42, 0.30, 0.19, 0.25, 0.30, 0.29)),
  (-2.00, profile(0.76, 0.88, 0.72, 0.18, 0.34, 0.48, 0.40)),
  (-1.62, profile(0.95, 1.07, 0.91, 0.17, 0.48, 0.75, 0.53)),
  (-1.26, profile(0.97, 1.10, 0.94, 0.17, 0.52, 0.84, 0.57)),
  (-0.84, profile(0.93, 1.03, 0.89, 0.16, 0.47, 0.75, 0.62)),
  (-0.20, profile(0.89, 0.97, 0.85, 0.16, 0.45, 0.70, 0.66)),
  ( 0.44, profile(0.93, 1.05, 0.91, 0.17, 0.50, 0.78, 0.70)),
  ( 0.96, profile(0.99, 1.13, 0.97, 0.18, 0.55, 0.87, 0.74)),
  ( 1.38, profile(0.97, 1.11, 0.95, 0.20, 0.55, 0.85, 0.73)),
  ( 1.78, profile(0.87, 0.98, 0.85, 0.23, 0.48, 0.72, 0.67)),
  ( 2.04, profile(0.71, 0.81, 0.71, 0.27, 0.43, 0.59, 0.58))
], segs=14) | rot(-90, 0, 0) | subsurf(levels={subsurf_lvl}) {body_shading}

_arch_cut = cyl(0.385, 0.44, segs=28, axis=x)
body = _raw_body
  | cut(_arch_cut, at=[(-0.95, -1.26, 0.34), (0.95, -1.26, 0.34), (-0.97, 1.20, 0.34), (0.97, 1.20, 0.34)])
  | mat("paint_primary", color={fmt_rgb(spec['primary'])}, metallic={spec['metallic']}, roughness={spec['roughness']})

# 2. Teardrop Glass Cockpit Canopy + Tapered Roof Spine
def canopy_ring(wb, wr, zb, zr) = [
  ( 0.0,       -zr),
  ( wr,        -(zr - 0.03)),
  ( wb,        -(zb + (zr - zb) * 0.58)),
  ( wb * 0.94, -zb),
  ( 0.0,       -(zb - 0.02)),
  (-wb * 0.94, -zb),
  (-wb,        -(zb + (zr - zb) * 0.58)),
  (-wr,        -(zr - 0.03))
]

canopy = loft([
  (-0.84, canopy_ring(0.50, 0.24, 0.58, 0.66)),
  (-0.42, canopy_ring(0.68, 0.46, 0.62, {0.94 + canopy_top_offset:.3f})),
  ( 0.08, canopy_ring(0.71, 0.52, 0.65, {1.07 + canopy_top_offset:.3f})),
  ( 0.62, canopy_ring(0.64, 0.44, 0.68, {1.00 + canopy_top_offset:.3f})),
  ( 1.15, canopy_ring(0.48, 0.28, 0.69, 0.86)),
  ( 1.56, canopy_ring(0.28, 0.14, 0.65, 0.72))
], segs=8) | rot(-90, 0, 0) | subsurf(levels=2)
  | mat("cockpit_glass", color={fmt_rgb(spec['canopy'])}, metallic=0.20, roughness=0.07{canopy_mat_extra})

roof_spine = loft([
  (-0.28, [(-0.08, -{0.95 + canopy_top_offset:.3f}), (0.08, -{0.95 + canopy_top_offset:.3f}), (0.11, -{0.88 + canopy_top_offset:.3f}), (-0.11, -{0.88 + canopy_top_offset:.3f})]),
  ( 0.08, [(-0.12, -{1.09 + canopy_top_offset:.3f}), (0.12, -{1.09 + canopy_top_offset:.3f}), (0.15, -{1.00 + canopy_top_offset:.3f}), (-0.15, -{1.00 + canopy_top_offset:.3f})]),
  ( 0.66, [(-0.10, -{1.03 + canopy_top_offset:.3f}), (0.10, -{1.03 + canopy_top_offset:.3f}), (0.13, -{0.94 + canopy_top_offset:.3f}), (-0.13, -{0.94 + canopy_top_offset:.3f})]),
  ( 1.24, [(-0.06, -0.85), (0.06, -0.85), (0.09, -0.78), (-0.09, -0.78)])
], segs=4) | rot(-90, 0, 0) | subsurf(levels=1)
  | mat("paint_secondary", color={fmt_rgb(spec['secondary'])}, metallic=0.80, roughness=0.22)

# 3. Contoured Front Splitter, Side Intakes, Diffuser & Secondary Trim
_splitter_base = extrude2d([
  (-0.42, -2.29), ( 0.42, -2.29),
  ( 0.84, -2.02), ( 0.88, -1.72),
  (-0.88, -1.72), (-0.84, -2.02)
], z0=0.145, z1=0.195) | bevel(all, 0.012)

_splitter_lip = extrude2d([
  (-0.40, -2.31), ( 0.40, -2.31),
  ( 0.83, -2.04), ( 0.79, -1.97),
  ( 0.37, -2.24), (-0.37, -2.24),
  (-0.79, -1.97), (-0.83, -2.04)
], z0=0.155, z1=0.20)

aero_dark = union([
  {dark_str}
]) | mat("carbon_trim", color=(0.09, 0.10, 0.12), metallic=0.30, roughness=0.42)

trim_secondary = union([
  {trim_str}
]) | mat("paint_secondary", color={fmt_rgb(spec['secondary'])}, metallic=0.80, roughness=0.22)

{spoiler_block}

# 4. Sweeping Predator LED Headlights & Elemental Accent Glow
_hl_L = loft([
  (-2.00, [(-0.38, -0.46), (-0.49, -0.48), (-0.49, -0.41), (-0.38, -0.40)]),
  (-1.80, [(-0.56, -0.61), (-0.70, -0.64), (-0.70, -0.56), (-0.56, -0.54)]),
  (-1.58, [(-0.74, -0.73), (-0.82, -0.74), (-0.82, -0.67), (-0.74, -0.66)])
], segs=4) | rot(-90, 0, 0)

_hl_R = loft([
  (-2.00, [( 0.49, -0.48), ( 0.38, -0.46), ( 0.38, -0.40), ( 0.49, -0.41)]),
  (-1.80, [( 0.70, -0.64), ( 0.56, -0.61), ( 0.56, -0.54), ( 0.70, -0.56)]),
  (-1.58, [( 0.82, -0.74), ( 0.74, -0.73), ( 0.74, -0.66), ( 0.82, -0.67)])
], segs=4) | rot(-90, 0, 0)

lights = union([
  {light_str}
]) | mat("led_accent", color={fmt_rgb(spec['accent'])}, emissive={fmt_rgb(spec['accent'])}, emissive_strength=3.2)

taillight = box(1.34, 0.06, 0.055, at=(0, 2.02, 0.54))
  | bevel(all, 0.012)
  | mat("led_tail", color=(1.0, 0.14, 0.10), emissive=(1.0, 0.12, 0.08), emissive_strength=2.8)

# 5. Four Tucked Multi-Part Wheels (Tire + 6-Spoke Alloy Rim + Luminous Rim Ring)
_tire_one = cyl(0.34, 0.25, segs=28, axis=x)
  | bevel(all, 0.03)
  | cut(cyl(0.215, 0.32, segs=24, axis=x))
  | mat("tire_rubber", color=(0.065, 0.07, 0.08), metallic=0.05, roughness=0.82)

_rim_one = union([
  cyl(0.215, 0.21, segs=24, axis=x) | cut(cyl(0.172, 0.26, segs=24, axis=x)),
  cyl(0.070, 0.25, segs=16, axis=x),
  box(0.20, 0.038, 0.39, rot=(0, 0, 0)),
  box(0.20, 0.038, 0.39, rot=(60, 0, 0)),
  box(0.20, 0.038, 0.39, rot=(120, 0, 0))
]) | mat("alloy_rim", color={fmt_rgb(spec['secondary'])}, metallic=0.85, roughness=0.22)

_glow_ring = pipe(0.235, 0.208, 0.255)
  | rot(0, 90, 0)
  | mat("led_accent", color={fmt_rgb(spec['accent'])}, emissive={fmt_rgb(spec['accent'])}, emissive_strength=3.2)

tires = inst(_tire_one, at=[(-0.87, -1.26, 0.34), (0.87, -1.26, 0.34), (-0.89, 1.20, 0.34), (0.89, 1.20, 0.34)])
rims = inst(_rim_one, at=[(-0.87, -1.26, 0.34), (0.87, -1.26, 0.34), (-0.89, 1.20, 0.34), (0.89, 1.20, 0.34)])
wheel_glow = inst(_glow_ring, at=[(-0.87, -1.26, 0.34), (0.87, -1.26, 0.34), (-0.89, 1.20, 0.34), (0.89, 1.20, 0.34)])
"""


def compose_showcase_sheet(rendered_entries):
    cols, rows = 4, 3
    cell_w, cell_h = 620, 480
    pad = 24
    header_h = 112
    footer_h = 44
    sheet_w = cols * cell_w + (cols + 1) * pad
    sheet_h = header_h + rows * cell_h + (rows + 1) * pad + footer_h

    canvas = Image.new("RGB", (sheet_w, sheet_h), (16, 22, 34))
    draw = ImageDraw.Draw(canvas)

    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    font_card = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 21)
    font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    font_foot = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)

    # Top title banner
    draw.rectangle([0, 0, sheet_w, header_h], fill=(11, 16, 26))
    draw.line([0, header_h - 2, sheet_w, header_h - 2], fill=(42, 178, 228), width=3)
    draw.text((pad, 20), "gameRblx — 12 Selected Watch Cars (Stage-1 3D Models via Sculta)", fill=(242, 247, 255), font=font_title)
    draw.text(
        (pad, 68),
        "Streamlined Stage-1 Base Silhouettes (Headroom Reserved for Evolutions & Rarity Part Upgrades) · Roblox-Ready PBR .GLB",
        fill=(148, 176, 208),
        font=font_sub,
    )

    for idx, (spec, png_path) in enumerate(rendered_entries):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * (cell_w + pad)
        y0 = header_h + pad + row * (cell_h + pad)
        x1 = x0 + cell_w
        y1 = y0 + cell_h

        # Crop out Sculta's top-left "ISO" watermark and center car cleanly
        im = Image.open(png_path).convert("RGB")
        bg_rgb = im.getpixel((im.width - 8, 8))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=bg_rgb, outline=(56, 74, 102), width=2)
        w, h = im.size
        # Car sits comfortably in central region; crop margin & top watermark cleanly
        crop = im.crop((int(w * 0.05), int(h * 0.14), int(w * 0.95), int(h * 0.86)))
        target_w = cell_w - 20
        target_h = cell_h - 94
        crop.thumbnail((target_w, target_h), Image.Resampling.LANCZOS)
        px = x0 + (cell_w - crop.width) // 2
        py = y0 + 10 + (target_h - crop.height) // 2
        canvas.paste(crop, (px, py))

        # Bottom dark nameplate strip inside card
        bar_y0 = y1 - 80
        draw.rounded_rectangle([x0 + 2, bar_y0, x1 - 2, y1 - 2], radius=14, fill=(19, 27, 42))
        draw.rectangle([x0 + 2, bar_y0, x1 - 2, bar_y0 + 16], fill=(19, 27, 42))
        draw.line([x0 + 2, bar_y0, x1 - 2, bar_y0], fill=spec["badge_rgb"], width=3)

        # Class badge pill
        badge_txt = spec["klass"]
        bb = draw.textbbox((0, 0), badge_txt, font=font_badge)
        bw = bb[2] - bb[0] + 18
        draw.rounded_rectangle([x0 + 14, bar_y0 + 10, x0 + 14 + bw, bar_y0 + 34], radius=10, fill=spec["badge_rgb"])
        draw.text((x0 + 23, bar_y0 + 13), badge_txt, fill=(255, 255, 255), font=font_badge)

        # Car display title
        draw.text((x0 + 16, bar_y0 + 44), spec["title"], fill=(240, 246, 255), font=font_card)

    # Footer note
    draw.text(
        (pad, sheet_h - 32),
        "Engine: Sculta 0.4.7 (Strict Watertight Manifold Mesh · WT=ok NM=0) · Exported to assets/3d/cars/*.glb & assets/sculta/cars/*.sculta",
        fill=(124, 148, 180),
        font=font_foot,
    )
    canvas.save(SHEET_PATH, quality=95)
    print(f"Saved unified 4x3 studio showcase sheet -> {SHEET_PATH}")


def main():
    rendered = []
    hero_quad_ids = {"01_fire_phoenix_aero", "08_shadow_spectral_wraith"}

    for spec in STAGE1_CARS:
        cid = spec["id"]
        sculta_path = os.path.join(SCULTA_DIR, f"{cid}.sculta")
        glb_path = os.path.join(GLB_DIR, f"{cid}.glb")
        iso_path = os.path.join(RENDER_DIR, f"{cid}_iso.png")

        with open(sculta_path, "w", encoding="utf-8") as f:
            f.write(build_sculta_source(spec))

        cmd = [
            SCULTA_BIN, "eval", "--scene", "--strict",
            "--out", glb_path,
            "--render", iso_path,
            "--view", "iso",
            "--size", "768",
            sculta_path,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"FAILED {cid}:\n{res.stdout}\n{res.stderr}", file=sys.stderr)
            sys.exit(1)
        first_line = res.stdout.splitlines()[0] if res.stdout else "OK"
        print(f"[OK] {cid}: {first_line}")

        if cid in hero_quad_ids:
            quad_path = os.path.join(RENDER_DIR, f"{cid}_quad.png")
            qcmd = [
                SCULTA_BIN, "render", "--scene", "--strict",
                "--out", quad_path,
                "--view", "quad",
                "--size", "1024",
                sculta_path,
            ]
            qres = subprocess.run(qcmd, capture_output=True, text=True)
            if qres.returncode != 0:
                print(f"FAILED quad {cid}:\n{qres.stderr}", file=sys.stderr)
                sys.exit(1)

        rendered.append((spec, iso_path))

    compose_showcase_sheet(rendered)


if __name__ == "__main__":
    main()
