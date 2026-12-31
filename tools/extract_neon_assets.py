#!/usr/bin/env python3
"""Create a non-destructive first-pass asset pack from the Neon reference screenshot.

This is a PREVIEW generator only. It does not patch the APK or alter the source image.
Outputs: background.png, power_rings.png (transparent), preview.png and metadata.json.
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

# Reference coordinates are normalized so modestly different source resolutions work.
sx, sy = w / 672.0, h / 1440.0
def box(mask, x1, y1, x2, y2):
    cv2.rectangle(mask, (round(x1*sx), round(y1*sy)),
                  (round(x2*sx), round(y2*sy)), 255, -1)

# Isolate the concentric neon rings as a transparent overlay.
cx, cy = round(337*sx), round(380*sy)
yy, xx = np.ogrid[:h, :w]
radius = np.sqrt(((xx-cx)/sx)**2 + ((yy-cy)/sy)**2)
ring_zone = (radius >= 112) & (radius <= 210)
hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)
sat = hsv[:, :, 1].astype(np.float32)
val = hsv[:, :, 2].astype(np.float32)
# Favor cyan/blue/violet luminous strokes; suppress the dark central face and shadows.
hue = hsv[:, :, 0]
hue_ok = (hue <= 145) | (hue >= 150)
strength = np.clip((sat - 24) / 105, 0, 1) * np.clip((val - 28) / 150, 0, 1)
strength *= ring_zone & hue_ok
alpha = (strength * 235).astype(np.uint8)
# Keep only the ring strokes; remove isolated screenshot text/icon fragments.
alpha = cv2.GaussianBlur(alpha, (3, 3), 0.6)
rgba = cv2.cvtColor(src, cv2.COLOR_BGR2RGBA)
rgba[:, :, 3] = alpha
Image.fromarray(rgba).save(OUT / "power_rings.png")

# Mask all foreground UI. Inpainting reconstructs the smooth wallpaper behind it.
mask = np.zeros((h, w), dtype=np.uint8)
box(mask, 0, 0, 672, 66)              # status bar
box(mask, 0, 78, 105, 158)            # settings control
box(mask, 565, 78, 672, 158)          # add control
cv2.circle(mask, (cx, cy), round(220*min(sx, sy)), 255, -1)  # button + rings
box(mask, 0, 180, 16, 410)            # edge handle
box(mask, 20, 575, 655, 650)          # section labels
box(mask, 12, 645, 660, 1440)         # subscription and server cards
box(mask, 0, 1390, 672, 1440)         # navigation bar
# Restore no source UI into the background; ring overlay is a separate layer.
background = cv2.inpaint(src, mask, 25, cv2.INPAINT_TELEA)
# Slightly soften only the reconstructed regions to hide inpainting seams.
soft = cv2.GaussianBlur(background, (0, 0), 5)
background = np.where(mask[:, :, None] > 0, soft, background)
Image.fromarray(cv2.cvtColor(background, cv2.COLOR_BGR2RGB)).save(OUT / "background.png")

bg = Image.open(OUT / "background.png").convert("RGBA")
rings = Image.open(OUT / "power_rings.png").convert("RGBA")
preview = Image.alpha_composite(bg, rings)
preview.save(OUT / "preview.png")
meta = {
    "source": SOURCE.name, "width": w, "height": h,
    "layers": ["background.png", "power_rings.png"],
    "note": "First-pass extraction for visual review only; not wired into the APK."
}
(OUT / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
print(f"Generated preview asset pack at {OUT} ({w}x{h})")
