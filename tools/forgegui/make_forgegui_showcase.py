#!/usr/bin/env python3
"""
Removes subtle green-screen chroma spill along semi-transparent edges of ForgeGUI PNGs
and stitches a clean showcase sheet of all 5 generated Watch Car Roblox GUI assets
into docs/renders/forgegui_roblox_assets_sheet.png.
"""

import glob
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def despille_green_halo(png_path):
    """Neutralize green-screen edge spill on semi-transparent border pixels without touching UI colors."""
    im = Image.open(png_path).convert("RGBA")
    arr = np.asarray(im, dtype=np.int16).copy()
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    # Detect green-dominant pixels (none of our titanium/cyan/gold UI has pure green!)
    green_excess = g - np.maximum(r, b)
    spill_mask = (a > 0) & (green_excess > 18) & (b < g - 12)
    # Clamp green channel down to max(r, b) to neutralize green halo cleanly
    arr[:, :, 1] = np.where(spill_mask, np.maximum(r, b), g)
    # Also remove very faint fringe pixels with strong green spill
    hard_fringe = (a < 140) & (green_excess > 35)
    arr[:, :, 3] = np.where(hard_fringe, 0, a)
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
    out.save(png_path, optimize=True)


def draw_checker_bg(canvas, x0, y0, w, h, step=16):
    draw = ImageDraw.Draw(canvas)
    c1, c2 = (18, 24, 36), (25, 33, 48)
    for y in range(0, h, step):
        for x in range(0, w, step):
            col = c1 if ((x // step + y // step) % 2 == 0) else c2
            draw.rectangle(
                [x0 + x, y0 + y, min(x0 + x + step - 1, x0 + w - 1), min(y0 + y + step - 1, y0 + h - 1)],
                fill=col,
            )


def load_font(size=18):
    for fp in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def paste_card(sheet, label, img_path, x, y, w, h):
    draw = ImageDraw.Draw(sheet)
    draw_checker_bg(sheet, x, y, w, h)
    draw.rectangle([x, y, x + w, y + h], outline=(52, 186, 232), width=2)
    if os.path.exists(img_path):
        im = Image.open(img_path).convert("RGBA")
        pad = 16
        avail_h = h - 34
        scale = min((w - 2 * pad) / im.width, (avail_h - pad) / im.height)
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        res = im.resize((nw, nh), Image.Resampling.LANCZOS)
        px = x + (w - nw) // 2
        py = y + (avail_h - nh) // 2 + 4
        sheet.paste(res, (px, py), res)
    draw.rectangle([x + 2, y + h - 30, x + w - 2, y + h - 2], fill=(10, 14, 22, 235))
    draw.text((x + 12, y + h - 24), label, fill=(224, 244, 255), font=load_font(15))


def main():
    for png in sorted(glob.glob("assets/gui/*.png")):
        despille_green_halo(png)
        im = Image.open(png)
        print(f"[Clean Alpha] {png} -> {im.size} {im.mode}")

    W, H = 1600, 920
    sheet = Image.new("RGBA", (W, H), (10, 14, 22, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((28, 20), "gameRblx — Watch Car Roblox GUI Kit (Generated via ForgeGUI MCP)", fill=(116, 232, 255), font=load_font(30))
    draw.text((28, 58), "Cohesive Dark Gunmetal Titanium + Cyan/Gold Chronometer Theme  |  De-spilled Transparent RGBA PNGs Ready for Roblox Studio", fill=(180, 202, 226), font=load_font(15))

    # Top row: Watch HUD Frame (left), Skill Slot Frame (middle), Gacha & Garage Modal Panel (right)
    paste_card(sheet, "1. Watch HUD Circular Bezel (979x979)", "assets/gui/watch_hud_frame.png", 28, 96, 440, 440)
    paste_card(sheet, "2. Skill & Ultimate Hotbar Slot (1048x1048)", "assets/gui/skill_slot_frame.png", 492, 96, 410, 440)
    paste_card(sheet, "3. Garage & Gacha Spin Modal Panel (1388x815)", "assets/gui/gacha_panel_frame.png", 926, 96, 646, 440)

    # Bottom row: Cyan Primary Button (left), Gold Lucky Spin Button (right)
    paste_card(sheet, "4. Primary Button — Cyan (Normal Spin / Equip / Play · 1463x444)", "assets/gui/action_button_cyan.png", 28, 560, 760, 330)
    paste_card(sheet, "5. Premium Button — Gold Watch Crown (Lucky Spin / Ranked · 1571x500)", "assets/gui/action_button_gold.png", 812, 560, 760, 330)

    os.makedirs("docs/renders", exist_ok=True)
    out_sheet = "docs/renders/forgegui_roblox_assets_sheet.png"
    sheet.convert("RGB").save(out_sheet, optimize=True)
    print(f"Saved showcase sheet -> {out_sheet}")


if __name__ == "__main__":
    main()
