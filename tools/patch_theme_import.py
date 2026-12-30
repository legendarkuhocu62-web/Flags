from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
main_candidates = list(root.glob("smali*/su/happ/proxyutility/feature/main/MainActivity.smali"))
assert len(main_candidates) == 1, main_candidates
main = main_candidates[0]
src = main.read_text()
sig = ".method public final N()V"
assert src.count(sig) == 1, "MainActivity.N clipboard handler not found exactly once"
method_start = src.index(sig)
method_end = src.find(".end method", method_start)
method = src[method_start:method_end]
needle = """    invoke-static {p0}, Lx89;->g(Landroid/content/Context;)Ljava/lang/String;

    .line 4"""
assert method.count(needle) == 1, "Clipboard read point in MainActivity.N changed"
hook = """    invoke-static {p0}, Lx89;->g(Landroid/content/Context;)Ljava/lang/String;

    # This is the actual Clipboard button path: intercept the raw clipboard text here.
    move-result-object v0
    invoke-static {p0, v0}, Lsu/happ/proxyutility/plus/JsonThemeImport;->tryImport(Landroid/app/Activity;Ljava/lang/String;)Z
    move-result v1
    if-eqz v1, :theme_import_continue
    return-void
    :theme_import_continue
    move-object v0, v0

    .line 4"""
method = method.replace(needle, hook, 1)
src = src[:method_start] + method + src[method_end:]
main.write_text(src)

out = root / "smali_classes3/su/happ/proxyutility/plus/JsonThemeImport.smali"
out.parent.mkdir(parents=True, exist_ok=True)
keys = [
    "backgroundGradientRotationAngle", "backgroundGradientColorIntensity", "backgroundColors",
    "serverRowBackgroundColor", "selectedServerRowColor", "subsHeaderColor", "buttonColor",
    "buttonTextColor", "powerIconColor", "serverRowTitleTextColor", "serverRowSubTitleTextColor",
    "topBarButtonsColor", "supportIconColor", "profileWebPageIconColor", "subHeaderButtonColor",
    "settingsControlsTintColor", "subscriptionInfoBackgroundColor", "subscriptionTrafficBackgroundColor",
    "subscriptionInfoTextColor", "disclosureHeaderTextColor", "disclosureSubHeaderTextColor",
    "serverRowChevronColor", "additionalOptionsButtonColor", "buttonTimerColor", "elipseColors",
    "backgroundImageType", "buttonImageType"
]
checks = []
for i, key in enumerate(keys):
    checks += [
        f'    const-string v2, "{key}"',
        '    invoke-virtual {v0, v2}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z',
        '    move-result v2',
        f'    if-nez v2, :valid'
    ]
checks_text = "\n".join(checks)
smali = """.class public final Lsu/happ/proxyutility/plus/JsonThemeImport;
.super Ljava/lang/Object;

.method public static tryImport(Landroid/app/Activity;Ljava/lang/String;)Z
    .locals 5
    const/4 v4, 0x0
    if-eqz p1, :done
    :try_start
    invoke-virtual {p1}, Ljava/lang/String;->trim()Ljava/lang/String;
    move-result-object v0
    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {v1, v0}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    const-string v2, "outbounds"
    invoke-virtual {v1, v2}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z
    move-result v2
    if-nez v2, :done
    const-string v2, "inbounds"
    invoke-virtual {v1, v2}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z
    move-result v2
    if-nez v2, :done
    move-object v0, v1
""" + checks_text + """
    goto :done
    :valid
    const-string v2, "happ_plus_theme"\n    const/4 v3, 0x0\n    invoke-virtual {p0, v2, v3}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v1
    invoke-interface {v1}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const-string v2, "json"
    invoke-virtual {p1}, Ljava/lang/String;->trim()Ljava/lang/String;
    move-result-object v3
    invoke-interface {v1, v2, v3}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    invoke-interface {v1}, Landroid/content/SharedPreferences$Editor;->apply()V
    const-string v1, "Тема сохранена"
    const/4 v2, 0x1
    invoke-static {p0, v1, v2}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
    move-result-object v1
    invoke-virtual {v1}, Landroid/widget/Toast;->show()V
    invoke-virtual {p0}, Landroid/app/Activity;->recreate()V
    const/4 v4, 0x1
    :done
    :try_end
    .catch Ljava/lang/Exception; {:try_start .. :try_end} :failed
    return v4
    :failed
    move-exception v0
    const/4 v0, 0x0
    return v0
.end method
"""
out.write_text(smali)
print(f"Patched {main}")
print(f"Created {out}")
