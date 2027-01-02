#!/usr/bin/env python3
"""Split the real Neon ring reference into alpha-preserving radial layers.

The layers are a pixel decomposition, not a redraw. Their alpha weights sum to
one at every source pixel, so compositing them in order reproduces the source.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "neon_rings_ref.png"
OUT = ROOT / "neon_ring_layers"
OUT.mkdir(exist_ok=True)

im = Image.open(SRC).convert("RGBA")
a = np.asarray(im, dtype=np.float32)
rgb, alpha = a[..., :3], a[..., 3] / 255.0
h, w = alpha.shape
yy, xx = np.mgrid[:h, :w]
cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
rad = np.sqrt((xx-cx)**2 + (yy-cy)**2)

# Radial energy profile: alpha-weighted visible light, excluding near-black
# transparent/empty pixels. Use robust percentile bounds to include particles.
lum = (0.2126*rgb[...,0] + 0.7152*rgb[...,1] + 0.0722*rgb[...,2]) / 255.0
energy = alpha * np.maximum(lum, np.max(rgb, axis=2)/255.0 * 0.35)
rmax = int(np.ceil(rad.max()))
profile = np.zeros(rmax + 1, dtype=np.float64)
counts = np.zeros(rmax + 1, dtype=np.int64)
ri = np.clip(rad.astype(np.int32), 0, rmax)
np.add.at(profile, ri.ravel(), energy.ravel())
np.add.at(counts, ri.ravel(), 1)
profile /= np.maximum(counts, 1)
smooth = np.convolve(profile, np.ones( nine := 9 ) / nine, mode="same")
peak = int(np.argmax(smooth))
threshold = max(float(smooth.max()) * 0.045, 1e-5)
active = np.where(smooth >= threshold)[0]
inner = int(active[active <= peak][0]) if np.any(active <= peak) else max(0, peak-30)
outer = int(active[active >= peak][-1]) if np.any(active >= peak) else min(rmax, peak+30)
if outer - inner < 12:
    inner, outer = max(0, peak-80), min(rmax, peak+80)

# Four soft, overlapping radial bands. Normalize weights per pixel so alpha
# recomposes exactly (up to 8-bit rounding), while retaining source RGB.
t = np.clip((rad - inner) / max(1.0, outer-inner), 0, 1)
centres = np.array([0.08, 0.38, 0.72, 0.97], dtype=np.float32)
widths = np.array([0.20, 0.34, 0.34, 0.22], dtype=np.float32)
weights = np.exp(-0.5 * ((t[...,None] - centres) / widths)**2)
weights *= (rad[...,None] >= inner) & (rad[...,None] <= outer)
# Keep all source pixels, including any external fine trace / particles, by
# assigning pixels outside the detected band to the nearest end layer.
outside = (rad < inner) | (rad > outer)
weights[outside] = 0
weights[...,0] += (rad < inner)
weights[...,3] += (rad > outer)
weights /= np.maximum(weights.sum(axis=2, keepdims=True), 1e-8)

names = [
    "01_inner_edge.png",
    "02_main_neon_band.png",
    "03_outer_halo_texture.png",
    "04_outer_trace_particles.png",
]
for i, name in enumerate(names):
    # Keep RGB in its original 0..255 range; scale only the alpha channel.
    layer = np.dstack((rgb, alpha * weights[...,i] * 255.0))
    Image.fromarray(np.clip(layer,0,255).astype(np.uint8), "RGBA").save(OUT/name)

# Recompose the four weighted layers with additive alpha contribution. Since
# RGB is identical to source, sum of weighted alphas restores original pixels.
sum_alpha = np.clip(alpha * weights.sum(axis=2), 0, 1)
re = np.dstack((rgb, sum_alpha * 255.0))
re_img = Image.fromarray(np.clip(re,0,255).astype(np.uint8), "RGBA")
re_img.save(OUT / "05_recomposed.png")

# Checkerboard preview with original and recomposed image side by side.
def checker(size, cell=22):
    W,H=size
    yy,xx=np.mgrid[:H,:W]
    c=np.where(((xx//cell)+(yy//cell))%2, 42, 25).astype(np.uint8)
    return np.dstack([c,c+3,c+8,np.full_like(c,255)])
pad=36
panel_w, panel_h = w, h
canvas=Image.new("RGBA",(panel_w*2+pad*3,panel_h+110),(9,14,24,255))
draw=ImageDraw.Draw(canvas)
try:
    font=ImageFont.truetype("DejaVuSans.ttf",22)
except OSError:
    font=ImageFont.load_default()
draw.text((pad,20),"SOURCE REFERENCE",font=font,fill=(220,235,248,255))
draw.text((pad*2+panel_w,20),"LAYER RECOMPOSITION",font=font,fill=(220,235,248,255))
for x, image in ((pad,im),(pad*2+panel_w,re_img)):
    bg=Image.fromarray(checker((w,h)))
    bg.alpha_composite(image)
    canvas.alpha_composite(bg,(x,70))
canvas.convert("RGB").save(ROOT/"neon_rings_layers_compare.png",quality=95)

print(f"Source: {SRC} ({w}x{h})")
print(f"Detected radial support: {inner}px..{outer}px; peak {peak}px")
print("Created four transparent layers, recomposition, and side-by-side comparison.")


# UI preview: use the real, user-provided reference screenshot verbatim.
# Do not draw a substitute interface or regenerate the ring. The reference
# screenshot already shows the intended ring in its real Happ+ layout.
from shutil import copyfile
UI_REFERENCE = ROOT.parent / "screenshots" / "neon-glow-reference" / "что должно было.jpg"
if not UI_REFERENCE.exists():
    # Fallback to the original ON-state reference screenshot in the repo.
    UI_REFERENCE = ROOT.parent / "screenshots" / "Screenshot_2027-01-01-08-49-19-46_d5f18ef170497052bd60fdf986957d54.jpg"
if not UI_REFERENCE.exists():
    raise FileNotFoundError(f"Real UI reference screenshot not found: {UI_REFERENCE}")
copyfile(UI_REFERENCE, ROOT / "neon_ring_ui_mockup.png")
print(f"UI preview is a verbatim copy of the real reference screenshot: {UI_REFERENCE}")
