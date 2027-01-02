#!/usr/bin/env python3
"""Extract independent Neon artwork layers from the original Happ screenshot.

This is an inspection/build asset step only. It never replaces native controls.
"""
from pathlib import Path
import json
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw

source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("тема 1 неон.jpg")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("theme-assets/neon")
out.mkdir(parents=True, exist_ok=True)

src = cv2.imread(str(source), cv2.IMREAD_COLOR)
if src is None:
    raise SystemExit(f"Cannot read reference image: {source}")
h, w = src.shape[:2]
if w < 500 or h < 900:
    raise SystemExit(f"Unexpected reference dimensions: {w}x{h}")

# The reference is a 672x1464 Android screenshot. Keep X/Y scaling independent.
sx, sy = w / 672.0, h / 1464.0
cx, cy = round(337*sx), round(380*sy)
yy, xx = np.ogrid[:h, :w]
radius = np.sqrt(((xx-cx)/sx)**2 + ((yy-cy)/sy)**2)

def crop(name, x1, y1, x2, y2):
    xa, ya = round(x1*sx), round(y1*sy)
    xb, yb = round(x2*sx), round(y2*sy)
    Image.fromarray(cv2.cvtColor(src[ya:yb, xa:xb], cv2.COLOR_BGR2RGB)).save(out/name)

# Isolate only the neon strokes in the power-button annulus. The source background
# is deliberately not copied into this transparent layer.
hsv = cv2.cvtColor(src, cv2.COLOR_BGR2HSV)
sat = hsv[:, :, 1].astype(np.float32)
val = hsv[:, :, 2].astype(np.float32)
hue = hsv[:, :, 0]
ring_zone = (radius >= 112.0) & (radius <= 210.0)
# Bright, saturated cyan/blue/violet pixels; suppress the low-contrast wallpaper.
hue_ok = (hue >= 78) & (hue <= 160)
strength = np.clip((sat - 58.0) / 145.0, 0, 1)
strength *= np.clip((val - 48.0) / 165.0, 0, 1)
strength *= ring_zone & hue_ok
alpha = cv2.GaussianBlur(np.clip(strength * 255 * 1.6, 0, 255).astype(np.uint8), (3, 3), 0.65)
rgba = cv2.cvtColor(src, cv2.COLOR_BGR2RGBA)
rgba[:, :, :3] = cv2.cvtColor(src, cv2.COLOR_BGR2RGB)
rgba[:, :, 3] = alpha
Image.fromarray(rgba).save(out/"power_rings.png")

# Opaque dark face inside the inner ring; live Happ power glyph/status stay native.
face_radius = 106.0
dist = np.sqrt(((xx-cx)/sx)**2 + ((yy-cy)/sy)**2)
face_alpha = np.clip((face_radius + 1.0 - dist) * 255.0, 0, 255).astype(np.uint8)
face = np.zeros((h, w, 4), dtype=np.uint8)
face[:, :, :3] = (3, 3, 6)
face[:, :, 3] = face_alpha
Image.fromarray(face).save(out/"power_face.png")

# Export ONLY the transparent neon strokes for the decorative ImageView.
# Do not include the opaque face: Happ draws the live power glyph and connected
# state/timer in its own views above the native button surface.
ring_img = Image.open(out/"power_rings.png").convert("RGBA")
half = round(218 * min(sx, sy))
power_button = ring_img.crop((cx-half, cy-half, cx+half, cy+half))
power_button.save(out/"power_button.png")

# Reconstruct the wallpaper only where foreground controls obscure it.
mask = np.zeros((h, w), dtype=np.uint8)
def box(x1, y1, x2, y2):
    cv2.rectangle(mask, (round(x1*sx), round(y1*sy)),
                  (round(x2*sx), round(y2*sy)), 255, -1)
box(0, 0, 672, 66)
box(0, 78, 105, 158)
box(565, 78, 672, 158)
cv2.circle(mask, (cx, cy), round(220*min(sx, sy)), 255, -1)
box(0, 180, 16, 410)
box(20, 575, 655, 650)
box(12, 645, 660, 1440)
box(0, 1390, 672, 1464)
background = cv2.inpaint(src, mask, 25, cv2.INPAINT_TELEA)
background = np.where(mask[:, :, None] > 0,
                      cv2.GaussianBlur(background, (0, 0), 5), background)

# Reintroduce the reference's low-frequency ambient light without baking its
# ring strokes, power glyph or status text into the wallpaper. A heavy blur of
# the upper hero region turns those details into broad cyan/blue/violet light.
hero_bottom = min(h, round(610*sy))
hero = src[:hero_bottom].copy()
ambient = cv2.GaussianBlur(hero, (0, 0), sigmaX=round(48*min(sx, sy)),
                           sigmaY=round(48*min(sx, sy)))
# Keep the ambient field restrained and blend it only into the upper screen;
# the lower cards retain their original dark wallpaper and native contrast.
ambient_strength = 0.34
background[:hero_bottom] = cv2.addWeighted(
    background[:hero_bottom], 1.0-ambient_strength,
    ambient, ambient_strength, 0)
Image.fromarray(cv2.cvtColor(background, cv2.COLOR_BGR2RGB)).save(out/"background.png")

# Reference crops are retained for accurate manual reconstruction of the other UI layers.
crop("crop_top_controls.png", 0, 55, 672, 190)
crop("crop_power_button.png", 105, 145, 570, 620)
crop("crop_section_header.png", 0, 545, 672, 690)
crop("crop_subscription_cards.png", 0, 630, 672, 1050)
crop("crop_server_cards.png", 0, 900, 672, 1440)

# Clean card shells, preserving native text, flags, status and click targets.
shells = Image.new("RGBA", (round(672*sx), round(510*sy)), (0, 0, 0, 0))
rows = [(935, 1022), (1032, 1118), (1129, 1215), (1225, 1312), (1322, 1409)]
shell_meta = []
for index, (top, bottom) in enumerate(rows, 1):
    x1, x2 = round(19*sx), round(653*sx)
    y1, y2 = round(top*sy), round(bottom*sy)
    # Sample the clean inner-right edge, away from country flags and labels.
    # The old left-edge sample overlapped the flag and produced brown card fills.
    sample = src[y1+round(12*sy):y2-round(12*sy),
                 x2-round(18*sx):x2-round(8*sx)]
    if sample.size == 0:
        raise SystemExit(f"Empty card color sample for row {index}")
    # OpenCV reads BGR; Pillow draws RGB.
    fill = tuple(int(v) for v in np.median(sample.reshape(-1, 3), axis=0)[::-1])
    border_sample = np.concatenate([
        src[y1:y1+round(3*sy), x1+round(30*sx):x2-round(30*sx)].reshape(-1, 3),
        src[y2-round(3*sy):y2, x1+round(30*sx):x2-round(30*sx)].reshape(-1, 3)
    ])
    # Convert the sampled OpenCV BGR color before passing it to Pillow.
    border = tuple(int(v) for v in np.median(border_sample, axis=0)[::-1])
    local = Image.new("RGBA", shells.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(local)
    ly1, ly2 = y1-round(900*sy), y2-round(900*sy)
    draw.rounded_rectangle((x1, ly1, x2, ly2), radius=round(17*min(sx, sy)),
                           fill=(*fill, 245), outline=(*border, 255),
                           width=max(1, round(2*min(sx, sy))))
    shells = Image.alpha_composite(shells, local)
    shell_meta.append({"index": index, "source_bounds": [19, top, 653, bottom],
                       "fill_bgr": list(fill), "border_bgr": list(border)})
shells.save(out/"server_card_shells.png")

# Export the five individual card shells as standalone transparent assets.
# These are stretched only to each native row container; text and click targets
# remain the original Happ views.
for index, (top, bottom) in enumerate(rows, 1):
    y1 = round((top - 900)*sy)
    y2 = round((bottom - 900)*sy)
    x1, x2 = round(19*sx), round(653*sx)
    shells.crop((x1, y1, x2, y2)).save(out/f"server_card_{index}.png")

# Extract the native subscription card as a background-only shell. The
# text, refresh/ping/menu buttons, quota and expiry remain live Happ views.
sub_x1, sub_x2 = round(19*sx), round(653*sx)
sub_y1, sub_y2 = round(656*sy), round(807*sy)
sub_fill_sample = src[sub_y1+round(60*sy):sub_y1+round(80*sy),
                      sub_x2-round(18*sx):sub_x2-round(8*sx)]
sub_border_sample = src[sub_y1:sub_y1+round(3*sy),
                        sub_x1+round(30*sx):sub_x2-round(30*sx)]
sub_divider_sample = src[sub_y1+round(99*sy):sub_y1+round(102*sy),
                         sub_x1+round(30*sx):sub_x2-round(30*sx)]
if not sub_fill_sample.size or not sub_border_sample.size or not sub_divider_sample.size:
    raise SystemExit("Empty subscription card color sample")
sub_fill = tuple(int(v) for v in np.median(sub_fill_sample.reshape(-1, 3), axis=0)[::-1])
sub_border = tuple(int(v) for v in np.median(sub_border_sample.reshape(-1, 3), axis=0)[::-1])
sub_divider = tuple(int(v) for v in np.median(sub_divider_sample.reshape(-1, 3), axis=0)[::-1])
sub_w, sub_h = sub_x2-sub_x1, sub_y2-sub_y1
subscription = Image.new("RGBA", (sub_w, sub_h), (0, 0, 0, 0))
sub_draw = ImageDraw.Draw(subscription)
sub_draw.rounded_rectangle(
    (0, 0, sub_w-1, sub_h-1),
    radius=round(17*min(sx, sy)),
    fill=(*sub_fill, 245),
    outline=(*sub_border, 255),
    width=max(1, round(2*min(sx, sy)))
)
divider_y = round(99*sy)
sub_draw.line((round(20*sx), divider_y, sub_w-round(20*sx), divider_y),
              fill=(*sub_divider, 255), width=max(1, round(1*min(sx, sy))))
subscription.save(out/"subscription_card.png")


# Diagnostic composite; not an app overlay and not a substitute for live controls.
bg = Image.open(out/"background.png").convert("RGBA")
preview = Image.alpha_composite(bg, Image.open(out/"power_face.png").convert("RGBA"))
preview = Image.alpha_composite(preview, ring_img)
preview.save(out/"preview.png")
meta = {
    "source": source.name, "width": w, "height": h,
    "center_672x1464": [337, 380],
    "layers": ["background.png", "power_face.png", "power_rings.png",
               "power_button.png (transparent rings only)", "power_face.png (diagnostic only)", "server_card_shells.png", "subscription_card.png"],
    "reference_crops": ["crop_top_controls.png", "crop_power_button.png",
                        "crop_section_header.png", "crop_subscription_cards.png",
                        "crop_server_cards.png"],
    "server_card_shells": shell_meta,
    "note": "Artwork layers only. All controls, labels, flags and connection state remain native Happ views."
}
(out/"metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2)+"\n")
print(f"Extracted Neon reference layers: {w}x{h} -> {out}")
