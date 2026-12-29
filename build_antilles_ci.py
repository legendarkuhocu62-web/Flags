from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables.C_P_A_L_ import Color
from PIL import Image, ImageDraw, ImageFont
import math

SOURCE = "Twemoji.Mozilla.ttf"
OUTPUT = "Twemoji_Antilles.ttf"
PREVIEW = "antilles_font_preview.png"

font = TTFont(SOURCE)
assert font["COLR"].version == 0

# Find the exact regional-indicator sequence RU in GSUB.
ru = []
for lookup in font["GSUB"].table.LookupList.Lookup:
    if lookup.LookupType != 4:
        continue
    for subtable in lookup.SubTable:
        for first, ligatures in subtable.ligatures.items():
            if first.lower() == "u1f1f7":
                for lig in ligatures:
                    if lig.Component == ["u1f1fa"]:
                        ru.append(lig.LigGlyph)
assert len(ru) == 1, f"RU ligature ambiguity: {ru}"
base = ru[0]

# Keep the original Twemoji flag cell bounds and advance.
original_layers = font["COLR"].ColorLayers[base]
xs, ys, xe, ye = 0, 7, 512, 377
advance, lsb = font["hmtx"][base]
print("RU target:", base, "advance:", advance, "old layers:",
      [(x.name, x.colorID) for x in original_layers])

def map_xy(x, y):
    return (round(xs + x * (xe-xs) / 900),
            round(ye - y * (ye-ys) / 600))

def make_star(cx, cy, outer=30, inner=13.2):
    points = []
    for i in range(10):
        radius = outer if i % 2 == 0 else inner
        angle = -math.pi/2 + i*math.pi/5
        points.append(map_xy(cx+radius*math.cos(angle),
                             cy+radius*math.sin(angle)))
    return points

def polygon_glyph(polygons):
    pen = TTGlyphPen(None)
    for points in polygons:
        pen.moveTo(points[0])
        for p in points[1:]:
            pen.lineTo(p)
        pen.closePath()
    return pen.glyph()

# Build a full white field, red vertical stripe, blue horizontal stripe,
# and the five original Antilles stars directly in final font coordinates.
def rect(x0,y0,x1,y1):
    return [map_xy(x0,y0),map_xy(x1,y0),map_xy(x1,y1),map_xy(x0,y1)]

specs = [
    ("antilles_ci_bg", [rect(0,0,900,600)], (255,255,255,255)),
    ("antilles_ci_red", [rect(350,0,550,600)], (29,23,220,255)),
    ("antilles_ci_blue", [rect(0,200,900,400)], (135,42,1,255)),
    ("antilles_ci_stars",
     [make_star(*p) for p in [(450,232),(316,287),(584,287),(395,365),(505,365)]],
     (255,255,255,255)),
]

order = font.getGlyphOrder()
palette = font["CPAL"].palettes[0]
layer_type = type(original_layers[0])
new_layers = []
for offset, (name, polygons, bgra) in enumerate(specs):
    if name not in order:
        order.append(name)
    glyph = polygon_glyph(polygons)
    glyph.recalcBounds(font["glyf"])
    font["glyf"].glyphs[name] = glyph
    font["hmtx"][name] = (advance, lsb)
    color_id = len(palette)
    palette.append(Color(*bgra))
    new_layers.append(layer_type(name, color_id))

font.setGlyphOrder(order)
font["COLR"].ColorLayers[base] = new_layers

# Update global font bounds after adding the new outlines.
all_glyphs = font["glyf"].glyphs.values()
for g in all_glyphs:
    if g.numberOfContours >= 0:
        g.recalcBounds(font["glyf"])
font["head"].xMin = min(getattr(g,"xMin",0) for g in all_glyphs)
font["head"].yMin = min(getattr(g,"yMin",0) for g in all_glyphs)
font["head"].xMax = max(getattr(g,"xMax",0) for g in all_glyphs)
font["head"].yMax = max(getattr(g,"yMax",0) for g in all_glyphs)
font.save(OUTPUT)

# Render the real modified TTF, not a separately drawn mockup.
test = ImageFont.truetype(OUTPUT, 300)
im = Image.new("RGBA", (500,350), (40,40,40,255))
ImageDraw.Draw(im).text((20,20), "\U0001F1F7\U0001F1FA",
                        font=test, embedded_color=True)
im.save(PREVIEW)

# Verify RU points to the new four layers and Faroe Islands substitution remains.
check = TTFont(OUTPUT)
assert [x.name for x in check["COLR"].ColorLayers[base]] == [x[0] for x in specs]
assert check["hmtx"][base] == (advance,lsb)
fo = []
for lookup in check["GSUB"].table.LookupList.Lookup:
    if lookup.LookupType == 4:
        for subtable in lookup.SubTable:
            for first, ligatures in subtable.ligatures.items():
                if first.lower() == "u1f1eb":
                    for lig in ligatures:
                        if lig.Component == ["u1f1f4"]:
                            fo.append(lig.LigGlyph)
assert fo, "Faroe Islands ligature missing"
print("SUCCESS", OUTPUT, PREVIEW, "RU layers replaced; FO GSUB preserved:", fo)
