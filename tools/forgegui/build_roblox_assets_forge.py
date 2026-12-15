#!/usr/bin/env python3
"""
Batch builder for gameRblx Roblox 2D GUI Kit, Branding (Game Icon & Thumbnail),
and Arena Track PBR Surface Texture via ForgeGUI Production MCP API.

All jobs are durably logged in assets/forgegui/ledger.json.
Stops immediately on insufficient_credits / paid_generation_required without retrying.
"""

import json
import os
import sys
from PIL import Image

from tools.forgegui.forge_mcp_client import ForgeMCPClient
from tools.forgegui.forge_pipeline import (
    download_file,
    find_download_urls,
    load_ledger,
    save_ledger,
    submit_and_poll,
)

HUD_STYLE_REF = "mcp-artifact:0dbc06cc-f0ba-492d-8d32-49d18d0d6964:0"
METAL_CAR_REF = "fcf31242-8bf3-45e4-ad5f-1aaafb9ad897"

JOBS = [
    # --- Core Roblox GUI Kit (matched to Watch HUD dark titanium + cyan/gold aesthetic) ---
    {
        "request_id": "gamerblx-gui-skill-slot-v1",
        "tool": "generation_gui",
        "out": "assets/gui/skill_slot_frame.png",
        "trim_square": True,
        "args": {
            "type": "gui_frame",
            "count": 1,
            "reference_asset_ids": [HUD_STYLE_REF],
            "prompt": (
                "Matching futuristic chamfered octagonal skill slot frame for a Roblox Watch Car battle HUD. "
                "Dark brushed gunmetal titanium outer bezel matching the reference watch frame style, glowing cyan "
                "inner rim accents, subtle gold corner brackets, empty dark translucent interior center for placing "
                "a skill icon. Crisp game UI asset, centered on pure transparent background, no text, no numbers, no icon inside."
            ),
        },
    },
    {
        "request_id": "gamerblx-gui-gacha-panel-v1",
        "tool": "generation_gui",
        "out": "assets/gui/gacha_panel_frame.png",
        "trim_tight": True,
        "args": {
            "type": "gui_panel",
            "count": 1,
            "reference_asset_ids": [HUD_STYLE_REF],
            "prompt": (
                "Sleek wide futuristic sci-fi modal window panel for a Roblox Watch Car garage and gacha screen. "
                "Dark brushed gunmetal titanium chamfered frame matching the reference watch HUD style, glowing cyan "
                "side energy accents, refined gold top header trim bar, clean dark translucent glass interior ready "
                "for Roblox UI layout. Sharp clean game interface panel, transparent background outside frame, no text, no letters."
            ),
        },
    },
    {
        "request_id": "gamerblx-gui-btn-cyan-v1",
        "tool": "generation_gui",
        "out": "assets/gui/action_button_cyan.png",
        "trim_tight": True,
        "args": {
            "type": "gui_button",
            "count": 1,
            "reference_asset_ids": [HUD_STYLE_REF],
            "prompt": (
                "Clean horizontal beveled sci-fi game UI button for Roblox Watch Car menu. Dark gunmetal titanium "
                "chamfered frame with bright glowing cyan energy core bar and subtle metallic specular highlight, "
                "matching the reference watch HUD aesthetic. Empty center ready for text overlay, transparent background, no text."
            ),
        },
    },
    {
        "request_id": "gamerblx-gui-btn-gold-v1",
        "tool": "generation_gui",
        "out": "assets/gui/action_button_gold.png",
        "trim_tight": True,
        "args": {
            "type": "gui_button",
            "count": 1,
            "reference_asset_ids": [HUD_STYLE_REF],
            "prompt": (
                "Premium horizontal beveled sci-fi game UI button for Roblox Watch Car Lucky Spin and Ultimate action. "
                "Dark gunmetal titanium frame trimmed with radiant metallic gold bevels and glowing amber-gold energy core, "
                "matching the reference watch HUD aesthetic. Empty center ready for text overlay, transparent background, no text."
            ),
        },
    },
    {
        "request_id": "gamerblx-gui-icon-lockon-v1",
        "tool": "generation_gui",
        "out": "assets/gui/icon_shift_lock.png",
        "trim_square": True,
        "args": {
            "type": "gui_icon",
            "count": 1,
            "reference_asset_ids": [HUD_STYLE_REF],
            "prompt": (
                "Futuristic glowing cyan and gold holographic target lock-on crosshair reticle icon for a Roblox "
                "Watch Car PvP shift-lock HUD button. Crisp geometric circular targeting brackets with center dot, "
                "clean vector-sharp game UI icon on pure transparent background, no text."
            ),
        },
    },
    {
        "request_id": "gamerblx-gui-icon-gacha-v1",
        "tool": "generation_gui",
        "out": "assets/gui/icon_gacha_watch_core.png",
        "trim_square": True,
        "args": {
            "type": "gui_icon",
            "count": 1,
            "reference_asset_ids": [HUD_STYLE_REF],
            "prompt": (
                "Radiant futuristic Watch Core energy crystal emblem inside a miniature gold-and-titanium gear ring "
                "for a Roblox Watch Car Gacha Lucky Spin button icon. Glowing cyan core crystal with golden star sparks, "
                "crisp stylized game UI icon centered on pure transparent background, no text."
            ),
        },
    },
    {
        "request_id": "gamerblx-gui-icon-elements-v1",
        "tool": "generation_gui",
        "out": "assets/gui/icon_starter_fire.png",
        "trim_square": True,
        "args": {
            "type": "gui_icon",
            "count": 1,
            "reference_asset_ids": [HUD_STYLE_REF],
            "prompt": (
                "Stylized metallic blazing phoenix flame crest emblem inside a dark titanium circular badge rim "
                "for a Roblox Watch Car Fire Element skill icon. Vibrant orange-gold glowing flame energy, crisp "
                "clean game UI icon centered on transparent background, no text."
            ),
        },
    },
    # --- Roblox Branding (High-CTR Game Icon & 16:9 Thumbnail) ---
    {
        "request_id": "gamerblx-img-game-icon-v1",
        "tool": "generation_image",
        "out": "assets/branding/game_icon.png",
        "args": {
            "type": "icon_gfx",
            "count": 1,
            "game_style": "roblox",
            "reference_asset_ids": [METAL_CAR_REF],
            "prompt": (
                "High-CTR square Roblox game icon for a futuristic Watch Car battle racing game. Sleek silver-chrome "
                "battle supercar matching the reference vehicle drifting dynamically forward out of a giant glowing "
                "cyan-and-gold holographic chronometer watch ring inside a dark neon sci-fi stadium arena, sparks "
                "and energy speed trails, dramatic studio rim lighting, vibrant polished 3D game key art, no text, no letters."
            ),
        },
    },
    {
        "request_id": "gamerblx-img-thumbnail-v1",
        "tool": "generation_image",
        "out": "assets/branding/game_thumbnail.png",
        "args": {
            "type": "thumbnail",
            "count": 1,
            "game_style": "roblox",
            "reference_asset_ids": [METAL_CAR_REF],
            "prompt": (
                "Epic widescreen 16:9 Roblox game thumbnail for a Watch Car PvP battle arena game. Dynamic front-three-quarter "
                "action shot of the sleek silver-chrome Watch Car matching the reference vehicle clashing head-to-head against "
                "a fiery red-gold phoenix battle car inside a towering futuristic octagonal neon battle stadium with glowing "
                "cyan Watch-Dial floor rings, floating holographic watch display, energy boost trails and dramatic stadium floodlights. "
                "Polished stylized 3D Roblox promotional artwork, no text, no logo, no watermark."
            ),
        },
    },
    # --- Seamless Arena Track Surface Texture (for Roblox MaterialVariant & Blender PBR!) ---
    {
        "request_id": "gamerblx-tex-arena-asphalt-v1",
        "tool": "generation_image",
        "out": "assets/textures/arena_track_hex_albedo.png",
        "args": {
            "type": "icon_gfx",
            "count": 1,
            "game_style": "roblox",
            "prompt": (
                "Seamless tileable top-down orthographic 2D surface texture of dark futuristic sci-fi racing arena "
                "carbon-slate metallic floor tiles with subtle beveled hexagonal tech panel grooves and very faint "
                "recessed cyan micro-circuit trim lines. Completely flat even overhead lighting, zero perspective distortion, "
                "zero shadows, edge-to-edge full bleed PBR albedo game material texture for Roblox MaterialVariant, no text."
            ),
        },
    },
]


def trim_alpha(path, make_square=False, pad=16):
    im = Image.open(path).convert("RGBA")
    bbox = im.getbbox()
    if not bbox:
        return
    crop = im.crop(bbox)
    if make_square:
        side = max(crop.width, crop.height) + pad * 2
        out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        out.paste(crop, ((side - crop.width) // 2, (side - crop.height) // 2), crop)
    else:
        out = Image.new("RGBA", (crop.width + pad * 2, crop.height + pad * 2), (0, 0, 0, 0))
        out.paste(crop, (pad, pad), crop)
    out.save(path, optimize=True)


def main():
    ledger = load_ledger()
    # First trim our already-downloaded watch_hud_frame.png into clean square RGBA for Roblox UIAspectRatioConstraint
    if os.path.exists("assets/gui/watch_hud_frame.png"):
        trim_alpha("assets/gui/watch_hud_frame.png", make_square=True, pad=18)
        im0 = Image.open("assets/gui/watch_hud_frame.png")
        print(f"[Trim] assets/gui/watch_hud_frame.png -> {im0.size} RGBA")

    c = ForgeMCPClient()
    c.initialize()

    completed = ["assets/gui/watch_hud_frame.png"]
    stopped_reason = None

    for job in JOBS:
        req_id = job["request_id"]
        out_path = job["out"]
        tool = job["tool"]
        args = dict(job["args"])
        args["request_id"] = req_id

        if os.path.exists(out_path) and ledger["jobs"].get(req_id, {}).get("status") == "succeeded":
            print(f"[Skip] Already generated: {out_path}")
            completed.append(out_path)
            continue

        entry, result = submit_and_poll(c, ledger, tool, req_id, args, poll_interval=4, timeout_s=240)
        status = entry.get("status")

        if isinstance(result, dict) and (
            status in ("insufficient_credits", "paid_generation_required")
            or result.get("code") in ("insufficient_credits", "paid_generation_required")
            or result.get("error_code") == "insufficient_credits"
            or result.get("upgrade_url")
        ):
            stopped_reason = result
            print(f"\n[STOPPED] {req_id} -> {json.dumps(result)}")
            break

        if status != "succeeded":
            print(f"[WARN] {req_id} ended with status={status}: {str(result)[:300]}")
            continue

        urls = find_download_urls(result)
        img_url = next((u for k, u in urls if u.endswith(".png") or u.endswith(".jpg") or u.endswith(".webp") or k in ("url", "image_url")), None)
        if not img_url:
            print(f"[WARN] No image URL in result for {req_id}")
            continue

        nbytes = download_file(img_url, out_path)
        if job.get("trim_square"):
            trim_alpha(out_path, make_square=True, pad=16)
        elif job.get("trim_tight"):
            trim_alpha(out_path, make_square=False, pad=16)

        im = Image.open(out_path)
        entry["local_path"] = out_path
        entry["image_size"] = list(im.size)
        save_ledger(ledger)
        print(f"  [Saved] {out_path} ({nbytes/1024:.1f} KB, {im.size}, {im.mode})")
        completed.append(out_path)

    print(f"\n=== BATCH SUMMARY: {len(completed)} assets ready ===")
    for p in completed:
        print("  -", p)
    if stopped_reason:
        print("STOPPED_REASON:", json.dumps(stopped_reason))


if __name__ == "__main__":
    main()
