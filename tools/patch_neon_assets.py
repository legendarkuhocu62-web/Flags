#!/usr/bin/env python3
"""Install reference-extracted Neon artwork without replacing native controls."""
from pathlib import Path
import re, shutil, sys

root = Path(sys.argv[1])
assets = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("theme-assets/neon")
assert (assets / "background.png").is_file(), "Neon background layer missing"
assert (assets / "power_button.png").is_file(), "Neon power layer missing"

res = root / "res/drawable-nodpi"
res.mkdir(parents=True, exist_ok=True)
shutil.copy2(assets / "background.png", res / "neon_background.png")
shutil.copy2(assets / "power_button.png", res / "neon_power_button.png")

smali = root / "smali_classes3/su/happ/proxyutility/plus"
smali.mkdir(parents=True, exist_ok=True)
A = "Lsu/happ/proxyutility/plus/NeonAssets;"
T = "Lsu/happ/proxyutility/plus/ThemeLib;"
cls = f""".class public final {A}
.super Ljava/lang/Object;

.method public static apply(Landroid/app/Activity;)V
    .locals 8
    :try_start
    const-string v0, "happ_plus_theme"
    const/4 v1, 0x0
    invoke-virtual {{p0, v0, v1}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    const-string v1, "mode"
    const-string v2, "json"
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    const-string v2, "graphic"
    invoke-virtual {{v2, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :done
    const-string v1, "graphic_json"
    const-string v2, ""
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {{v1, v0}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    const-string v0, "happPreset"
    invoke-virtual {{v1, v0}}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    const-string v1, "neon"
    invoke-virtual {{v1, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :done

    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v1
    const-string v2, "neon_background"
    const-string v3, "drawable"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    const-string v3, "root_layout"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :power
    invoke-virtual {{v3, v2}}, Landroid/view/View;->setBackgroundResource(I)V

    :power
    const-string v2, "neon_power_button"
    const-string v3, "drawable"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    const-string v3, "btn_power_circle"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    instance-of v4, v3, Landroid/widget/ImageView;
    if-eqz v4, :done
    check-cast v3, Landroid/widget/ImageView;
    invoke-virtual {{v3, v2}}, Landroid/widget/ImageView;->setImageResource(I)V
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :failed
    :done
    return-void
    :failed
    move-exception v0
    const-string v1, "ThemeArt"
    const-string v2, "Neon artwork apply failed"
    invoke-static {{v1, v2, v0}}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    return-void
.end method
"""
(smali / "NeonAssets.smali").write_text(cls)

# ThemeLib.attach is called after JsonPainter.styleMain on every MainActivity creation.
main = list(root.glob("smali*/su/happ/proxyutility/feature/main/MainActivity.smali"))
assert len(main) == 1, "Expected exactly one MainActivity Smali"
s = main[0].read_text()
pattern = re.compile(r"(?m)^(\\s*)invoke-static \\{([vp]\\d+)\\}, " + re.escape(T) + r"->attach\\(Landroid/app/Activity;\\)V$")
matches = list(pattern.finditer(s))
assert len(matches) == 1, "ThemeLib.attach hook not found exactly once"
m = matches[0]
replacement = m.group(0) + f"\\n{m.group(1)}invoke-static {{{m.group(2)}}}, {A}->apply(Landroid/app/Activity;)V"
s = s[:m.start()] + replacement + s[m.end():]
main[0].write_text(s)
print("Neon reference artwork installed; native power control and other views remain native.")
