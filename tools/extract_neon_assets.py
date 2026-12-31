#!/usr/bin/env python3
"""Create a non-destructive asset and inspection pack from the Neon reference screenshot.

Preview only: this script does not patch the APK or alter the source image.
"""
from pathlib import Path
import json
import sys

import cv2
import numpy as np
from PIL import Image

SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("тема 1 неон.jpg")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("theme-assets/neon")
OUT.mkdir(parents=True, exist_ok=True)

src = cv2.imread(str(SOURCE), cv2.IMREAD_COLOR)
if src is None:
    raise SystemExit(f"Cannot read reference image: {SOURCE}")
h, w = src.shape[:2]
if w < 500 or h < 900:
    raise SystemExit(f"Unexpected reference dimensions: {w}x{h}")

sx, sy = w / 672.0, h / 1440.0
def px(v, scale):
    return max(0, min(round(v * scale), (w if scale == sx else h) - 1))

def crop(name, x1, y1, x2, y2):
    xa, ya = round(x1*sx), round(y1*sy)
    xb, yb = round(x2*sx), round(y2*sy)
    Image.fromarray(cv2.cvtColor(src[ya:yb, xa:xb], cv2.COLOR_BGR2RGB)).save(OUT / name)

# Concentric neon rings as a transparent overlay.
cx, cy = round(337*sx), round(380*sy)
yy, xx = np.ogrid[:h, :w]
radius = np.sqrt(((xx-cx)/sx)**2 + ((yy-cy)/sy)**2)
ring_zone = (radius >= 112) & (radius <= 210)
hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)
sat = hsv[:, :, 1].astype(np.float32)
val = hsv[:, :, 2].astype(np.float32)
hue = hsv[:, :, 0]
hue_ok = (hue <= 145) | (hue >= 150)
strength = np.clip((sat - 24) / 105, 0, 1) * np.clip((val - 28) / 150, 0, 1)
strength *= ring_zone & hue_ok
alpha = cv2.GaussianBlur((strength * 235).astype(np.uint8), (3, 3), 0.6)
rgba = cv2.cvtColor(src, cv2.COLOR_BGR2RGBA)
rgba[:, :, 3] = alpha
Image.fromarray(rgba).save(OUT / "power_rings.png")

# Remove foreground UI from wallpaper; this is a reconstruction, not a source layer.
mask = np.zeros((h, w), dtype=np.uint8)
def box(mask_, x1, y1, x2, y2):
    cv2.rectangle(mask_, (round(x1*sx), round(y1*sy)),
                  (round(x2*sx), round(y2*sy)), 255, -1)
box(mask, 0, 0, 672, 66)
box(mask, 0, 78, 105, 158)
box(mask, 565, 78, 672, 158)
cv2.circle(mask, (cx, cy), round(220*min(sx, sy)), 255, -1)
box(mask, 0, 180, 16, 410)
box(mask, 20, 575, 655, 650)
box(mask, 12, 645, 660, 1440)
box(mask, 0, 1390, 672, 1440)
background = cv2.inpaint(src, mask, 25, cv2.INPAINT_TELEA)
soft = cv2.GaussianBlur(background, (0, 0), 5)
background = np.where(mask[:, :, None] > 0, soft, background)
Image.fromarray(cv2.cvtColor(background, cv2.COLOR_BGR2RGB)).save(OUT / "background.png")

# High-resolution untouched crops for precise manual segmentation of real design elements.
# These are inspection references only; no text/buttons are removed from them.
crop("crop_top_controls.png", 0, 55, 672, 190)
crop("crop_power_button.png", 105, 145, 570, 620)
crop("crop_section_header.png", 0, 545, 672, 690)
crop("crop_subscription_cards.png", 0, 630, 672, 1050)
crop("crop_server_cards.png", 0, 900, 672, 1395)

# Edge diagnostic helps locate card borders, dividers and panel silhouettes.
gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 35, 100)
edge_rgb = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
Image.fromarray(edge_rgb).save(OUT / "edge_map.png")

bg = Image.open(OUT / "background.png").convert("RGBA")
rings = Image.open(OUT / "power_rings.png").convert("RGBA")
Image.alpha_composite(bg, rings).save(OUT / "preview.png")
meta = {
    "source": SOURCE.name, "width": w, "height": h,
    "layers": ["background.png", "power_rings.png"],
    "inspection_crops": ["crop_top_controls.png", "crop_power_button.png",
                         "crop_section_header.png", "crop_subscription_cards.png",
                         "crop_server_cards.png", "edge_map.png"],
    "note": "Inspection pack only. No APK integration; crops preserve original UI for accurate segmentation."
}
(OUT / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
print(f"Generated Neon inspection pack at {OUT} ({w}x{h})")
