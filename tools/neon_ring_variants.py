#!/usr/bin/env python3
"""Create a clean, square, colour-faithful Neon ring comparison.

Every panel uses the original transparent PNG at the same aspect ratio and
scale. No screenshot crop, no centre-button crop, no radial warping, and no
reconstruction from grayscale masks. Only the alpha of the outer halo is
attenuated for the three comparison strengths; source RGB colours stay intact.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "neon_rings_ref.png"
OUTPUT = ROOT / "neon_ring_ui_variants.png"
if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

src = Image.open(SOURCE).convert("RGBA")
if src.width != src.height:
    raise ValueError(f"Expected square source ring, got {src.size}")

SIZE = 400
BG = (5, 9, 20, 255)
CARD = (10, 17, 34, 255)
ring = src.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
arr = np.asarray(ring, dtype=np.uint8).copy()
alpha = arr[..., 3].astype(np.float32)
h, w = alpha.shape
yy, xx = np.mgrid[:h, :w]
radius = np.sqrt((xx - (w - 1) / 2.0) ** 2 + (yy - (h - 1) / 2.0) ** 2)
radius /= min(w, h) / 2.0

# Fade only the outer haze/particle region. The bright main ring and its
# cyan -> blue -> violet RGB values remain untouched in every variant.
t = np.clip((radius - 0.365) / (0.505 - 0.365), 0.0, 1.0)
outer_mask = t * t * (3.0 - 2.0 * t)
variants = [
    ("ORIGINAL", 1.00),
    ("SOFT HALO", 0.30),
    ("BALANCED HALO", 0.62),
    ("FULL HALO", 1.00),
]

board = Image.new("RGBA", (1840, 690), BG)
draw = ImageDraw.Draw(board)
try:
    title_font = ImageFont.truetype("DejaVuSans.ttf", 30)
    label_font = ImageFont.truetype("DejaVuSans.ttf", 23)
    note_font = ImageFont.truetype("DejaVuSans.ttf", 16)
except OSError:
    title_font = label_font = note_font = ImageFont.load_default()

draw.text((42, 24), "NEON RING — COLOUR & HALO COMPARISON", font=title_font,
          fill=(235, 244, 255, 255))
draw.text((42, 68), "Same circular geometry and source RGB in every panel. Only outer halo opacity changes.",
          font=note_font, fill=(155, 181, 210, 255))

card_w, card_h = 420, 530
start_x, gap, top = 40, 35, 125
for idx, (label, strength) in enumerate(variants):
    x = start_x + idx * (card_w + gap)
    draw.rounded_rectangle((x, top, x + card_w, top + card_h), radius=20,
                           fill=CARD, outline=(43, 61, 91, 255), width=2)
    draw.text((x + 22, top + 22), label, font=label_font, fill=(228, 239, 252, 255))

    panel = arr.copy()
    if idx != 0:
        factor = 1.0 - (1.0 - strength) * outer_mask
        panel[..., 3] = np.clip(alpha * factor, 0, 255).astype(np.uint8)
    ring_variant = Image.fromarray(panel, "RGBA")
    # All panels use exactly the same 400x400 image, centred without distortion.
    board.alpha_composite(ring_variant, (x + 10, top + 82))

    draw.text((x + 22, top + 495), "RGB: original cyan / blue / violet",
              font=note_font, fill=(135, 190, 225, 255))
    if idx == 0:
        draw.text((x + 22, top + 520 - 22), "Unmodified source PNG",
                  font=note_font, fill=(135, 160, 190, 255))
    else:
        draw.text((x + 22, top + 520 - 22), f"Outer halo opacity: {strength:.0%}",
                  font=note_font, fill=(135, 160, 190, 255))

board.convert("RGB").save(OUTPUT, quality=97)
print(f"Created {OUTPUT} ({board.width}x{board.height}); source ring is square and RGB-preserving.")
