#!/usr/bin/env python3
"""Create a colour-faithful comparison of the Neon ring with visible halos."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "neon_rings_ref.png"
OUTPUT = ROOT / "neon_ring_ui_variants.png"
if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

src = Image.open(SOURCE).convert("RGBA")
if src.width != src.height:
    raise ValueError(f"Expected square source ring, got {src.size}")

SIZE = 400
BG = (3, 7, 18, 255)
CARD = (8, 14, 30, 255)
ring = src.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
# Make a broad, soft halo from the actual coloured source ring. Blur the
# colour and alpha together, then keep the original crisp ring above it.
blurred = ring.filter(ImageFilter.GaussianBlur(radius=23))
blur_arr = np.asarray(blurred, dtype=np.uint8).copy()
blur_alpha = blur_arr[..., 3].astype(np.float32)
variants = [
    ("NO ADDED GLOW", 0.00),
    ("SOFT GLOW", 0.42),
    ("BALANCED GLOW", 0.78),
    ("STRONG GLOW", 1.35),
]

board = Image.new("RGBA", (1840, 690), BG)
draw = ImageDraw.Draw(board)
try:
    title_font = ImageFont.truetype("DejaVuSans.ttf", 30)
    label_font = ImageFont.truetype("DejaVuSans.ttf", 23)
    note_font = ImageFont.truetype("DejaVuSans.ttf", 16)
except OSError:
    title_font = label_font = note_font = ImageFont.load_default()

draw.text((42, 24), "NEON RING — REAL HALO COMPARISON", font=title_font,
          fill=(235, 244, 255, 255))
draw.text((42, 68), "Same source ring, same size and geometry. A blurred colour halo is added behind it.",
          font=note_font, fill=(155, 181, 210, 255))

card_w, card_h = 420, 530
start_x, gap, top = 40, 35, 125
for idx, (label, strength) in enumerate(variants):
    x = start_x + idx * (card_w + gap)
    draw.rounded_rectangle((x, top, x + card_w, top + card_h), radius=20,
                           fill=CARD, outline=(43, 61, 91, 255), width=2)
    draw.text((x + 22, top + 22), label, font=label_font, fill=(228, 239, 252, 255))

    if strength > 0:
        glow = blur_arr.copy()
        glow[..., 3] = np.clip(blur_alpha * strength, 0, 255).astype(np.uint8)
        composed = Image.alpha_composite(Image.fromarray(glow, "RGBA"), ring)
    else:
        composed = ring
    board.alpha_composite(composed, (x + 10, top + 82))

    footer = "Original source only" if strength == 0 else f"Blur halo strength: {strength:.0%}"
    draw.text((x + 22, top + 500), footer, font=note_font,
              fill=(145, 190, 225, 255))

board.convert("RGB").save(OUTPUT, quality=97)
print(f"Created {OUTPUT} ({board.width}x{board.height}); added halo is behind the unchanged source ring.")
