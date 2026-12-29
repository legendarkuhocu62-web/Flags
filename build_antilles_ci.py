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

# Snapshot the Faroe Islands glyph and existing palette before editing RU.
fo_original = []
for lookup in font["GSUB"].table.LookupList.Lookup:
    if lookup.LookupType != 4:
        continue
    for subtable in lookup.SubTable:
        for first, ligatures in subtable.ligatures.items():
            if first.lower() == "u1f1eb":
                for lig in ligatures:
                    if lig.Component == ["u1f1f4"]:
                        fo_original.append(lig.LigGlyph)
assert len(fo_original) == 1, f"FO ligature ambiguity: {fo_original}"
fo_base = fo_original[0]
fo_layers_original = [(x.name, x.colorID) for x in font["COLR"].ColorLayers[fo_base]]
palette_original = [tuple(c) for c in font["CPAL"].palettes[0]]

# Keep the original Twemoji flag cell bounds and advance.
original_layers = font["COLR"].ColorLayers[base]
xs, ys, xe, ye = 0, 0, 512, 384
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
base_color_id = len(palette)
layer_type = type(original_layers[0])
new_layers = []
for offset, (name, polygons, bgra) in enumerate(specs):
    if name not in order:
        order.append(name)
    glyph = polygon_glyph(polygons)
    glyph.recalcBounds(font["glyf"])
    font["glyf"].glyphs[name] = glyph
    # Preserve the layer outline's actual left side bearing. Zeroing every
    # layer's LSB misaligns off-origin COLR layers in real rasterizers.
    font["hmtx"][name] = (advance, glyph.xMin)
    color_id = base_color_id + offset
    for pal in font["CPAL"].palettes:
        pal.append(Color(*bgra))
    new_layers.append(layer_type(name, color_id))
font["CPAL"].numPaletteEntries = base_color_id + len(specs)

font.setGlyphOrder(order)
font["COLR"].ColorLayers[base] = new_layers

# FontTools recalculates maxp/head bounds when compiling the updated glyf table.
font.save(OUTPUT)

# Render the actual glyph outlines from the saved COLR layers.
# Pillow/FreeType reports a zero-height bbox for this COLR font, so create
# the preview from the exact outlines stored in the built TTF via SVG paths.
from fontTools.pens.svgPathPen import SVGPathPen
import cairosvg

check = TTFont(OUTPUT)
glyph_set = check.getGlyphSet()
colors = {
    "antilles_ci_bg": "#FFFFFF",
    "antilles_ci_red": "#DC171D",
    "antilles_ci_blue": "#012A87",
    "antilles_ci_stars": "#FFFFFF",
}
parts = []
for layer in check["COLR"].ColorLayers[base]:
    pen = SVGPathPen(glyph_set)
    glyph_set[layer.name].draw(pen)
    # SVGPathPen normalizes glyph coordinates to the glyph's xMin;
    # restore the original font-space offset for correct placement.
    x_offset = check["glyf"][layer.name].xMin
    parts.append(
        f'<path d="{pen.getCommands()}" '
        f'transform="translate({x_offset} 0)" fill="{colors[layer.name]}"/>'
    )
svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="650" '
    'viewBox="0 0 512 384">'
    '<rect x="0" y="0" width="512" height="384" fill="#FFFFFF"/>'
    '<g transform="translate(0 384) scale(1 -1)">'
    + "".join(parts)
    + '</g></svg>'
)
cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=PREVIEW,
                 output_width=900, output_height=675)
print("Rendered outline preview:", PREVIEW)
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
assert fo == [fo_base], f"Faroe Islands GSUB changed: {fo}"
assert [(x.name, x.colorID) for x in check["COLR"].ColorLayers[fo_base]] == fo_layers_original, "Faroe Islands COLR layers changed"
assert [tuple(c) for c in check["CPAL"].palettes[0][:len(palette_original)]] == palette_original, "Existing emoji palette colors changed"
print("SUCCESS", OUTPUT, PREVIEW, "RU layers replaced; FO GSUB/COLR and existing palette preserved:", fo)
