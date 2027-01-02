#!/usr/bin/env python3
"""Create a reference-faithful Neon target board using the real phone screenshot."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "screenshots" / "neon-glow-reference" / "что должно было.jpg"
OUT = ROOT / "tools" / "neon_reference_target_board.png"
if not SOURCE.is_file():
    raise FileNotFoundError(SOURCE)

ref = Image.open(SOURCE).convert("RGB")
# The reference itself is the source of truth: do not redraw, recolour or
# approximate its ring, button, icon, glow, typography or screen geometry.
W, H = 1420, 1540
board = Image.new("RGB", (W, H), (5, 9, 22))
draw = ImageDraw.Draw(board)
try:
    title = ImageFont.truetype("DejaVuSans.ttf", 34)
    sub = ImageFont.truetype("DejaVuSans.ttf", 18)
    label = ImageFont.truetype("DejaVuSans.ttf", 22)
    note = ImageFont.truetype("DejaVuSans.ttf", 17)
except OSError:
    title = sub = label = note = ImageFont.load_default()

draw.text((48, 34), "NEON — REFERENCE-LOCKED TARGET", font=title, fill=(235,244,255))
draw.text((50, 84), "Real reference pixels • geometry and glow are not invented", font=sub, fill=(145,177,210))

# Full phone screenshot, fitted without cropping.
left_x, top_y = 48, 142
left_w = 610
scale = left_w / ref.width
left_h = round(ref.height * scale)
full = ref.resize((left_w, left_h), Image.Resampling.LANCZOS)
board.paste(full, (left_x, top_y))
draw.rounded_rectangle((left_x-2, top_y-2, left_x+left_w+2, top_y+left_h+2),
                       radius=12, outline=(62,83,120), width=2)
draw.text((left_x, top_y+left_h+18), "FULL SCREEN — ORIGINAL LAYOUT", font=label, fill=(216,231,250))

# Exact crop of the reference hero area; this exposes the real outer haze,
# inner fill, button bloom, power glyph and status positioning at larger scale.
# Coordinates are relative to the 672x1536 reference screenshot.
hero = ref.crop((105, 155, 565, 585))
right_x, right_y, right_w = 720, 185, 650
hero_h = round(hero.height * right_w / hero.width)
hero_big = hero.resize((right_w, hero_h), Image.Resampling.LANCZOS)
# A neutral dark panel only frames the crop; the pixels inside remain original.
panel = Image.new("RGB", (right_w+28, hero_h+28), (7,12,28))
panel.paste(hero_big, (14,14))
board.paste(panel, (right_x, right_y))
draw.rounded_rectangle((right_x, right_y, right_x+right_w+28, right_y+hero_h+28),
                       radius=18, outline=(62,83,120), width=2)
draw.text((right_x, right_y-42), "HERO DETAIL — EXACT REFERENCE CROP", font=label, fill=(216,231,250))

notes_y = right_y + hero_h + 62
draw.text((right_x, notes_y), "Preserve these relationships:", font=label, fill=(230,240,255))
items = [
    "• broad cyan-to-violet ambient light behind the rings",
    "• three concentric rings with distinct brightness levels",
    "• coloured light remains visible inside the inner ring",
    "• power glyph has its own cyan bloom",
    "• button, status and timer keep the reference proportions",
]
for i, line in enumerate(items):
    draw.text((right_x, notes_y+42+i*38), line, font=note, fill=(166,194,225))

board.save(OUT, quality=96)
print(f"Created {OUT} from {SOURCE}; reference pixels preserved in both views.")
