#!/usr/bin/env python3
"""
Compose the unified 13-car Sculta V4 PBR showcase sheet and the 13-car
side-by-side Concept Drawing vs Sculta V4 3D Render comparison sheet.

Outputs:
  - docs/renders/sculta_cars_stage1_sheet.png
  - docs/renders/sculta_v4_vs_concept.png
"""

import os
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STUDIO_DIR = os.path.join(REPO_ROOT, "docs", "renders", "sculta_cars")
CONCEPT_DIR = os.path.join(REPO_ROOT, "docs", "concepts", "selected_13_input")
SHEET_PATH = os.path.join(REPO_ROOT, "docs", "renders", "sculta_cars_stage1_sheet.png")
COMPARE_PATH = os.path.join(REPO_ROOT, "docs", "renders", "sculta_v4_vs_concept.png")

CARS_META = [
    ("01_fire_phoenix_aero", "Fire C — Phoenix Aero", "CLASS 1 · STARTER", (226, 86, 36)),
    ("02_water_abyssal_manta", "Water D — Abyssal Manta", "CLASS 1 · STARTER", (26, 152, 224)),
    ("03_wind_zephyr_falcon", "Wind A — Zephyr Falcon", "CLASS 1 · STARTER", (22, 178, 138)),
    ("04_earth_crystal_geode", "Earth E — Crystal Geode", "CLASS 1 · STARTER", (204, 136, 34)),
    ("05_lightning_voltspike", "Lightning A — Voltspike", "CLASS 2 · ADVANCED", (212, 168, 22)),
    ("06_metal_chrome_valkyrie", "Metal B — Chrome Valkyrie", "CLASS 2 · ADVANCED", (84, 154, 214)),
    ("07_nature_thornrunner", "Nature A — Thornrunner", "CLASS 2 · ADVANCED", (52, 168, 72)),
    ("08_toxic_viper_striker", "Toxic B — Viper Striker", "CLASS 2 · ADVANCED", (104, 186, 32)),
    ("09_shadow_spectral_wraith", "Shadow F — Spectral Wraith", "CLASS 3 · ECLIPSE", (108, 126, 152)),
    ("10_light_photon_drifter", "Light F — Photon Drifter", "CLASS 3 · ECLIPSE", (206, 162, 62)),
    ("11_gravity_nebula_vortex", "Gravity F — Nebula Vortex", "CLASS 4 · COSMIC", (158, 66, 214)),
    ("12_chrono_hourglass_hyper", "Chrono B — Hourglass Hyper", "CLASS 4 · COSMIC", (34, 178, 188)),
    ("13_void_tesseract_warp", "Void E — Tesseract Warp", "CLASS 4 · COSMIC", (64, 156, 212)),
]

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def cover_crop(im, dst_w, dst_h):
    src_ratio = im.width / im.height
    dst_ratio = dst_w / dst_h
    if src_ratio > dst_ratio:
        new_h = dst_h
        new_w = int(round(new_h * src_ratio))
        resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
        left = (new_w - dst_w) // 2
        return resized.crop((left, 0, left + dst_w, dst_h))
    new_w = dst_w
    new_h = int(round(new_w / src_ratio))
    resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
    top = (new_h - dst_h) // 2
    return resized.crop((0, top, dst_w, top + dst_h))


def build_showcase_sheet():
    row_groups = [CARS_META[0:4], CARS_META[4:8], CARS_META[8:13]]
    pad = 22
    header_h = 114
    footer_h = 46
    sheet_w = 2560
    row_h_4 = 460
    row_h_5 = 385
    sheet_h = header_h + pad + row_h_4 + pad + row_h_4 + pad + row_h_5 + pad + footer_h

    canvas = Image.new("RGB", (sheet_w, sheet_h), (12, 18, 28))
    draw = ImageDraw.Draw(canvas)

    f_title = ImageFont.truetype(FONT_BOLD, 36)
    f_sub = ImageFont.truetype(FONT_REG, 19)
    f_card = ImageFont.truetype(FONT_BOLD, 20)
    f_card_sm = ImageFont.truetype(FONT_BOLD, 17)
    f_badge = ImageFont.truetype(FONT_BOLD, 13)
    f_foot = ImageFont.truetype(FONT_REG, 16)

    draw.rectangle([0, 0, sheet_w, header_h], fill=(8, 13, 22))
    draw.line([0, header_h - 2, sheet_w, header_h - 2], fill=(56, 198, 245), width=3)
    draw.text((pad, 18), "gameRblx — All 13 Stage-1 Watch Cars (Sculta V4 Class-A CAD)", fill=(242, 247, 255), font=f_title)
    draw.text(
        (pad, 68),
        "4 Parametric Hull Archetypes (Catmull-Rom + Faceted) · Surface-Projected Panels & NURBS A/C Pillars · 6 Custom Deep-Dish Wheels · Strict Manifold GLB",
        fill=(148, 178, 210),
        font=f_sub,
    )

    cur_y = header_h + pad
    for group in row_groups:
        n = len(group)
        cell_h = row_h_5 if n == 5 else row_h_4
        cell_w = (sheet_w - (n + 1) * pad) // n
        c_font = f_card_sm if n == 5 else f_card

        for c_idx, (cid, title, klass, badge_rgb) in enumerate(group):
            x0 = pad + c_idx * (cell_w + pad)
            y0 = cur_y
            x1 = x0 + cell_w
            y1 = y0 + cell_h

            draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(18, 27, 41), outline=(56, 76, 106), width=2)
            png_path = os.path.join(STUDIO_DIR, f"{cid}_studio.png")
            im = cover_crop(Image.open(png_path).convert("RGB"), cell_w - 8, cell_h - 76)
            canvas.paste(im, (x0 + 4, y0 + 4))

            bar_y0 = y1 - 72
            draw.rounded_rectangle([x0 + 2, bar_y0, x1 - 2, y1 - 2], radius=12, fill=(13, 20, 32))
            draw.rectangle([x0 + 2, bar_y0, x1 - 2, bar_y0 + 14], fill=(13, 20, 32))
            draw.line([x0 + 2, bar_y0, x1 - 2, bar_y0], fill=badge_rgb, width=3)

            bb = draw.textbbox((0, 0), klass, font=f_badge)
            bw = bb[2] - bb[0] + 16
            draw.rounded_rectangle([x0 + 12, bar_y0 + 8, x0 + 12 + bw, bar_y0 + 30], radius=9, fill=badge_rgb)
            draw.text((x0 + 20, bar_y0 + 11), klass, fill=(255, 255, 255), font=f_badge)
            draw.text((x0 + 14, bar_y0 + 39), title, fill=(242, 248, 255), font=c_font)

        cur_y += cell_h + pad

    draw.text(
        (pad, sheet_h - 33),
        "3D CAD: Sculta 0.4.7 (Strict Watertight Manifold WT=ok NM=0 B=0, Z=0.000 Contact) · Blender Cycles PBR Renders of Exact assets/3d/cars/*.glb (Roblox Ready)",
        fill=(124, 150, 182),
        font=f_foot,
    )
    canvas.save(SHEET_PATH, quality=95)
    print(f"Saved showcase sheet -> {SHEET_PATH} ({canvas.size[0]}x{canvas.size[1]})")


def build_comparison_sheet():
    pad = 22
    gap_pair = 8
    header_h = 110
    footer_h = 44
    cols = 2
    rows = 7
    card_w = 1040
    bar_h = 48
    img_w = (card_w - 16 - gap_pair) // 2
    img_h = 310
    card_h = bar_h + img_h + 12

    sheet_w = cols * card_w + (cols + 1) * pad
    sheet_h = header_h + pad + rows * card_h + rows * pad + footer_h

    canvas = Image.new("RGB", (sheet_w, sheet_h), (12, 18, 28))
    draw = ImageDraw.Draw(canvas)

    f_title = ImageFont.truetype(FONT_BOLD, 34)
    f_sub = ImageFont.truetype(FONT_REG, 18)
    f_card = ImageFont.truetype(FONT_BOLD, 19)
    f_badge = ImageFont.truetype(FONT_BOLD, 12)
    f_tag = ImageFont.truetype(FONT_BOLD, 13)
    f_foot = ImageFont.truetype(FONT_REG, 15)

    draw.rectangle([0, 0, sheet_w, header_h], fill=(8, 13, 22))
    draw.line([0, header_h - 2, sheet_w, header_h - 2], fill=(56, 198, 245), width=3)
    draw.text((pad, 16), "gameRblx — Concept Art vs Sculta V4 3D Comparison (All 13 Stage-1 Cars)", fill=(242, 247, 255), font=f_title)
    draw.text(
        (pad, 64),
        "Left: Approved Stage-1 Concept Drawing (docs/concepts/selected_13_input)  ·  Right: Exact Sculta 0.4.7 V4 GLB Rendered in Blender Cycles",
        fill=(148, 178, 210),
        font=f_sub,
    )

    for idx, (cid, title, klass, badge_rgb) in enumerate(CARS_META):
        r, c = divmod(idx, cols)
        if idx == 12:
            # Center the 13th card cleanly on the bottom row
            x0 = (sheet_w - card_w) // 2
        else:
            x0 = pad + c * (card_w + pad)
        y0 = header_h + pad + r * (card_h + pad)
        x1 = x0 + card_w
        y1 = y0 + card_h

        draw.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(18, 27, 41), outline=(56, 76, 106), width=2)
        draw.line([x0 + 2, y0 + bar_h, x1 - 2, y0 + bar_h], fill=badge_rgb, width=2)

        # Header bar: index + title + right-aligned class badge
        draw.text((x0 + 16, y0 + 13), f"{idx + 1:02d}. {title}", fill=(242, 248, 255), font=f_card)
        bb = draw.textbbox((0, 0), klass, font=f_badge)
        bw = bb[2] - bb[0] + 16
        draw.rounded_rectangle([x1 - 16 - bw, y0 + 13, x1 - 16, y0 + 35], radius=9, fill=badge_rgb)
        draw.text((x1 - 8 - bw, y0 + 17), klass, fill=(255, 255, 255), font=f_badge)

        # Left: Concept drawing
        lx = x0 + 8
        iy = y0 + bar_h + 6
        c_path = os.path.join(CONCEPT_DIR, f"{cid}.png")
        c_im = cover_crop(Image.open(c_path).convert("RGB"), img_w, img_h)
        canvas.paste(c_im, (lx, iy))
        draw.rounded_rectangle([lx + 8, iy + 8, lx + 118, iy + 32], radius=6, fill=(10, 16, 26))
        draw.text((lx + 18, iy + 13), "CONCEPT 2D", fill=(210, 224, 242), font=f_tag)

        # Right: Sculta V4 3D studio render
        rx = lx + img_w + gap_pair
        s_path = os.path.join(STUDIO_DIR, f"{cid}_studio.png")
        s_im = cover_crop(Image.open(s_path).convert("RGB"), img_w, img_h)
        canvas.paste(s_im, (rx, iy))
        draw.rounded_rectangle([rx + 8, iy + 8, rx + 148, iy + 32], radius=6, fill=badge_rgb)
        draw.text((rx + 18, iy + 13), "SCULTA V4 3D", fill=(255, 255, 255), font=f_tag)

    draw.text(
        (pad, sheet_h - 31),
        "Stage-1 Base Roster Only (No Evolve Forms) · Modular Watertight GLB Parts Ready for Roblox Studio Import",
        fill=(124, 150, 182),
        font=f_foot,
    )
    canvas.save(COMPARE_PATH, quality=95)
    print(f"Saved comparison sheet -> {COMPARE_PATH} ({canvas.size[0]}x{canvas.size[1]})")


if __name__ == "__main__":
    build_showcase_sheet()
    build_comparison_sheet()
