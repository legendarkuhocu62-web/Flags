#!/usr/bin/env python3
"""Build a full Neon light-composition mockup from the real ring artwork."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "neon_rings_ref.png"
OUT = ROOT / "neon_full_light_composition.png"
if not SRC.is_file():
    raise FileNotFoundError(SRC)

S = 2
W, H = 672, 690
w, h = W*S, H*S
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
xx /= S
yy /= S

# Deep navy base with two broad, low-frequency colour fields.
base = np.zeros((h, w, 3), dtype=np.float32)
base[:] = (4, 8, 21)
def radial(cx, cy, rx, ry, colour, power=1.65):
    d = np.sqrt(((xx-cx)/rx)**2 + ((yy-cy)/ry)**2)
    a = np.clip(1.0-d, 0, 1) ** power
    return a[..., None] * np.array(colour, dtype=np.float32)
base += radial(205, 290, 330, 330, (0, 82, 112), 1.8)
base += radial(490, 285, 320, 340, (65, 20, 105), 1.8)
base += radial(335, 300, 235, 230, (15, 23, 75), 1.35)
base = np.clip(base, 0, 255).astype(np.uint8)
canvas = Image.fromarray(base, "RGB").convert("RGBA")

# A second, softer inner light field: this is deliberately underneath the ring
# and button, so the hollow centre is not an empty black cut-out.
inner = np.zeros((h, w, 4), dtype=np.uint8)
for cx, cy, rx, ry, col, peak in [
    (265, 300, 190, 185, (20, 195, 235), 68),
    (405, 300, 185, 190, (130, 55, 225), 58),
    (335, 300, 135, 145, (25, 55, 135), 35),
]:
    d = np.sqrt(((xx-cx)/rx)**2 + ((yy-cy)/ry)**2)
    a = np.clip(1-d, 0, 1)**1.8 * peak
    layer = np.zeros_like(inner)
    layer[..., :3] = col
    layer[..., 3] = a.astype(np.uint8)
    inner = np.maximum(inner, layer)
inner_img = Image.fromarray(inner, "RGBA").filter(ImageFilter.GaussianBlur(34*S))
canvas = Image.alpha_composite(canvas, inner_img)

# The reference ring is used unchanged, only scaled uniformly.
ring = Image.open(SRC).convert("RGBA")
ring_size = 458*S
ring = ring.resize((ring_size, ring_size), Image.Resampling.LANCZOS)
# Add a broad colour halo behind the unchanged original ring.
halo = ring.filter(ImageFilter.GaussianBlur(28*S))
ha = halo.getchannel("A").point(lambda v: int(v*0.52))
halo.putalpha(ha)
rx = (w-ring_size)//2
ry = 70*S
canvas.alpha_composite(halo, (rx, ry))
canvas.alpha_composite(ring, (rx, ry))

# Central dark glass button with a cyan-violet radial reflection and its own bloom.
button_d = 92*S
button = Image.new("RGBA", (button_d, button_d), (0,0,0,0))
ba = np.zeros((button_d, button_d, 4), dtype=np.uint8)
by, bx = np.mgrid[0:button_d, 0:button_d]
dist = np.sqrt((bx-button_d/2)**2 + (by-button_d/2)**2)/(button_d/2)
ba[...,0] = 9; ba[...,1] = 17; ba[...,2] = 42
ba[...,3] = np.where(dist <= 1, 245, 0).astype(np.uint8)
button = Image.fromarray(ba, "RGBA")
bd = ImageDraw.Draw(button)
bd.ellipse((2*S,2*S,button_d-2*S,button_d-2*S), outline=(58,174,225,95), width=2*S)
button = button.filter(ImageFilter.GaussianBlur(0.35*S))
bcx, bcy = W//2, 286
# glow under the glyph
glyph_glow = Image.new("RGBA", (w,h), (0,0,0,0))
gd = ImageDraw.Draw(glyph_glow)
gx, gy = bcx*S, (bcy-3)*S
gd.ellipse((gx-25*S,gy-25*S,gx+25*S,gy+25*S), fill=(24,220,255,170))
glyph_glow = glyph_glow.filter(ImageFilter.GaussianBlur(20*S))
canvas = Image.alpha_composite(canvas, glyph_glow)
canvas.alpha_composite(button, ((w-button_d)//2, bcy*S-button_d//2))

# Draw a clean, cyan power glyph with a visible but controlled light aura.
glyph = Image.new("RGBA", (w,h), (0,0,0,0))
g = ImageDraw.Draw(glyph)
cx, cy = bcx*S, (bcy-2)*S
g.arc((cx-15*S,cy-15*S,cx+15*S,cy+15*S), start=42, end=318,
      fill=(54,235,255,255), width=4*S)
g.line((cx,cy-21*S,cx,cy-1*S), fill=(54,235,255,255), width=4*S)
blur = glyph.filter(ImageFilter.GaussianBlur(8*S))
blur.putalpha(blur.getchannel("A").point(lambda v:int(v*0.9)))
canvas = Image.alpha_composite(canvas, blur)
canvas = Image.alpha_composite(canvas, glyph)

# Status and timer receive a restrained cyan-blue text bloom, like the reference.
try:
    font = ImageFont.truetype("DejaVuSans.ttf", 21*S)
    timer_font = ImageFont.truetype("DejaVuSans.ttf", 22*S)
except OSError:
    font = timer_font = ImageFont.load_default()
def glowing_text(text, y, fnt, fill, glow, xcenter):
    layer = Image.new("RGBA", (w,h), (0,0,0,0))
    d = ImageDraw.Draw(layer)
    box = d.textbbox((0,0), text, font=fnt, stroke_width=0)
    x = xcenter*S-(box[2]-box[0])//2
    d.text((x,y*S), text, font=fnt, fill=fill)
    haze = layer.filter(ImageFilter.GaussianBlur(9*S))
    haze.putalpha(haze.getchannel("A").point(lambda v:int(v*0.42)))
    global canvas
    canvas = Image.alpha_composite(canvas, haze)
    canvas = Image.alpha_composite(canvas, layer)
glowing_text("ПОДКЛЮЧЕН", 350, font, (96,220,246,255), (40,180,255), W//2)
glowing_text("00:00:07", 389, timer_font, (126,213,247,255), (40,150,255), W//2)

# A restrained vignette keeps attention on the complete light composition.
arr = np.asarray(canvas.convert("RGB"), dtype=np.float32).copy()
vd = np.sqrt(((xx-W/2)/(W*0.72))**2 + ((yy-H*0.43)/(H*0.78))**2)
v = np.clip(1-0.18*np.clip(vd,0,1.4)**1.5, 0.78, 1)
arr *= v[...,None]
Image.fromarray(np.clip(arr,0,255).astype(np.uint8), "RGB").save(OUT, quality=96)
print(f"Created {OUT} ({W}x{H}); background, inner fill, ring, button and labels are separate compositing layers.")
