#!/usr/bin/env python3
"""Build a comparison board from the actual Neon ring layers and UI reference."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
LAYERS = ROOT / "neon_ring_layers"
RING_REF = ROOT / "neon_rings_ref.png"
UI_REF = ROOT.parent / "screenshots" / "neon-glow-reference" / "что должно было.jpg"
if not UI_REF.exists():
    UI_REF = ROOT.parent / "screenshots" / "Screenshot_2027-01-01-08-49-19-46_d5f18ef170497052bd60fdf986957d54.jpg"
files = [LAYERS / f"{n:02d}_{name}.png" for n,name in [
    (1,"inner_edge"),(2,"main_neon_band"),(3,"outer_halo_texture"),(4,"outer_trace_particles")]]
for p in [RING_REF, UI_REF, *files]:
    if not p.exists(): raise FileNotFoundError(p)

src = Image.open(UI_REF).convert("RGBA")
ring_size = 420  # fixed shared diameter for all three variants; preserve source proportions
sw, sh = src.size
cx, cy = sw/2, sh*0.245
bd = int(sw*0.365)
centre = src.crop((int(cx-bd/2),int(cy-bd/2),int(cx+bd/2),int(cy+bd/2))).resize((int(ring_size*0.55),)*2,Image.Resampling.LANCZOS)
mask=Image.new("L",centre.size,0)
ImageDraw.Draw(mask).ellipse((1,1,centre.width-2,centre.height-2),fill=255)
centre.putalpha(mask)
layers=[Image.open(p).convert("RGBA").resize((ring_size,ring_size),Image.Resampling.LANCZOS) for p in files]
variants=[("SOFT HALO",.35,.50),("BALANCED HALO",.65,.75),("FULL REFERENCE HALO",1.,1.)]
board=Image.new("RGBA",(1900,1120),(7,11,23,255)); d=ImageDraw.Draw(board)
try:
    title=ImageFont.truetype("DejaVuSans.ttf",31); head=ImageFont.truetype("DejaVuSans.ttf",24); small=ImageFont.truetype("DejaVuSans.ttf",17)
except OSError: title=head=small=ImageFont.load_default()
d.text((48,30),"NEON — REAL REFERENCE / HALO COMPARISON",font=title,fill=(230,240,250,255))
ref=Image.open(UI_REF).convert("RGB"); rh=990; rw=int(ref.width*rh/ref.height)
ref=ref.resize((rw,rh),Image.Resampling.LANCZOS)
d.text((48,90),"ORIGINAL UI REFERENCE",font=head,fill=(210,225,240,255))
board.alpha_composite(ref.convert("RGBA"),(48,125))
for x,(label,ha,ta) in zip([560,1000,1440],variants):
    d.rounded_rectangle((x,118,x+400,1035),radius=24,fill=(12,18,34,255),outline=(43,57,82,255),width=2)
    d.text((x+22,145),label,font=head,fill=(220,235,248,255))
    panel=Image.new("RGBA",(ring_size,ring_size),(7,12,25,255))
    panel.alpha_composite(centre,((ring_size-centre.width)//2,)*2)
    for i,layer0 in enumerate(layers):
        layer=layer0.copy()
        if i==2: layer.putalpha(layer.getchannel("A").point(lambda a:round(a*ha)))
        if i==3: layer.putalpha(layer.getchannel("A").point(lambda a:round(a*ta)))
        panel.alpha_composite(layer)
    board.alpha_composite(panel,(x-10,260))
    d.text((x+22,725),f"Outer halo opacity: {ha:.0%}",font=small,fill=(160,185,210,255))
    d.text((x+22,755),f"Outer trace opacity: {ta:.0%}",font=small,fill=(160,185,210,255))
    d.text((x+22,810),"Same source pixels and ring size.",font=small,fill=(130,160,190,255))
    d.text((x+22,840),"Only outer-layer intensity changes.",font=small,fill=(130,160,190,255))
out=ROOT/"neon_ring_ui_variants.png"
board.convert("RGB").save(out,quality=96)
print(f"Created {out} from original screenshot and four extracted ring layers.")
