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

# Opaque black button face, isolated from the screenshot so the native power
# glyph and status text can remain live Android views above this layer.
# Keep the disc just inside the innermost neon ring; antialias only its edge.
face_radius = 106.0
face_distance = np.sqrt(((xx-cx)/sx)**2 + ((yy-cy)/sy)**2)
face_alpha = np.clip((face_radius + 1.0 - face_distance) * 255.0, 0, 255).astype(np.uint8)
face = np.zeros((h, w, 4), dtype=np.uint8)
face[:, :, 0] = 3
face[:, :, 1] = 3
face[:, :, 2] = 6
face[:, :, 3] = face_alpha
Image.fromarray(face, "RGBA").save(OUT / "power_face.png")

# A compact square layer sized for the app's existing btn_power_circle ImageView.
# The live power control remains a separate native view above this artwork.
rings_img = Image.open(OUT / "power_rings.png").convert("RGBA")
face_img = Image.open(OUT / "power_face.png").convert("RGBA")
power_art = Image.alpha_composite(face_img, rings_img)
half = round(218 * min(sx, sy))
power_button = power_art.crop((cx-half, cy-half, cx+half, cy+half))
power_button.save(OUT / "power_button.png")

# Reconstruct wallpaper where the screenshot contains foreground UI.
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

# Untouched crops are retained as evidence for manual segmentation.
crop("crop_top_controls.png", 0, 55, 672, 190)
crop("crop_power_button.png", 105, 145, 570, 620)
crop("crop_section_header.png", 0, 545, 672, 690)
crop("crop_subscription_cards.png", 0, 630, 672, 1050)
crop("crop_server_cards.png", 0, 900, 672, 1395)

# Build clean reusable server-card shells. Text, flags and icons are deliberately
# not copied: each shell is a rounded rectangle sampled from the card's base fill.
# Coordinates are normalized to the supplied Neon reference screenshot.
shells = Image.new("RGBA", (round(672*sx), round(510*sy)), (0, 0, 0, 0))
shell_rows = [(935, 1022), (1032, 1118), (1129, 1215), (1225, 1312), (1322, 1409)]
shell_meta = []
for idx, (top, bottom) in enumerate(shell_rows, 1):
    x1, x2 = round(19*sx), round(653*sx)
    y1, y2 = round(top*sy), round(bottom*sy)
    # Sample clean fill from the left inner margin, away from the title/icon.
    sample = src[y1+round(30*sy):y2-round(20*sy),
                 x1+round(8*sx):x1+round(22*sx)]
    fill = tuple(int(v) for v in np.median(sample.reshape(-1, 3), axis=0))
    # Sample the thin perimeter separately for a subtle native border.
    border_sample = np.concatenate([
        src[y1:y1+round(3*sy), x1+round(30*sx):x2-round(30*sx)].reshape(-1, 3),
        src[y2-round(3*sy):y2, x1+round(30*sx):x2-round(30*sx)].reshape(-1, 3)
    ])
    border = tuple(int(v) for v in np.median(border_sample, axis=0))
    local = Image.new("RGBA", shells.size, (0, 0, 0, 0))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(local)
    ly1, ly2 = y1-round(900*sy), y2-round(900*sy)
    radius_px = round(17*min(sx, sy))
    draw.rounded_rectangle((x1, ly1, x2, ly2), radius=radius_px,
                           fill=(*fill, 245), outline=(*border, 255),
                           width=max(1, round(2*min(sx, sy))))
    shells = Image.alpha_composite(shells, local)
    shell_meta.append({"index": idx, "source_bounds_672x1440": [19, top, 653, bottom],
                       "fill_bgr": list(fill), "border_bgr": list(border)})
shells.save(OUT / "server_card_shells.png")

# Edge diagnostic helps locate card borders and dividers.
gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)
edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 35, 100)
Image.fromarray(cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)).save(OUT / "edge_map.png")

bg = Image.open(OUT / "background.png").convert("RGBA")
rings = Image.open(OUT / "power_rings.png").convert("RGBA")
face_layer = Image.open(OUT / "power_face.png").convert("RGBA")
with_face = Image.alpha_composite(bg, face_layer)
Image.alpha_composite(with_face, rings).save(OUT / "preview.png")
meta = {
    "source": SOURCE.name, "width": w, "height": h,
    "layers": ["background.png", "power_face.png", "power_rings.png", "power_button.png", "server_card_shells.png"],
    "server_card_shells": shell_meta,
    "inspection_crops": ["crop_top_controls.png", "crop_power_button.png",
                         "crop_section_header.png", "crop_subscription_cards.png",
                         "crop_server_cards.png", "edge_map.png"],
    "power_face": {"file": "power_face.png", "center_672x1440": [337, 380], "radius": 106, "fill_rgb": [3, 3, 6], "opaque": True},
    "power_button": {"file": "power_button.png", "size_px": power_button.size, "source_center_672x1440": [337, 380]},
    "note": "Inspection pack only. Power face is an opaque black disc; native glyph/status remain live UI. No APK integration."
}
(OUT / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
print(f"Generated Neon inspection pack at {OUT} ({w}x{h})")
