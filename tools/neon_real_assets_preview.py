#!/usr/bin/env python3
"""Render a Neon preview from the exact assets generated for the APK patcher.

The upper hero is reconstructed from background.png + power_button.png +
the same XML-derived button layers. The rest of the phone screen is retained
from the source screenshot as context; this is not a resized screenshot.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "тема 1 неон.jpg"
ASSETS = ROOT / "theme-assets" / "neon"
OUT = ROOT / "tools" / "neon_real_assets_preview.png"

required = [SOURCE, ASSETS / "background.png", ASSETS / "power_button.png"]
for path in required:
    if not path.is_file():
        raise FileNotFoundError(path)

source = Image.open(SOURCE).convert("RGBA")
background = Image.open(ASSETS / "background.png").convert("RGBA")
ring = Image.open(ASSETS / "power_button.png").convert("RGBA")
W, H = source.size
if background.size != source.size:
    raise SystemExit(f"Background size mismatch: {background.size} != {source.size}")

# Keep the real screenshot for the live/native lower controls, but replace the
# entire hero area with the separately extracted wallpaper layer.
hero_bottom = min(H, round(580 * H / 1464))
canvas = source.copy()
canvas.alpha_composite(background.crop((0, 0, W, hero_bottom)), (0, 0))

# Mirror the actual PNG processing in patch_neon_assets.py.
ring.putalpha(ring.getchannel("A").point(lambda v: min(255, int(v * 1.7))))
rw, rh = ring.size
pad = int(rw * 1.18)
base = Image.new("RGBA", (pad, pad), (0, 0, 0, 0))
base.alpha_composite(ring, ((pad-rw)//2, (pad-rh)//2))
grad = Image.new("RGB", (2, 2))
grad.putdata([(40,235,255), (60,150,255), (60,150,255), (165,60,255)])
grad = grad.resize((pad, pad), Image.Resampling.BILINEAR)
alpha = base.getchannel("A").point(lambda v: 255 if v > 135 else 0)
wide = alpha.filter(ImageFilter.GaussianBlur(pad * 0.055)).point(lambda v: min(85, int(v*1.6)))
tight = alpha.filter(ImageFilter.GaussianBlur(pad * 0.016)).point(lambda v: min(140, int(v*1.35)))
from PIL import ImageChops
light = grad.convert("RGBA")
light.putalpha(ImageChops.screen(wide, tight))
ring_with_halo = Image.alpha_composite(light, base)

# Coordinates are the same source-reference center used by the extractor.
cx, cy = round(337 * W / 672), round(380 * H / 1464)
canvas.alpha_composite(ring_with_halo, (cx-pad//2, cy-pad//2))

# Recreate the actual NeonFace layer-list: dark oval, two radial gradients,
# three low-alpha concentric strokes, and the vector power glyph.
diam = round(150 * W / 393)  # 150dp at the reference screenshot density
if diam < 180:
    diam = 240
face = Image.new("RGBA", (diam, diam), (0,0,0,0))
yy, xx = np.mgrid[0:diam, 0:diam].astype(np.float32)
dist = np.sqrt((xx-diam/2)**2 + (yy-diam/2)**2)
inside = dist <= diam/2
arr = np.zeros((diam, diam, 4), dtype=np.uint8)
arr[..., :3] = (11, 15, 32)
arr[..., 3] = np.where(inside, 245, 0).astype(np.uint8)

def radial(cx0, cy0, radius, colour, peak):
    d = np.sqrt(((xx-cx0*diam)**2 + (yy-cy0*diam)**2)) / radius
    a = np.clip(1.0-d, 0, 1)
    # Approximate Android radial gradient start/center/end alpha stops.
    alpha = np.where(a > 0.5, peak*0.40 + (peak-peak*0.40)*(a-0.5)*2,
                     (peak*0.40)*(a*2))
    alpha = np.clip(alpha, 0, 255).astype(np.uint8)
    layer = np.zeros_like(arr)
    layer[..., :3] = colour
    layer[..., 3] = np.where(inside, alpha, 0).astype(np.uint8)
    return layer

face_img = Image.fromarray(arr, "RGBA")
for layer in (
    radial(0.22, 0.30, diam*0.58, (72,233,255), 96),
    radial(0.78, 0.32, diam*0.58, (140,72,255), 86),
):
    face_img = Image.alpha_composite(face_img, Image.fromarray(layer, "RGBA"))

fd = ImageDraw.Draw(face_img)
for inset, width, colour in (
    (0, 9, (72,233,255,12)),
    (2, 5, (72,233,255,22)),
    (4, 2, (90,184,255,58)),
):
    box = (inset, inset, diam-1-inset, diam-1-inset)
    fd.ellipse(box, outline=colour, width=max(1, round(width*W/672)))

# The native button face sits behind the native power/status views.
canvas.alpha_composite(face_img, (cx-diam//2, cy-diam//2))

# Render the real vector path from neon_power_glyph.xml as a crisp native-view
# stand-in; its bloom is a separate soft layer and does not blur the ring.
glyph = Image.new("RGBA", (W, H), (0,0,0,0))
gd = ImageDraw.Draw(glyph)
gx, gy = cx, cy-round(48*H/1464)
r = round(19*W/672)
# Three vector strokes match neon_power_glyph.xml in the APK patcher.
for stroke, colour in (
    (max(8, round(5.5*W/672)), (72,233,255,24)),
    (max(6, round(3.8*W/672)), (72,233,255,56)),
    (max(3, round(2.0*W/672)), (111,239,255,255)),
):
    gd.line((gx, gy-r, gx, gy+round(1*W/672)), fill=colour, width=stroke)
    gd.arc((gx-r, gy-r, gx+r, gy+r), start=312, end=588,
           fill=colour, width=stroke)
# Add a faint diffuse bloom under the native vector, not over the whole button.
glow = glyph.filter(ImageFilter.GaussianBlur(max(5, round(8*W/672))))
glow.putalpha(glow.getchannel("A").point(lambda v: int(v*0.48)))
canvas = Image.alpha_composite(canvas, glow)
canvas = Image.alpha_composite(canvas, glyph)

try:
    status_font = ImageFont.truetype("DejaVuSans.ttf", round(20*W/672))
    timer_font = ImageFont.truetype("DejaVuSans.ttf", round(21*W/672))
except OSError:
    status_font = timer_font = ImageFont.load_default()

def glowing_text(text, y, font, colour, blur_radius):
    layer = Image.new("RGBA", (W,H), (0,0,0,0))
    draw = ImageDraw.Draw(layer)
    bbox = draw.textbbox((0,0), text, font=font)
    x = cx - (bbox[2]-bbox[0])//2
    draw.text((x, y), text, font=font, fill=colour)
    haze = layer.filter(ImageFilter.GaussianBlur(blur_radius))
    haze.putalpha(haze.getchannel("A").point(lambda v: int(v*0.38)))
    return Image.alpha_composite(haze, layer)

canvas = Image.alpha_composite(canvas, glowing_text("ПОДКЛЮЧЕН", cy+round(4*H/1464), status_font, (104,222,247,255), 5))
canvas = Image.alpha_composite(canvas, glowing_text("00:00:07", cy+round(43*H/1464), timer_font, (126,213,247,255), 5))

canvas.convert("RGB").save(OUT, quality=96)
print(f"Rendered real Neon assets preview: {OUT} ({W}x{H})")
