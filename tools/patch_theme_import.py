from pathlib import Path
import sys

root = Path(sys.argv[1])
main_candidates = list(root.glob("smali*/su/happ/proxyutility/feature/main/MainActivity.smali"))
assert len(main_candidates) == 1, main_candidates
main = main_candidates[0]
src = main.read_text()

# The clipboard paste coroutine calls MainActivity.L(), which forwards the raw
# clipboard string to K(). Intercept in L() immediately before that dispatch.
# The detector returns false for normal VPN configs, preserving the original flow.
sig = ".method public static L(Lsu/happ/proxyutility/feature/main/MainActivity;Ljava/lang/String;ZLjava/lang/String;Ljava/lang/Boolean;Ljava/lang/Boolean;Lb91;I)Ljava/lang/Object;"
needle = """    invoke-virtual/range {v2 .. v10}, Lsu/happ/proxyutility/feature/main/MainActivity;->K(Ljava/lang/String;ZLjava/lang/String;Ljava/lang/String;Ljava/lang/Boolean;Ljava/lang/Boolean;ZLb91;)Ljava/lang/Object;"""
assert src.count(sig) == 1, "MainActivity.L synthetic wrapper not found exactly once"
assert src.count(needle) == 1, "L-to-K dispatch point changed"
hook = """    invoke-static {p0, p1}, Lsu/happ/proxyutility/plus/ThemeImportBridge;->tryImport(Landroid/app/Activity;Ljava/lang/String;)Z
    move-result v1
    if-eqz v1, :theme_import_continue
    sget-object v1, Lx29;->a:Lx29;
    return-object v1
    :theme_import_continue
    invoke-virtual/range {v2 .. v10}, Lsu/happ/proxyutility/feature/main/MainActivity;->K(Ljava/lang/String;ZLjava/lang/String;Ljava/lang/String;Ljava/lang/Boolean;Ljava/lang/Boolean;ZLb91;)Ljava/lang/Object;"""
src = src.replace(needle, hook, 1)

# The actual paste/import coroutine also dispatches through Q(String, boolean,
# continuation). Hook that entry point as well: L() is a different subscription
# update path and is not sufficient to catch the + / clipboard import flow.
q_sig = ".method public final Q(Ljava/lang/String;ZLd91;)Ljava/lang/Object;"
assert src.count(q_sig) == 1, "MainActivity.Q import entry not found exactly once"
q_start = src.index(q_sig)
q_locals_end = src.index("\n", src.index(".locals ", q_start))
q_hook = """
    invoke-static {p0, p1}, Lsu/happ/proxyutility/plus/ThemeImportBridge;->tryImport(Landroid/app/Activity;Ljava/lang/String;)Z
    move-result v0
    if-eqz v0, :theme_import_q_continue
    sget-object v0, Lx29;->a:Lx29;
    return-object v0
    :theme_import_q_continue"""
src = src[:q_locals_end + 1] + q_hook + src[q_locals_end + 1:]
main.write_text(src)

plus = root / "smali_classes3/su/happ/proxyutility/plus"
plus.mkdir(parents=True, exist_ok=True)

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
for key in keys:
    checks.extend([
        f'    const-string v2, "{key}"',
        '    invoke-virtual {v1, v2}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z',
        '    move-result v2',
        '    if-nez v2, :valid'
    ])

bridge = """ .class public final Lsu/happ/proxyutility/plus/ThemeImportBridge;
.super Ljava/lang/Object;

.method public static tryImport(Landroid/app/Activity;Ljava/lang/String;)Z
    .locals 1
    invoke-static {p0, p1}, Lsu/happ/proxyutility/plus/JsonThemeImport;->tryImport(Landroid/app/Activity;Ljava/lang/String;)Z
    move-result v0
    return v0
.end method
"""
(plus / "ThemeImportBridge.smali").write_text(bridge.lstrip())

smali = """.class public final Lsu/happ/proxyutility/plus/JsonThemeImport;
.super Ljava/lang/Object;

.method public static tryImport(Landroid/app/Activity;Ljava/lang/String;)Z
    .locals 5
    const/4 v4, 0x0
    if-eqz p1, :done
    :try_start
    invoke-virtual {p1}, Ljava/lang/String;->trim()Ljava/lang/String;
    move-result-object v0
    # Clipboard providers sometimes HTML-escape square brackets; normalize
    # those two entities before JSONObject parsing.
    const-string v1, "&#91;"
    const-string v2, "["
    invoke-virtual {v0, v1, v2}, Ljava/lang/String;->replace(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Ljava/lang/String;
    move-result-object v0
    const-string v1, "&#93;"
    const-string v2, "]"
    invoke-virtual {v0, v1, v2}, Ljava/lang/String;->replace(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Ljava/lang/String;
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
""" + "\n".join(checks) + """
    goto :done
    :valid
    const-string v2, "happ_plus_theme"
    const/4 v3, 0x0
    invoke-virtual {p0, v2, v3}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v1
    invoke-interface {v1}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const-string v2, "json_user"
    move-object v3, v0
    invoke-interface {v1, v2, v3}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const-string v2, "json"
    invoke-interface {v1, v2, v3}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const-string v2, "mode"
    const-string v3, "json"
    invoke-interface {v1, v2, v3}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    invoke-interface {v1}, Landroid/content/SharedPreferences$Editor;->apply()V
    new-instance v1, Lsu/happ/proxyutility/plus/ThemeImportUiRunnable;
    const-string v2, "Тема сохранена"
    invoke-direct {v1, p0, v2}, Lsu/happ/proxyutility/plus/ThemeImportUiRunnable;-><init>(Landroid/app/Activity;Ljava/lang/String;)V
    invoke-virtual {p0, v1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V
    const/4 v4, 0x1
    :done
    :try_end
    .catch Ljava/lang/Exception; {:try_start .. :try_end} :failed
    return v4
    :failed
    move-exception v0
    const-string v1, "ThemeImport"
    const-string v2, "import failed"
    invoke-static {v1, v2, v0}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    const/4 v0, 0x0
    return v0
.end method
"""
(plus / "JsonThemeImport.smali").write_text(smali)

ui = """.class public final Lsu/happ/proxyutility/plus/ThemeImportUiRunnable;
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;

.field private final activity:Landroid/app/Activity;
.field private final message:Ljava/lang/String;

.method public constructor <init>(Landroid/app/Activity;Ljava/lang/String;)V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lsu/happ/proxyutility/plus/ThemeImportUiRunnable;->activity:Landroid/app/Activity;
    iput-object p2, p0, Lsu/happ/proxyutility/plus/ThemeImportUiRunnable;->message:Ljava/lang/String;
    return-void
.end method

.method public run()V
    .locals 3
    iget-object v0, p0, Lsu/happ/proxyutility/plus/ThemeImportUiRunnable;->activity:Landroid/app/Activity;
    iget-object v1, p0, Lsu/happ/proxyutility/plus/ThemeImportUiRunnable;->message:Ljava/lang/String;
    const/4 v2, 0x1
    invoke-static {v0, v1, v2}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
    move-result-object v1
    invoke-virtual {v1}, Landroid/widget/Toast;->show()V
    invoke-virtual {v0}, Landroid/app/Activity;->recreate()V
    return-void
.end method
"""
(plus / "ThemeImportUiRunnable.smali").write_text(ui)
print("Generated UI-thread runnable for Toast and Activity.recreate().")
print("Import failures are logged with Log.e(ThemeImport, import failed, exception).")
