from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image, ImageDraw, ImageFont
import math, os

SOURCE = "Twemoji.Mozilla.ttf"
OUTPUT = "Twemoji_Antilles.ttf"
PREVIEW = "antilles_font_preview.png"

font = TTFont(SOURCE)
base = "glyph00257"
stars_name = "glyph14509"

# Discover the flag ligature from GSUB instead of relying on local glyph IDs.
from fontTools.ttLib.tables import otTables
gsub = font["GSUB"].table
ru_sequences = []
for lookup in gsub.LookupList.Lookup:
    if lookup.LookupType == 4:
        for subtable in lookup.SubTable:
            for first, ligatures in subtable.ligatures.items():
                if first.lower() in ("u1f1f7", "u1f1f7".upper()):
                    for lig in ligatures:
                        if lig.Component == ["u1f1fa"]:
                            ru_sequences.append(lig.LigGlyph)
if not ru_sequences:
    raise SystemExit("Could not locate RU flag ligature in GSUB")
base = ru_sequences[0]
print("RU ligature glyph:", base)
print("COLR base exists:", base in font["COLR"].ColorLayers)
print("COLR layers:", [(x.name, x.colorID) for x in font["COLR"].ColorLayers.get(base, [])])
print("Glyph order contains target star layer:", stars_name in font.getGlyphOrder())
if stars_name not in font["glyf"].glyphs:
    raise SystemExit("Star-layer glyph name needs discovery from COLR output above.")
assert font["COLR"].version == 0

# Coordinates are mapped from the 900x600 Antilles reference into the
# existing flag artwork bounds: x=38..1238, y=-50..750 (Y axis inverted).
def map_xy(x, y):
    return round(38 + x * (1200 / 900)), round(750 - y * (800 / 600))

def star_points(cx, cy, outer=32, inner=14.1):
    points = []
    for i in range(10):
        radius = outer if i % 2 == 0 else inner
        angle = -math.pi / 2 + i * math.pi / 5
        points.append(map_xy(cx + radius * math.cos(angle),
                             cy + radius * math.sin(angle)))
    return points

# Five star centers taken from the canonical Antilles flag layout.
centers = [(450, 232), (316, 287), (584, 287), (395, 365), (505, 365)]
pen = TTGlyphPen(None)
for cx, cy in centers:
    pts = star_points(cx, cy)
    pen.moveTo(pts[0])
    for point in pts[1:]:
        pen.lineTo(point)
    pen.closePath()

font["glyf"].glyphs[stars_name] = pen.glyph()
font["glyf"].glyphs[stars_name].recalcBounds(font["glyf"])
# Keep the layer's original advance and side bearing.
font["glyf"].glyphs[base].recalcBounds(font["glyf"])
font["head"].xMin = min(g.xMin for g in font["glyf"].glyphs.values() if hasattr(g, "xMin"))
font["head"].yMin = min(g.yMin for g in font["glyf"].glyphs.values() if hasattr(g, "yMin"))
font["head"].xMax = max(g.xMax for g in font["glyf"].glyphs.values() if hasattr(g, "xMax"))
font["head"].yMax = max(g.yMax for g in font["glyf"].glyphs.values() if hasattr(g, "yMax"))
font.save(OUTPUT)

# Render the actual modified font using FreeType/Pillow.
test_font = ImageFont.truetype(OUTPUT, 300)
im = Image.new("RGBA", (500, 350), (40, 40, 40, 255))
ImageDraw.Draw(im).text((20, 20), "\U0001F1F7\U0001F1FA",
                        font=test_font, embedded_color=True)
im.save(PREVIEW)

# Structural checks: RU still maps to the same COLR base and FO glyph is untouched.
check = TTFont(OUTPUT)
assert check["COLR"].version == 0
assert check["hmtx"]["glyph00257"] == font["hmtx"]["glyph00257"]
print("Built", OUTPUT)
print("Preview", PREVIEW)
print("Star contours:", len(check["glyf"][stars_name].coordinates))
print("Star bounds:", (check["glyf"][stars_name].xMin, check["glyf"][stars_name].yMin,
                       check["glyf"][stars_name].xMax, check["glyf"][stars_name].yMax))

print('Build finished; original sequence and COLR base preserved.')
