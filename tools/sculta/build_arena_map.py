#!/usr/bin/env python3
"""
Sculta 3D generator for gameRblx — Watch Car PvP Battle Stadium Arena & AFK Watch Charging Zone.

Emits a clean, standalone .sculta recipe at assets/sculta/map/watch_car_arena.sculta,
runs `sculta eval --scene --strict` to export Roblox-ready assets/3d/map/watch_car_arena.glb,
renders high-res ISO & QUAD studio previews + a technical SVG blueprint in docs/renders/.
"""

import math
import os
import subprocess
import sys

REPO_ROOT = "/home/antigravity/Fayzz327/gameRblx"
SCULTA_BIN = "/home/antigravity/.local/bin/sculta"
MAP_SCULTA_DIR = os.path.join(REPO_ROOT, "assets", "sculta", "map")
MAP_GLB_DIR = os.path.join(REPO_ROOT, "assets", "3d", "map")
RENDER_DIR = os.path.join(REPO_ROOT, "docs", "renders")

os.makedirs(MAP_SCULTA_DIR, exist_ok=True)
os.makedirs(MAP_GLB_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)


def emit_arena_sculta():
    arena_r = 26.0
    sides = 8
    apothem = arena_r * math.cos(math.pi / sides)
    side_len = 2.0 * arena_r * math.sin(math.pi / sides)

    wall_metal_parts = []
    barrier_glass_parts = []
    podium_metal_parts = []
    cyan_parts = []
    gold_parts = []
    purple_parts = []
    ramp_metal_parts = []
    boost_metal_parts = []
    orb_pad_parts = []
    orb_sphere_parts = []

    # 1. Center & Outer Track Rings + Crosshair Lane Lines
    cyan_parts.append("torus(6.2, 0.16, segs=56, rings=10) | move(0, 0, 0.12)")
    gold_parts.append("torus(16.0, 0.14, segs=64, rings=10) | move(0, 0, 0.12)")
    for ang in (0, 45, 90, 135):
        cyan_parts.append(f"box(0.22, 28.0, 0.06, at=(0, 0, 0.09), rot=(0, 0, {ang}))")

    # 2. Octagonal Perimeter Banked Walls + Energy Barriers + 8 Stadium Floodlight Towers
    # Index 4 corresponds to ang=180 deg -> (wx=0, wy=-apothem) facing -Y (front gateway toward AFK zone!)
    for i in range(sides):
        ang = (i / sides) * math.pi * 2.0
        deg = math.degrees(ang)
        wx = math.sin(ang) * (apothem - 0.45)
        wy = math.cos(ang) * (apothem - 0.45)

        if i == 4:
            # South Gateway Arch opening to Lobby Bridge & AFK Watch Charging Zone
            for s in (-1, 1):
                wall_metal_parts.append(
                    f"box({side_len * 0.28:.2f}, 1.4, 2.3, at=({s * 7.4:.2f}, {wy:.2f}, 1.15)) | bevel(all, 0.08)"
                )
                wall_metal_parts.append(
                    f"box(1.5, 1.9, 5.8, at=({s * 4.5:.2f}, {wy:.2f}, 2.90)) | bevel(all, 0.08)"
                )
                cyan_parts.append(
                    f"box(0.32, 2.02, 4.8, at=({s * 4.5:.2f}, {wy:.2f}, 2.95))"
                )
            wall_metal_parts.append(
                f"box(10.6, 1.9, 1.2, at=(0, {wy:.2f}, 6.00)) | bevel(all, 0.08)"
            )
            gold_parts.append(
                f"box(9.2, 2.02, 0.30, at=(0, {wy:.2f}, 5.52))"
            )
        else:
            wall_metal_parts.append(
                f"box({side_len * 0.96:.2f}, 1.35, 2.2, at=({wx:.2f}, {wy:.2f}, 1.10), rot=(0, 0, {-deg:.1f})) | bevel(all, 0.08)"
            )
            rx = math.sin(ang) * (apothem - 1.18)
            ry = math.cos(ang) * (apothem - 1.18)
            cyan_parts.append(
                f"box({side_len * 0.90:.2f}, 0.20, 0.22, at=({rx:.2f}, {ry:.2f}, 1.50), rot=(0, 0, {-deg:.1f}))"
            )
            barrier_glass_parts.append(
                f"box({side_len * 0.90:.2f}, 0.14, 1.45, at=({wx:.2f}, {wy:.2f}, 2.90), rot=(0, 0, {-deg:.1f}))"
            )

        # Corner Stadium Pylons & Floodlight Towers
        c_ang = ang + (math.pi / sides)
        c_deg = math.degrees(c_ang)
        px = math.sin(c_ang) * (arena_r + 0.35)
        py = math.cos(c_ang) * (arena_r + 0.35)
        tall = (i % 2 == 0)
        h = 9.2 if tall else 5.4
        wall_metal_parts.append(
            f"box(1.65, 1.65, {h:.2f}, at=({px:.2f}, {py:.2f}, {h * 0.5:.2f}), rot=(0, 0, {-c_deg:.1f})) | bevel(all, 0.10)"
        )
        if tall:
            fx = math.sin(c_ang) * (arena_r - 0.55)
            fy = math.cos(c_ang) * (arena_r - 0.55)
            wall_metal_parts.append(
                f"box(2.8, 1.1, 1.25, at=({fx:.2f}, {fy:.2f}, 9.10), rot=(22, 0, {-c_deg:.1f})) | bevel(all, 0.06)"
            )
            gold_parts.append(
                f"box(2.4, 0.35, 0.80, at=({math.sin(c_ang) * (arena_r - 1.10):.2f}, {math.cos(c_ang) * (arena_r - 1.10):.2f}, 8.95), rot=(22, 0, {-c_deg:.1f}))"
            )
        else:
            cyan_parts.append(
                f"box(1.75, 1.75, 0.32, at=({px:.2f}, {py:.2f}, 5.55), rot=(0, 0, {-c_deg:.1f}))"
            )

    # 3. Elevated Master Podiums (North +Y, East +X, West -X overlooking the Battle Arena)
    for p_deg in (0, 90, 270):
        rad = math.radians(p_deg)
        dist = apothem + 3.1
        mx = math.sin(rad) * dist
        my = math.cos(rad) * dist
        podium_metal_parts.append(
            f"box(8.0, 4.4, 3.4, at=({mx:.2f}, {my:.2f}, 1.70), rot=(0, 0, {-p_deg})) | bevel(all, 0.10)"
        )
        gold_parts.append(
            f"box(8.2, 4.6, 0.22, at=({mx:.2f}, {my:.2f}, 3.44), rot=(0, 0, {-p_deg}))"
        )
        # Recessed dark floor deck inside the gold perimeter trim
        podium_metal_parts.append(
            f"box(7.5, 3.9, 0.18, at=({mx:.2f}, {my:.2f}, 3.52), rot=(0, 0, {-p_deg})) | bevel(all, 0.04)"
        )
        # Watch Master Command Console + Holographic Screen
        cx = math.sin(rad) * (dist - 1.35)
        cy = math.cos(rad) * (dist - 1.35)
        podium_metal_parts.append(
            f"box(1.9, 0.75, 1.20, at=({cx:.2f}, {cy:.2f}, 4.15), rot=(0, 0, {-p_deg})) | bevel(all, 0.05)"
        )
        cyan_parts.append(
            f"box(1.5, 0.14, 0.62, at=({cx:.2f}, {cy:.2f}, 4.68), rot=(-18, 0, {-p_deg}))"
        )

    # 4. 4 Corner Boost Pads + 4 Power Orb Pedestals + 4 Tactical Jump Ramps
    for i in range(4):
        # Boost Pads on diagonals
        b_ang = math.radians(45 + i * 90)
        bx, by = math.sin(b_ang) * 13.8, math.cos(b_ang) * 13.8
        boost_metal_parts.append(
            f"cyl(2.2, 0.18, segs=24, at=({bx:.2f}, {by:.2f}, 0.14))"
        )
        cyan_parts.append(
            f"torus(1.85, 0.11, segs=28, rings=8) | move({bx:.2f}, {by:.2f}, 0.25)"
        )
        cyan_parts.append(
            f"box(1.4, 0.35, 0.08, at=({bx:.2f}, {by:.2f}, 0.25), rot=(0, 0, {-(45 + i * 90) + 45}))"
        )

        # Power Orb Pedestals on cardinals
        o_ang = math.radians(i * 90)
        ox, oy = math.sin(o_ang) * 10.6, math.cos(o_ang) * 10.6
        orb_pad_parts.append(
            f"cyl(1.4, 0.24, segs=20, at=({ox:.2f}, {oy:.2f}, 0.16))"
        )
        purple_parts.append(
            f"torus(1.15, 0.09, segs=24, rings=8) | move({ox:.2f}, {oy:.2f}, 0.30)"
        )
        orb_sphere_parts.append(
            f"sphere(0.76, segs=18, rings=12, at=({ox:.2f}, {oy:.2f}, 1.65))"
        )

        # Tactical Low Jump Ramps (wedged profile via extrude2d rotated cleanly)
        r_ang = math.radians(22.5 + i * 90)
        rx, ry = math.sin(r_ang) * 19.0, math.cos(r_ang) * 19.0
        r_deg = -math.degrees(r_ang) + 90
        ramp_metal_parts.append(
            f"_ramp_wedge | rot(0, 0, {r_deg:.1f}) | move({rx:.2f}, {ry:.2f}, 0.06)"
        )
        gold_parts.append(
            f"box(3.84, 0.18, 0.12, at=(0, -2.52, 1.42)) | rot(0, 0, {r_deg:.1f}) | move({rx:.2f}, {ry:.2f}, 0.06)"
        )

    # 5. Lobby Connecting Bridge & Giant AFK Watch-Dial Charging Zone (at -Y foreground!)
    afk_y = -43.5
    for s in (-1, 1):
        cyan_parts.append(
            f"box(0.32, 11.2, 0.85, at=({s * 4.05:.2f}, -29.2, 0.48))"
        )
        # Watch strap lugs framing the circular AFK watch pad
        podium_metal_parts.append(
            f"box(1.5, 4.2, 1.1, at=({s * 5.2:.2f}, {afk_y + 9.4:.2f}, 0.10), rot=(0, 0, {s * -14})) | bevel(all, 0.08)"
        )
        podium_metal_parts.append(
            f"box(1.5, 4.2, 1.1, at=({s * 5.2:.2f}, {afk_y - 9.4:.2f}, 0.10), rot=(0, 0, {s * 14})) | bevel(all, 0.08)"
        )
    # Giant Watch Crown Dial Knob on East (+X) side of AFK Watch Zone!
    podium_metal_parts.append(
        f"cyl(1.35, 2.2, segs=16, axis=x, at=(11.3, {afk_y:.2f}, 0.15))"
    )
    gold_parts.append(
        f"cyl(1.55, 0.45, segs=16, axis=x, at=(12.3, {afk_y:.2f}, 0.15))"
    )

    # AFK Watch Bezels, 12 Hour Markers, Giant Watch Hands & Center Energy Core
    gold_parts.append(
        f"torus(9.6, 0.36, segs=64, rings=10) | move(0, {afk_y:.2f}, 0.24)"
    )
    cyan_parts.append(
        f"torus(6.2, 0.20, segs=48, rings=10) | move(0, {afk_y:.2f}, 0.16)"
    )
    for h in range(12):
        ha = (h / 12.0) * math.pi * 2.0
        hx = math.sin(ha) * 8.1
        hy = afk_y + math.cos(ha) * 8.1
        hdeg = -math.degrees(ha)
        if h % 3 == 0:
            gold_parts.append(f"box(0.42, 1.55, 0.14, at=({hx:.2f}, {hy:.2f}, 0.12), rot=(0, 0, {hdeg:.1f}))")
        else:
            cyan_parts.append(f"box(0.30, 0.95, 0.12, at=({hx:.2f}, {hy:.2f}, 0.11), rot=(0, 0, {hdeg:.1f}))")
    # Clock hands inlaid on AFK floor
    cyan_parts.append(f"box(0.36, 5.2, 0.16, at=(0, {afk_y + 2.2:.2f}, 0.14))")
    gold_parts.append(f"box(0.46, 3.6, 0.16, at=(1.45, {afk_y + 0.82:.2f}, 0.14), rot=(0, 0, -60))")
    purple_parts.append(f"cyl(1.25, 0.45, segs=24, at=(0, {afk_y:.2f}, 0.24))")
    orb_sphere_parts.append(f"sphere(1.05, segs=20, rings=12, at=(0, {afk_y:.2f}, 2.10))")

    def join_list(items):
        return ",\n  ".join(items)

    return f"""# ============================================================================
# gameRblx — Watch Car PvP Battle Stadium Arena & AFK Watch Charging Zone
# Built with Sculta (watertight multi-part PBR stadium environment)
# Scale: 1 Sculta unit = 1 meter (~3.5 Roblox studs)
# ============================================================================

smooth(35)

# Reusable low jump ramp wedge (width=3.8 along X, length=5.2 along Y, height=1.40 along Z)
_ramp_wedge = extrude2d([
  (-2.6, 0.0), ( 2.6, 0.0), (-2.6, 1.40)
], z0=-1.90, z1=1.90) | rot(90, 0, 90)

# 1. Main Stadium Base Deck + AFK Watch Platform Base
arena_deck_dark = union([
  cyl(26.4, 0.90, segs=8, at=(0, 0, -0.45), rot=(0, 0, 22.5)),
  cyl(10.6, 0.95, segs=48, at=(0, {afk_y:.2f}, -0.475))
]) | mat("arena_floor_dark", color=(0.08, 0.10, 0.14), metallic=0.35, roughness=0.36)

arena_deck_mid = union([
  cyl(18.6, 0.16, segs=8, at=(0, 0, 0.02), rot=(0, 0, 22.5)),
  box(8.2, 11.4, 0.72, at=(0, -29.2, -0.34)) | bevel(all, 0.08),
  cyl(9.2, 0.14, segs=48, at=(0, {afk_y:.2f}, 0.02))
]) | mat("arena_floor_mid", color=(0.13, 0.16, 0.22), metallic=0.45, roughness=0.28)

# 2. Perimeter Banked Walls, Gateway Arch & Corner Floodlight Towers
arena_walls = union([
  {join_list(wall_metal_parts)}
]) | mat("stadium_metal", color=(0.20, 0.24, 0.30), metallic=0.70, roughness=0.30)

# 3. Elevated Master Podiums, Command Consoles & Watch Crown/Lugs
master_podiums = union([
  {join_list(podium_metal_parts)}
]) | mat("podium_metal", color=(0.15, 0.19, 0.26), metallic=0.62, roughness=0.28)

# 4. Interactive Gameplay Props (Boost Pad Bases, Power Orb Pads, Tactical Ramps)
gameplay_props = union([
  {join_list(boost_metal_parts)},
  {join_list(orb_pad_parts)},
  {join_list(ramp_metal_parts)}
]) | mat("prop_steel", color=(0.24, 0.28, 0.35), metallic=0.72, roughness=0.26)

# 5. Translucent Energy Barrier Panels above Arena Walls
energy_barriers = union([
  {join_list(barrier_glass_parts)}
]) | mat("barrier_glass", color=(0.14, 0.68, 0.96), metallic=0.05, roughness=0.10, alpha=0.42, emissive=(0.10, 0.62, 0.92), emissive_strength=0.9)

# 6. Luminous Neon Accents (Cyan Track/Rails, Gold Bezels/Floodlights, Vivid Violet Power Orbs)
neon_cyan = union([
  {join_list(cyan_parts)}
]) | mat("neon_cyan", color=(0.10, 0.88, 1.0), emissive=(0.08, 0.82, 0.98), emissive_strength=1.4)

neon_gold = union([
  {join_list(gold_parts)}
]) | mat("neon_gold", color=(0.98, 0.72, 0.14), emissive=(0.95, 0.68, 0.12), emissive_strength=1.2)

power_orbs = union([
  {join_list(purple_parts)},
  {join_list(orb_sphere_parts)}
]) | mat("neon_purple", color=(0.68, 0.22, 1.0), emissive=(0.62, 0.18, 0.95), emissive_strength=1.1)
"""


def main():
    sculta_path = os.path.join(MAP_SCULTA_DIR, "watch_car_arena.sculta")
    glb_path = os.path.join(MAP_GLB_DIR, "watch_car_arena.glb")
    iso_path = os.path.join(RENDER_DIR, "sculta_arena_iso.png")
    quad_path = os.path.join(RENDER_DIR, "sculta_arena_quad.png")
    svg_path = os.path.join(RENDER_DIR, "sculta_arena_blueprint.svg")

    with open(sculta_path, "w", encoding="utf-8") as f:
        f.write(emit_arena_sculta())

    # 1. Export GLB + high-res ISO render + technical SVG blueprint
    cmd1 = [
        SCULTA_BIN, "eval", "--scene", "--strict",
        "--out", glb_path,
        "--render", iso_path,
        "--draw", svg_path,
        "--view", "iso",
        "--size", "1280",
        sculta_path,
    ]
    res1 = subprocess.run(cmd1, capture_output=True, text=True)
    if res1.returncode != 0:
        print("FAILED arena eval:\n", res1.stdout, res1.stderr, file=sys.stderr)
        sys.exit(1)
    print(res1.stdout.splitlines()[0] if res1.stdout else "OK")

    # 2. High-res 4-view QUAD turnaround
    cmd2 = [
        SCULTA_BIN, "render", "--scene", "--strict",
        "--out", quad_path,
        "--view", "quad",
        "--size", "1400",
        sculta_path,
    ]
    res2 = subprocess.run(cmd2, capture_output=True, text=True)
    if res2.returncode != 0:
        print("FAILED arena quad:\n", res2.stdout, res2.stderr, file=sys.stderr)
        sys.exit(1)
    top_path = os.path.join(RENDER_DIR, "sculta_arena_top.png")
    showcase_path = os.path.join(RENDER_DIR, "sculta_arena_showcase.png")
    cmd3 = [
        SCULTA_BIN, "render", "--scene", "--strict",
        "--out", top_path,
        "--view", "top",
        "--size", "1024",
        sculta_path,
    ]
    res3 = subprocess.run(cmd3, capture_output=True, text=True)
    if res3.returncode != 0:
        print("FAILED arena top:", res3.stderr, file=sys.stderr)
        sys.exit(1)

    compose_arena_showcase(iso_path, top_path, showcase_path)
    print(f"Exported: {glb_path}, {showcase_path}, {quad_path}, {svg_path}")


def compose_arena_showcase(iso_path, top_path, out_path):
    from PIL import Image, ImageDraw, ImageFont

    iso_im = Image.open(iso_path).convert("RGB")
    top_im = Image.open(top_path).convert("RGB")
    bg_rgb = iso_im.getpixel((iso_im.width - 8, 8))

    iw, ih = iso_im.size
    iso_crop = iso_im.crop((int(iw * 0.04), int(ih * 0.22), int(iw * 0.96), int(ih * 0.80)))
    tw, th = top_im.size
    top_crop = top_im.crop((int(tw * 0.16), int(th * 0.05), int(tw * 0.84), int(th * 0.95)))

    w_total, h_total = 1920, 1020
    pad = 24
    header_h = 104
    footer_h = 44

    canvas = Image.new("RGB", (w_total, h_total), (16, 22, 34))
    draw = ImageDraw.Draw(canvas)

    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    font_lbl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    font_foot = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)

    draw.rectangle([0, 0, w_total, header_h], fill=(11, 16, 26))
    draw.line([0, header_h - 2, w_total, header_h - 2], fill=(42, 178, 228), width=3)
    draw.text((pad, 18), "gameRblx — Watch Car PvP Battle Stadium Arena & AFK Watch Charging Zone (Sculta 3D)", fill=(242, 247, 255), font=font_title)
    draw.text(
        (pad, 64),
        "Octagonal Duel Arena · 3 Master Podiums · 4 Boost Pads · 4 Power Orbs · 4 Jump Ramps · Gateway Bridge · Giant Watch-Dial AFK Zone",
        fill=(148, 176, 208),
        font=font_sub,
    )

    body_y0 = header_h + pad
    body_y1 = h_total - footer_h - pad
    left_w = 1180
    right_x0 = pad + left_w + pad
    right_x1 = w_total - pad

    draw.rounded_rectangle([pad, body_y0, pad + left_w, body_y1], radius=16, fill=bg_rgb, outline=(56, 74, 102), width=2)
    iso_crop.thumbnail((left_w - 28, (body_y1 - body_y0) - 78), Image.Resampling.LANCZOS)
    canvas.paste(iso_crop, (pad + (left_w - iso_crop.width) // 2, body_y0 + 14 + ((body_y1 - body_y0 - 78) - iso_crop.height) // 2))
    draw.rounded_rectangle([pad + 2, body_y1 - 54, pad + left_w - 2, body_y1 - 2], radius=14, fill=(19, 27, 42))
    draw.rectangle([pad + 2, body_y1 - 54, pad + left_w - 2, body_y1 - 38], fill=(19, 27, 42))
    draw.text((pad + 18, body_y1 - 40), "ISOMETRIC 3D OVERVIEW — Battle Stadium + Gateway + Watch-Dial AFK Zone", fill=(120, 228, 255), font=font_lbl)

    right_w = right_x1 - right_x0
    draw.rounded_rectangle([right_x0, body_y0, right_x1, body_y1], radius=16, fill=bg_rgb, outline=(56, 74, 102), width=2)
    top_crop.thumbnail((right_w - 28, (body_y1 - body_y0) - 78), Image.Resampling.LANCZOS)
    canvas.paste(top_crop, (right_x0 + (right_w - top_crop.width) // 2, body_y0 + 14 + ((body_y1 - body_y0 - 78) - top_crop.height) // 2))
    draw.rounded_rectangle([right_x0 + 2, body_y1 - 54, right_x1 - 2, body_y1 - 2], radius=14, fill=(19, 27, 42))
    draw.rectangle([right_x0 + 2, body_y1 - 54, right_x1 - 2, body_y1 - 38], fill=(19, 27, 42))
    draw.text((right_x0 + 18, body_y1 - 40), "TOP-DOWN TACTICAL LAYOUT", fill=(250, 200, 72), font=font_lbl)

    draw.text(
        (pad, h_total - 32),
        "Engine: Sculta 0.4.7 (Strict Watertight Manifold Mesh) · Exported to assets/3d/map/watch_car_arena.glb & src/shared/Assets/ArenaMapBuilder.luau",
        fill=(124, 148, 180),
        font=font_foot,
    )
    canvas.save(out_path, quality=95)
    print(f"Saved framed arena showcase -> {out_path}")


if __name__ == "__main__":
    main()
