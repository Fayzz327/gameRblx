#!/usr/bin/env python3
"""
gameRblx — Forge UI Seamless Texture -> Blender & Roblox SurfaceAppearance PBR Pack Converter.

Converts any tileable albedo image generated in Stable Diffusion WebUI Forge (with `Tiling` enabled)
into a complete PBR texture set:
  - <name>_albedo.png     (ColorMap)
  - <name>_normal.png     (OpenGL NormalMap via Sobel height gradient)
  - <name>_roughness.png  (RoughnessMap derived from surface micro-detail)
  - <name>_metalness.png  (MetalnessMap for metallic/tech surfaces)

Usage:
  python3 tools/blender/make_pbr_maps.py <input_image_or_dir> <output_dir> [--strength 2.2] [--metallic 0.35]
"""

import argparse
import glob
import os
import numpy as np
from PIL import Image


def generate_pbr_from_albedo(img_path, out_dir, normal_strength=2.2, base_metallic=0.35):
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(img_path))[0]

    im = Image.open(img_path).convert("RGB")
    rgb = np.asarray(im, dtype=np.float32) / 255.0

    # Perceptual luminance height proxy
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]

    # Tile-aware periodic Sobel gradient (preserves seamless wrap edges!)
    def roll(a, dy, dx):
        return np.roll(np.roll(a, dy, axis=0), dx, axis=1)

    gx = (
        (roll(lum, -1, -1) + 2.0 * roll(lum, 0, -1) + roll(lum, 1, -1))
        - (roll(lum, -1, 1) + 2.0 * roll(lum, 0, 1) + roll(lum, 1, 1))
    ) * normal_strength
    gy = (
        (roll(lum, -1, -1) + 2.0 * roll(lum, -1, 0) + roll(lum, -1, 1))
        - (roll(lum, 1, -1) + 2.0 * roll(lum, 1, 0) + roll(lum, 1, 1))
    ) * normal_strength
    gz = np.ones_like(lum)

    length = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-8
    nx = (gx / length) * 0.5 + 0.5
    ny = (gy / length) * 0.5 + 0.5
    nz = (gz / length) * 0.5 + 0.5
    normal_img = np.clip(np.stack([nx, ny, nz], axis=-1) * 255.0, 0, 255).astype(np.uint8)

    # Roughness: brighter/smoother highlights lower roughness, dark grooves higher roughness
    rough = np.clip(0.72 - 0.48 * lum, 0.14, 0.90)
    rough_img = (rough * 255.0).astype(np.uint8)

    # Metalness: scales gently with luminance around target base_metallic
    metal = np.clip(base_metallic * (0.65 + 0.70 * lum), 0.0, 0.95)
    metal_img = (metal * 255.0).astype(np.uint8)

    out_albedo = os.path.join(out_dir, f"{stem}_albedo.png")
    out_normal = os.path.join(out_dir, f"{stem}_normal.png")
    out_rough = os.path.join(out_dir, f"{stem}_roughness.png")
    out_metal = os.path.join(out_dir, f"{stem}_metalness.png")

    im.save(out_albedo)
    Image.fromarray(normal_img, mode="RGB").save(out_normal)
    Image.fromarray(rough_img, mode="L").save(out_rough)
    Image.fromarray(metal_img, mode="L").save(out_metal)
    print(f"[PBR] {stem}: albedo + normal + roughness + metalness -> {out_dir}")


def main():
    parser = argparse.ArgumentParser(description="Convert Forge UI seamless textures into PBR maps.")
    parser.add_argument("src", help="Input image file or directory")
    parser.add_argument("dst", help="Output PBR directory")
    parser.add_argument("--strength", type=float, default=2.2, help="Normal map strength")
    parser.add_argument("--metallic", type=float, default=0.35, help="Base metallic factor (0..1)")
    args = parser.parse_args()

    if os.path.isdir(args.src):
        files = sorted(
            f for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp")
            for f in glob.glob(os.path.join(args.src, ext))
        )
    else:
        files = [args.src]

    if not files:
        raise SystemExit(f"No images found at {args.src}")
    for f in files:
        generate_pbr_from_albedo(f, args.dst, normal_strength=args.strength, base_metallic=args.metallic)


if __name__ == "__main__":
    main()
