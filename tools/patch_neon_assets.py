#!/usr/bin/env python3
"""Install the extracted Neon artwork into the decoded Happ+ prototype APK.

The background and power artwork are decorative layers only. The original
interactive power button and all server/subscription views remain native.
"""
from pathlib import Path
import shutil
import sys

decoded = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("decoded")
assets = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("theme-assets/neon")
required = ("background.png", "power_button.png")
for name in required:
    path = assets / name
    if not path.is_file() or path.stat().st_size < 1000:
        raise SystemExit(f"Missing or invalid Neon asset: {path}")

res = decoded / "res" / "drawable-nodpi"
res.mkdir(parents=True, exist_ok=True)
shutil.copy2(assets / "background.png", res / "neon_background.png")
shutil.copy2(assets / "power_button.png", res / "neon_power_button.png")

plus = decoded / "smali_classes3" / "su" / "happ" / "proxyutility" / "plus"
painter = plus / "JsonPainter.smali"
if not painter.is_file():
    raise SystemExit(f"JsonPainter not found: {painter}")
s = painter.read_text()
anchor = "invoke-virtual {v1, p0}, Landroid/view/ViewTreeObserver;->addOnGlobalLayoutListener(Landroid/view/ViewTreeObserver$OnGlobalLayoutListener;)V"
call = anchor + "\n        invoke-static {v0}, Lsu/happ/proxyutility/plus/NeonAssets;->apply(Landroid/app/Activity;)V"
if "NeonAssets;->apply" not in s:
    if s.count(anchor) != 1:
        raise SystemExit("Could not uniquely locate JsonPainter run() insertion point")
    s = s.replace(anchor, call, 1)
    painter.write_text(s)

neon = plus / "NeonAssets.smali"
neon.write_text(""".class public final Lsu/happ/proxyutility/plus/NeonAssets;
.super Ljava/lang/Object;

.method public static apply(Landroid/app/Activity;)V
    .locals 8
    :try_start
    invoke-virtual {p0}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {p0}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v1

    const-string v4, "root_layout"
    const-string v5, "id"
    invoke-virtual {v0, v4, v5, v1}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    if-eqz v2, :power
    invoke-virtual {p0, v2}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :power
    const-string v4, "neon_background"
    const-string v5, "drawable"
    invoke-virtual {v0, v4, v5, v1}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v6
    if-eqz v6, :power
    invoke-virtual {v3, v6}, Landroid/view/View;->setBackgroundResource(I)V

    :power
    const-string v4, "btn_power_circle"
    const-string v5, "id"
    invoke-virtual {v0, v4, v5, v1}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    if-eqz v2, :end
    invoke-virtual {p0, v2}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    instance-of v2, v3, Landroid/widget/ImageView;
    if-eqz v2, :end
    const-string v4, "neon_power_button"
    const-string v5, "drawable"
    invoke-virtual {v0, v4, v5, v1}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v6
    if-eqz v6, :end
    check-cast v3, Landroid/widget/ImageView;
    invoke-virtual {v3, v6}, Landroid/widget/ImageView;->setImageResource(I)V
    :end
    :try_end
    .catch Ljava/lang/Exception; {:try_start .. :try_end} :fail
    return-void
    :fail
    move-exception v0
    return-void
.end method
""")
print("Installed Neon background and power artwork into decoded APK resources.")
