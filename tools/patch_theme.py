# iOS JSON theme, stage 1. Run AFTER patch_happ_plus.py and patch_json_pencil.py:
#   python3 tools/patch_theme.py decoded
from pathlib import Path
import re, sys

root = Path(sys.argv[1])
T = "Lsu/happ/proxyutility/plus/JsonTheme;"

def one(name):
    found = list(root.glob(f"smali*/{name}.smali"))
    assert len(found) == 1, f"{name}: {found}"
    return found[0]

def move_to_classes3(path):
    rel = path.relative_to(root)
    if rel.parts[0] == "smali_classes3":
        return
    dest = root / "smali_classes3" / Path(*rel.parts[1:])
    dest.parent.mkdir(parents=True, exist_ok=True)
    path.rename(dest)

# 1. "Paste from clipboard": theme JSON is handled here, everything else goes on as before
main = one("su/happ/proxyutility/feature/main/MainActivity")
s = main.read_text()
s, n = re.subn(r"(\.method public final N\(\)V\n    \.locals \d+\n)", lambda m: m[1] +
    f"""    invoke-static {{p0}}, {T}->tryImport(Landroid/app/Activity;)Z
    move-result v0
    if-eqz v0, :happ_not_theme
    return-void
    :happ_not_theme
""", s)
assert n == 1
main.write_text(s)

# 2. recolor AppColors every time the app builds it
bc = one("bc")
s = bc.read_text()
a = s.index(".method public static k(Z)Lcp;")
b = s.index(".end method", a)
body, n = re.subn(r"    return-object ([vp]\d+)\n",
    lambda m: f"    invoke-static {{{m[1]}}}, {T}->apply(Lcp;)V\n" + m[0], s[a:b])
assert n == 2, n
bc.write_text(s[:a] + body + s[b:])

def color(key, target, field):
    return f"""    const-string v1, "{key}"
    invoke-static {{v0, v1}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v1
    iget-object v2, p0, Lcp;->{target}
    const-string v3, "{field}"
    invoke-static {{v2, v3, v1}}, {T}->set(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/Object;)V
"""

plus = root / "smali_classes3/su/happ/proxyutility/plus"
plus.mkdir(parents=True, exist_ok=True)
(plus / "JsonTheme.smali").write_text(f""".class public final {T}
.super Ljava/lang/Object;

.method private static context()Landroid/content/Context;
    .locals 4
    const-string v0, "android.app.ActivityThread"
    invoke-static {{v0}}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;
    move-result-object v0
    const-string v1, "currentApplication"
    const/4 v2, 0x0
    new-array v3, v2, [Ljava/lang/Class;
    invoke-virtual {{v0, v1, v3}}, Ljava/lang/Class;->getMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;
    move-result-object v0
    new-array v3, v2, [Ljava/lang/Object;
    const/4 v1, 0x0
    invoke-virtual {{v0, v1, v3}}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Landroid/content/Context;
    return-object v0
.end method

.method private static prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
    .locals 2
    const-string v0, "happ_plus_theme"
    const/4 v1, 0x0
    invoke-virtual {{p0, v0, v1}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    return-object v0
.end method

# true only for a theme (or "resetcolors"); servers and configs return false
.method public static tryImport(Landroid/app/Activity;)Z
    .locals 6
    const/4 v5, 0x0
    :try_start
    invoke-static {{p0}}, Lx89;->g(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    invoke-virtual {{v0}}, Ljava/lang/String;->trim()Ljava/lang/String;
    move-result-object v0
    const-string v1, "resetcolors"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :not_reset
    const-string v0, ""
    const-string v4, "\\u0422\\u0435\\u043c\\u0430 \\u0441\\u0431\\u0440\\u043e\\u0448\\u0435\\u043d\\u0430. \\u041f\\u0435\\u0440\\u0435\\u0437\\u0430\\u043f\\u0443\\u0441\\u0442\\u0438 Happ+"
    goto :save
    :not_reset
    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {{v1, v0}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    const-string v2, "outbounds"
    invoke-virtual {{v1, v2}}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z
    move-result v2
    if-nez v2, :no
    const-string v2, "inbounds"
    invoke-virtual {{v1, v2}}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z
    move-result v2
    if-nez v2, :no
    const-string v2, "backgroundColors"
    invoke-virtual {{v1, v2}}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z
    move-result v2
    if-nez v2, :yes
    const-string v2, "serverRowBackgroundColor"
    invoke-virtual {{v1, v2}}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z
    move-result v2
    if-eqz v2, :no
    :yes
    const-string v4, "\\u0422\\u0435\\u043c\\u0430 \\u0441\\u043e\\u0445\\u0440\\u0430\\u043d\\u0435\\u043d\\u0430"
    :save
    invoke-static {{p0}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
    move-result-object v1
    invoke-interface {{v1}}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const-string v2, "json"
    invoke-interface {{v1, v2, v0}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    invoke-interface {{v1}}, Landroid/content/SharedPreferences$Editor;->commit()Z
    const/4 v1, 0x1
    invoke-static {{p0, v4, v1}}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
    move-result-object v2
    invoke-virtual {{v2}}, Landroid/widget/Toast;->show()V
    invoke-virtual {{p0}}, Landroid/app/Activity;->recreate()V
    const/4 v5, 0x1
    :no
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    return v5
    :fail
    move-exception v0
    const/4 v0, 0x0
    return v0
.end method

# "#RRGGBBAA" (or "#RRGGBB") -> boxed Compose color bits, null if missing or invalid
.method private static parse(Ljava/lang/String;)Ljava/lang/Long;
    .locals 6
    const/4 v5, 0x0
    :try_start
    const-string v0, "#"
    const-string v1, ""
    invoke-virtual {{p0, v0, v1}}, Ljava/lang/String;->replace(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Ljava/lang/String;
    move-result-object v0
    invoke-virtual {{v0}}, Ljava/lang/String;->length()I
    move-result v1
    const/4 v2, 0x6
    if-ne v1, v2, :full
    const-string v2, "FF"
    invoke-virtual {{v0, v2}}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    goto :go
    :full
    const/16 v2, 0x8
    if-ne v1, v2, :end
    :go
    const/16 v1, 0x10
    invoke-static {{v0, v1}}, Ljava/lang/Long;->parseLong(Ljava/lang/String;I)J
    move-result-wide v0
    const-wide/16 v2, 0xff
    and-long/2addr v2, v0
    const/16 v4, 0x38
    shl-long/2addr v2, v4
    const/16 v4, 0x8
    ushr-long/2addr v0, v4
    const/16 v4, 0x20
    shl-long/2addr v0, v4
    or-long/2addr v0, v2
    invoke-static {{v0, v1}}, Ljava/lang/Long;->valueOf(J)Ljava/lang/Long;
    move-result-object v5
    :end
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    return-object v5
    :fail
    move-exception v0
    const/4 v0, 0x0
    return-object v0
.end method

.method private static color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    .locals 1
    invoke-virtual {{p0, p1}}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    invoke-static {{v0}}, {T}->parse(Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v0
    return-object v0
.end method

.method private static set(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/Object;)V
    .locals 2
    if-eqz p2, :end
    :try_start
    invoke-virtual {{p0}}, Ljava/lang/Object;->getClass()Ljava/lang/Class;
    move-result-object v0
    invoke-virtual {{v0, p1}}, Ljava/lang/Class;->getDeclaredField(Ljava/lang/String;)Ljava/lang/reflect/Field;
    move-result-object v0
    const/4 v1, 0x1
    invoke-virtual {{v0, v1}}, Ljava/lang/reflect/Field;->setAccessible(Z)V
    invoke-virtual {{v0, p0, p2}}, Ljava/lang/reflect/Field;->set(Ljava/lang/Object;Ljava/lang/Object;)V
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    :end
    return-void
    :fail
    move-exception v0
    return-void
.end method

# linear gradient across the screen; angle in degrees, 0 = top to bottom
.method private static gradient(Lorg/json/JSONObject;)Lgi4;
    .locals 14
    const-string v0, "backgroundColors"
    invoke-virtual {{p0, v0}}, Lorg/json/JSONObject;->optJSONArray(Ljava/lang/String;)Lorg/json/JSONArray;
    move-result-object v0
    if-eqz v0, :none
    new-instance v1, Ljava/util/ArrayList;
    invoke-direct {{v1}}, Ljava/util/ArrayList;-><init>()V
    const/4 v2, 0x0
    :loop
    invoke-virtual {{v0}}, Lorg/json/JSONArray;->length()I
    move-result v3
    if-ge v2, v3, :built
    invoke-virtual {{v0, v2}}, Lorg/json/JSONArray;->optString(I)Ljava/lang/String;
    move-result-object v3
    invoke-static {{v3}}, {T}->parse(Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v3
    if-eqz v3, :next
    invoke-virtual {{v3}}, Ljava/lang/Long;->longValue()J
    move-result-wide v4
    new-instance v6, Lpz0;
    invoke-direct {{v6, v4, v5}}, Lpz0;-><init>(J)V
    invoke-virtual {{v1, v6}}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    :next
    add-int/lit8 v2, v2, 0x1
    goto :loop
    :built
    invoke-virtual {{v1}}, Ljava/util/ArrayList;->size()I
    move-result v2
    if-eqz v2, :none
    const/4 v3, 0x1
    if-ne v2, v3, :enough
    const/4 v3, 0x0
    invoke-virtual {{v1, v3}}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
    move-result-object v3
    invoke-virtual {{v1, v3}}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    :enough
    invoke-static {{}}, Landroid/content/res/Resources;->getSystem()Landroid/content/res/Resources;
    move-result-object v2
    invoke-virtual {{v2}}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v2
    iget v3, v2, Landroid/util/DisplayMetrics;->widthPixels:I
    int-to-float v3, v3
    iget v4, v2, Landroid/util/DisplayMetrics;->heightPixels:I
    int-to-float v4, v4
    const/high16 v5, 0x3f000000    # 0.5f
    mul-float/2addr v3, v5
    mul-float/2addr v4, v5
    const-string v5, "backgroundGradientRotationAngle"
    const-wide/16 v6, 0x0
    invoke-virtual {{p0, v5, v6, v7}}, Lorg/json/JSONObject;->optDouble(Ljava/lang/String;D)D
    move-result-wide v5
    invoke-static {{v5, v6}}, Ljava/lang/Math;->toRadians(D)D
    move-result-wide v5
    invoke-static {{v5, v6}}, Ljava/lang/Math;->sin(D)D
    move-result-wide v7
    double-to-float v7, v7
    mul-float/2addr v7, v3
    invoke-static {{v5, v6}}, Ljava/lang/Math;->cos(D)D
    move-result-wide v8
    double-to-float v8, v8
    mul-float/2addr v8, v4
    sub-float v9, v3, v7
    sub-float v10, v4, v8
    invoke-static {{v9, v10}}, {T}->offset(FF)J
    move-result-wide v11
    add-float v9, v3, v7
    add-float v10, v4, v8
    invoke-static {{v9, v10}}, {T}->offset(FF)J
    move-result-wide v9
    new-instance v0, Lgi4;
    move-wide v2, v11
    move-wide v4, v9
    invoke-direct/range {{v0 .. v5}}, Lgi4;-><init>(Ljava/util/List;JJ)V
    return-object v0
    :none
    const/4 v0, 0x0
    return-object v0
.end method

.method private static offset(FF)J
    .locals 5
    invoke-static {{p0}}, Ljava/lang/Float;->floatToRawIntBits(F)I
    move-result v0
    int-to-long v0, v0
    const/16 v2, 0x20
    shl-long/2addr v0, v2
    invoke-static {{p1}}, Ljava/lang/Float;->floatToRawIntBits(F)I
    move-result v2
    int-to-long v2, v2
    const-wide v4, 0xffffffffL
    and-long/2addr v2, v4
    or-long/2addr v0, v2
    return-wide v0
.end method

.method public static apply(Lcp;)V
    .locals 6
    :try_start
    invoke-static {{}}, {T}->context()Landroid/content/Context;
    move-result-object v0
    invoke-static {{v0}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
    move-result-object v0
    const-string v1, "json"
    const-string v2, ""
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {{v1}}, Ljava/lang/String;->length()I
    move-result v0
    if-eqz v0, :end
    new-instance v0, Lorg/json/JSONObject;
    invoke-direct {{v0, v1}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    # first gradient color as the plain screen background
    invoke-static {{v0}}, {T}->gradient(Lorg/json/JSONObject;)Lgi4;
    move-result-object v4
    iget-object v2, p0, Lcp;->a:Lpo;
    const-string v3, "c"
    invoke-static {{v2, v3, v4}}, {T}->set(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/Object;)V
    if-eqz v4, :no_bg
    iget-object v4, v4, Lgi4;->c:Ljava/util/List;
    const/4 v3, 0x0
    invoke-interface {{v4, v3}}, Ljava/util/List;->get(I)Ljava/lang/Object;
    move-result-object v4
    check-cast v4, Lpz0;
    iget-wide v4, v4, Lpz0;->a:J
    invoke-static {{v4, v5}}, Ljava/lang/Long;->valueOf(J)Ljava/lang/Long;
    move-result-object v4
    const-string v3, "a"
    invoke-static {{v2, v3, v4}}, {T}->set(Ljava/lang/Object;Ljava/lang/String;Ljava/lang/Object;)V
    :no_bg
""" + color("serverRowBackgroundColor", "a:Lpo;", "b")
    + color("serverRowTitleTextColor", "b:Lbs;", "a")
    + color("serverRowSubTitleTextColor", "b:Lbs;", "b")
    + f"""    :end
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    return-void
    :fail
    move-exception v0
    return-void
.end method
""")


# 3. The main screen is XML Views (activity_main), Compose colors never reach it
s = main.read_text()
s, n = re.subn(r"    invoke-virtual \{([vp]\d+), [vp]\d+\}, Landroidx/appcompat/app/AppCompatActivity;->setContentView\(Landroid/view/View;\)V\n",
    lambda m: m[0] + f"\n    invoke-static {{{m[1]}}}, {T}->styleMain(Landroid/app/Activity;)V\n", s)
assert n == 1, n
# Respect the JSON buttonImageType instead of always using the system light/dark asset.
a = s.index(".method public final d0(Z)V")
b = s.index(".end method", a)
power_method = s[a:b]
power_method, n = re.subn(
    r"(?m)(^[ \t]*:goto_1\n(?:[ \t]*\.line \d+\n)*)[ \t]*iget p1, v2, Landroid/util/TypedValue;->resourceId:I",
    lambda m: m[1] + f"""    invoke-static {{p0, p1}}, {T}->powerDrawable(Landroid/app/Activity;Z)I
    move-result v6
    if-eqz v6, :keep_theme_power
    iput v6, v2, Landroid/util/TypedValue;->resourceId:I
    :keep_theme_power
    iget p1, v2, Landroid/util/TypedValue;->resourceId:I""",
    power_method)
assert n == 1, "power image selector hook"
s = s[:a] + power_method + s[b:]
main.write_text(s)

# Apply settingsControlsTintColor to switches, checkboxes and sliders in every Activity.
base = one("su/happ/proxyutility/ui/BaseActivity")
bs = base.read_text()
a = bs.index(".method public onResume()V")
b = bs.index(".end method", a)
resume = bs[a:b]
i = resume.rfind("    return-void")
assert i >= 0
resume = resume[:i] + f"    invoke-static {{p0}}, {T}->styleControls(Landroid/app/Activity;)V\n" + resume[i:]
base.write_text(bs[:a] + resume + bs[b:])


P = "Lsu/happ/proxyutility/plus/JsonPainter;"
G = "Lsu/happ/proxyutility/plus/JsonGradient;"
f = plus / "JsonTheme.smali"
s = f.read_text()
for name in ("color(", "parse("):
    s = s.replace(".method private static " + name, ".method public static " + name)
s += f"""
.method public static powerDrawable(Landroid/app/Activity;Z)I
    .locals 6
    :try_start
    invoke-static {{p0}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
    move-result-object v0
    const-string v1, "json"
    const-string v2, ""
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {{v1, v0}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    const-string v2, "buttonImageType"
    const-string v3, "system"
    invoke-virtual {{v1, v2, v3}}, Lorg/json/JSONObject;->optString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    const-string v2, "ic_power_on"
    if-nez p1, :name_ready
    const-string v2, "ic_power_off"
    :name_ready
    const-string v3, "light"
    invoke-virtual {{v1, v3}}, Ljava/lang/String;->equalsIgnoreCase(Ljava/lang/String;)Z
    move-result v3
    if-eqz v3, :dark
    goto :resolve
    :dark
    const-string v3, "dark"
    invoke-virtual {{v1, v3}}, Ljava/lang/String;->equalsIgnoreCase(Ljava/lang/String;)Z
    move-result v3
    if-eqz v3, :none
    const-string v3, "_night"
    invoke-virtual {{v2, v3}}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    :resolve
    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v3
    const-string v4, "drawable"
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{v3, v2, v4, v5}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    :try_end
    return v0
    :none
    const/4 v0, 0x0
    return v0
    :catch
    move-exception v0
    const/4 v0, 0x0
    return v0
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :catch
.end method

.method public static baseBackground(Landroid/app/Activity;Lorg/json/JSONObject;Landroid/graphics/drawable/Drawable;)Landroid/graphics/drawable/Drawable;
    .locals 6
    :try_start
    const-string v0, "backgroundImageType"
    const-string v1, "system"
    invoke-virtual {{p1, v0, v1}}, Lorg/json/JSONObject;->optString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    const-string v1, "light"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->equalsIgnoreCase(Ljava/lang/String;)Z
    move-result v1
    if-eqz v1, :check_dark
    const-string v2, "bg_main_activity_light"
    goto :resolve
    :check_dark
    const-string v1, "dark"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->equalsIgnoreCase(Ljava/lang/String;)Z
    move-result v1
    if-eqz v1, :system
    const-string v2, "bg_main_activity_dark"
    :resolve
    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v3
    const-string v4, "drawable"
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{v3, v2, v4, v5}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    if-eqz v2, :system
    invoke-virtual {{p0, v2}}, Landroid/content/Context;->getDrawable(I)Landroid/graphics/drawable/Drawable;
    move-result-object v0
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :catch
    return-object v0
    :system
    return-object p2
    :catch
    move-exception v0
    return-object p2
.end method

.method public static styleControls(Landroid/app/Activity;)V
    .locals 6
    :try_start
    invoke-static {{p0}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
    move-result-object v0
    const-string v1, "json"
    const-string v2, ""
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {{v1, v0}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    const-string v2, "settingsControlsTintColor"
    invoke-static {{v1, v2}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v1
    if-eqz v1, :end
    invoke-virtual {{v1}}, Ljava/lang/Long;->longValue()J
    move-result-wide v1
    const/16 v3, 0x20
    ushr-long/2addr v1, v3
    long-to-int v1, v1
    invoke-static {{v1}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
    move-result-object v1
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v2
    invoke-virtual {{v2}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v2
    invoke-static {{v2, v1}}, {T}->walkControls(Landroid/view/View;Landroid/content/res/ColorStateList;)V
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    :end
    return-void
    :fail
    move-exception v0
    return-void
.end method

.method private static walkControls(Landroid/view/View;Landroid/content/res/ColorStateList;)V
    .locals 4
    if-eqz p0, :end
    instance-of v0, p0, Landroidx/appcompat/widget/SwitchCompat;
    if-eqz v0, :compound
    move-object v1, p0
    check-cast v1, Landroidx/appcompat/widget/SwitchCompat;
    invoke-virtual {{v1, p1}}, Landroidx/appcompat/widget/SwitchCompat;->setThumbTintList(Landroid/content/res/ColorStateList;)V
    invoke-virtual {{v1, p1}}, Landroidx/appcompat/widget/SwitchCompat;->setTrackTintList(Landroid/content/res/ColorStateList;)V
    :compound
    instance-of v0, p0, Landroid/widget/CompoundButton;
    if-eqz v0, :seek
    move-object v1, p0
    check-cast v1, Landroid/widget/CompoundButton;
    invoke-virtual {{v1, p1}}, Landroid/widget/CompoundButton;->setButtonTintList(Landroid/content/res/ColorStateList;)V
    :seek
    instance-of v0, p0, Landroid/widget/SeekBar;
    if-eqz v0, :children
    move-object v1, p0
    check-cast v1, Landroid/widget/SeekBar;
    invoke-virtual {{v1, p1}}, Landroid/widget/ProgressBar;->setProgressTintList(Landroid/content/res/ColorStateList;)V
    invoke-virtual {{v1, p1}}, Landroid/widget/ProgressBar;->setThumbTintList(Landroid/content/res/ColorStateList;)V
    :children
    instance-of v0, p0, Landroid/view/ViewGroup;
    if-eqz v0, :end
    move-object v0, p0
    check-cast v0, Landroid/view/ViewGroup;
    invoke-virtual {{v0}}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v1
    const/4 v2, 0x0
    :loop
    if-ge v2, v1, :end
    invoke-virtual {{v0, v2}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v3
    invoke-static {{v3, p1}}, {T}->walkControls(Landroid/view/View;Landroid/content/res/ColorStateList;)V
    add-int/lit8 v2, v2, 0x1
    goto :loop
    :end
    return-void
.end method

.method public static styleMain(Landroid/app/Activity;)V
    .locals 2
    new-instance v0, {P}
    invoke-direct {{v0, p0}}, {P}-><init>(Landroid/app/Activity;)V
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v1
    invoke-virtual {{v1}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v1
    invoke-virtual {{v1, v0}}, Landroid/view/View;->post(Ljava/lang/Runnable;)Z
    return-void
.end method
"""
f.write_text(s)

# (view id name in the layouts, kind, iOS key). kind: 0 background, 1 text, 2 icon
RULES = []
def rule(names, kind, key):
    RULES.extend((n, kind, key) for n in names.split())
rule("toolbar_main_settings toolbar_main_add btn_stories btn_invalid_time btn_notification_disabled btn_jobs", 2, "topBarButtonsColor")
rule("toolbar_main_dev_mode", 1, "topBarButtonsColor")
rule("btn_power", 3, "buttonColor")
rule("json_power_symbol", 2, "powerIconColor")
rule("btn_power_circle", 2, "buttonColor")
rule("btn_power_disconnect", 1, "buttonTextColor")
rule("btn_power_connected_time", 1, "buttonTimerColor")
rule("btn_ai_helper btn_clipboard btn_qr_code", 0, "buttonColor")
rule("btn_ai_helper btn_clipboard btn_qr_code", 1, "buttonTextColor")
rule("config_group_collapsed_part", 0, "subsHeaderColor")
rule("config_group_name", 1, "disclosureHeaderTextColor")
rule("config_group_description", 1, "disclosureSubHeaderTextColor")
rule("config_group_expand_collapse", 2, "serverRowChevronColor")
rule("config_group_refresh config_group_ping config_group_pin", 2, "subHeaderButtonColor")
rule("config_group_more", 2, "additionalOptionsButtonColor")
rule("config_group_meta_info config_group_meta_info_layout config_group_meta_info_announce_layout", 0, "subscriptionInfoBackgroundColor")
rule("config_group_meta_progress", 0, "subscriptionTrafficBackgroundColor")
rule("traffic_count expire_text announce_text sub_info_text", 1, "subscriptionInfoTextColor")
rule("icon_web_page", 2, "profileWebPageIconColor")
rule("icon_link", 2, "supportIconColor")
rule("config_activated", 0, "buttonColor")
rule("config_name", 1, "serverRowTitleTextColor")
rule("config_description tv_config_affiliation_info", 1, "serverRowSubTitleTextColor")
rule("config_edit", 2, "serverRowChevronColor")

body = ""
for i, (n, kind, key) in enumerate(RULES):
    body += f"""    const-string v1, "{n}"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :r{i}
    const-string v1, "{key}"
    const/4 v2, {kind}
    invoke-direct {{p0, p1, v1, v2}}, {P}->put(Landroid/view/View;Ljava/lang/String;I)V
    :r{i}
"""

(plus / "JsonPainter.smali").write_text(f""".class public final {P}
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;
.implements Landroid/view/ViewTreeObserver$OnGlobalLayoutListener;

.field private final activity:Landroid/app/Activity;
.field private json:Lorg/json/JSONObject;
.field private root:Landroid/view/View;

.method public constructor <init>(Landroid/app/Activity;)V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {P}->activity:Landroid/app/Activity;
    return-void
.end method

.method public run()V
    .locals 6
    :try_start
    iget-object v0, p0, {P}->activity:Landroid/app/Activity;
    const-string v1, "happ_plus_theme"
    const/4 v2, 0x0
    invoke-virtual {{v0, v1, v2}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v1
    const-string v2, "json"
    const-string v3, ""
    invoke-interface {{v1, v2, v3}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {{v1}}, Ljava/lang/String;->length()I
    move-result v2
    if-eqz v2, :end
    new-instance v2, Lorg/json/JSONObject;
    invoke-direct {{v2, v1}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    iput-object v2, p0, {P}->json:Lorg/json/JSONObject;
    const v1, 0x1020002
    invoke-virtual {{v0, v1}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v1
    check-cast v1, Landroid/view/ViewGroup;
    const/4 v3, 0x0
    invoke-virtual {{v1, v3}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v1
    iput-object v1, p0, {P}->root:Landroid/view/View;
    iget-object v3, p0, {P}->json:Lorg/json/JSONObject;
    invoke-virtual {{v1}}, Landroid/view/View;->getBackground()Landroid/graphics/drawable/Drawable;
    move-result-object v4
    invoke-static {{v0, v3, v4}}, {T}->baseBackground(Landroid/app/Activity;Lorg/json/JSONObject;Landroid/graphics/drawable/Drawable;)Landroid/graphics/drawable/Drawable;
    move-result-object v4
    invoke-static {{v3}}, {G}->background(Lorg/json/JSONObject;)Landroid/graphics/drawable/Drawable;
    move-result-object v3
    if-eqz v3, :no_bg
    if-eqz v4, :just_gradient
    const/4 v2, 0x2
    new-array v5, v2, [Landroid/graphics/drawable/Drawable;
    const/4 v2, 0x0
    aput-object v4, v5, v2
    const/4 v2, 0x1
    aput-object v3, v5, v2
    new-instance v2, Landroid/graphics/drawable/LayerDrawable;
    invoke-direct {{v2, v5}}, Landroid/graphics/drawable/LayerDrawable;-><init>([Landroid/graphics/drawable/Drawable;)V
    move-object v3, v2
    :just_gradient
    invoke-virtual {{v1, v3}}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V
    :no_bg
    invoke-virtual {{p0}}, {P}->onGlobalLayout()V
    invoke-virtual {{v1}}, Landroid/view/View;->getViewTreeObserver()Landroid/view/ViewTreeObserver;
    move-result-object v1
    invoke-virtual {{v1, p0}}, Landroid/view/ViewTreeObserver;->addOnGlobalLayoutListener(Landroid/view/ViewTreeObserver$OnGlobalLayoutListener;)V
    :end
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    return-void
    :fail
    move-exception v0
    return-void
.end method

# rows are recycled and the app recolors views later, so repaint after each layout
.method public onGlobalLayout()V
    .locals 1
    :try_start
    iget-object v0, p0, {P}->root:Landroid/view/View;
    invoke-direct {{p0, v0}}, {P}->walk(Landroid/view/View;)V
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    return-void
    :fail
    move-exception v0
    return-void
.end method

.method private walk(Landroid/view/View;)V
    .locals 4
    instance-of v0, p1, Landroidx/compose/ui/platform/ComposeView;
    if-nez v0, :end
    invoke-virtual {{p1}}, Landroid/view/View;->getId()I
    move-result v0
    ushr-int/lit8 v1, v0, 0x18
    const/16 v2, 0x7f
    if-ne v1, v2, :children
    invoke-virtual {{p1}}, Landroid/view/View;->getResources()Landroid/content/res/Resources;
    move-result-object v1
    invoke-virtual {{v1, v0}}, Landroid/content/res/Resources;->getResourceEntryName(I)Ljava/lang/String;
    move-result-object v0
    invoke-direct {{p0, p1, v0}}, {P}->rules(Landroid/view/View;Ljava/lang/String;)V
    :children
    instance-of v0, p1, Landroid/view/ViewGroup;
    if-eqz v0, :end
    move-object v0, p1
    check-cast v0, Landroid/view/ViewGroup;
    const/4 v1, 0x0
    :loop
    invoke-virtual {{v0}}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v2
    if-ge v1, v2, :end
    invoke-virtual {{v0, v1}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v3
    invoke-direct {{p0, v3}}, {P}->walk(Landroid/view/View;)V
    add-int/lit8 v1, v1, 0x1
    goto :loop
    :end
    return-void
.end method

.method private rules(Landroid/view/View;Ljava/lang/String;)V
    .locals 3
    move-object v0, p2
    const-string v1, "root_layout"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :not_root
    invoke-virtual {{p1}}, Landroid/view/View;->getBackground()Landroid/graphics/drawable/Drawable;
    move-result-object v1
    if-eqz v1, :not_root
    const/4 v1, 0x0
    invoke-virtual {{p1, v1}}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V
    :not_root
    const-string v1, "config_card"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :not_row
    invoke-direct {{p0, p1}}, {P}->row(Landroid/view/View;)V
    :not_row
""" + body + f"""    return-void
.end method

# The adapter paints config_layout with bg_server_config(_selected).
# Tint that actual drawable, keeping its selector/shape and the cl_config ripple.
.method private row(Landroid/view/View;)V
    .locals 6
    invoke-virtual {{p1}}, Landroid/view/View;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    const-string v1, "config_activated"
    const-string v3, "id"
    iget-object v5, p0, {P}->activity:Landroid/app/Activity;
    invoke-virtual {{v5}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{v0, v1, v3, v5}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v1
    const-string v2, "serverRowBackgroundColor"
    invoke-virtual {{p1, v1}}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v4
    if-eqz v4, :state_ready
    invoke-virtual {{v4}}, Landroid/view/View;->getVisibility()I
    move-result v4
    if-nez v4, :state_ready
    const-string v2, "selectedServerRowColor"
    :state_ready
    const-string v1, "config_layout"
    invoke-virtual {{v0, v1, v3, v5}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v1
    invoke-virtual {{p1, v1}}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v1
    if-eqz v1, :end
    iget-object v0, p0, {P}->json:Lorg/json/JSONObject;
    invoke-static {{v0, v2}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v0
    if-eqz v0, :end
    invoke-virtual {{v0}}, Ljava/lang/Long;->longValue()J
    move-result-wide v4
    const/16 v0, 0x20
    ushr-long/2addr v4, v0
    long-to-int v0, v4
    invoke-static {{v0}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
    move-result-object v0
    invoke-virtual {{v1, v0}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
    :end
    return-void
.end method


.method private put(Landroid/view/View;Ljava/lang/String;I)V
    .locals 3
    iget-object v0, p0, {P}->json:Lorg/json/JSONObject;
    invoke-static {{v0, p2}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v0
    if-eqz v0, :end
    invoke-virtual {{v0}}, Ljava/lang/Long;->longValue()J
    move-result-wide v0
    const/16 v2, 0x20
    ushr-long/2addr v0, v2
    long-to-int v0, v0
    invoke-static {{v0}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
    move-result-object v1
    if-nez p3, :not_bg
    invoke-virtual {{p1}}, Landroid/view/View;->getBackground()Landroid/graphics/drawable/Drawable;
    move-result-object v2
    if-nez v2, :tint
    invoke-virtual {{p1, v0}}, Landroid/view/View;->setBackgroundColor(I)V
    return-void
    :tint
    invoke-virtual {{p1, v1}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
    return-void
    :not_bg
    const/4 v2, 0x1
    if-ne p3, v2, :icon
    instance-of v2, p1, Landroid/widget/TextView;
    if-eqz v2, :end
    check-cast p1, Landroid/widget/TextView;
    invoke-virtual {{p1, v0}}, Landroid/widget/TextView;->setTextColor(I)V
    return-void
    :icon
    const/4 v2, 0x3
    if-ne p3, v2, :normal_icon
    instance-of v2, p1, Landroid/widget/ImageView;
    if-eqz v2, :end
    check-cast p1, Landroid/widget/ImageView;
    sget-object v2, Landroid/graphics/PorterDuff$Mode;->MULTIPLY:Landroid/graphics/PorterDuff$Mode;
    invoke-virtual {{p1, v0, v2}}, Landroid/widget/ImageView;->setColorFilter(ILandroid/graphics/PorterDuff$Mode;)V
    return-void
    :normal_icon
    instance-of v2, p1, Landroid/widget/ImageView;
    if-eqz v2, :group
    check-cast p1, Landroid/widget/ImageView;
    invoke-virtual {{p1, v1}}, Landroid/widget/ImageView;->setImageTintList(Landroid/content/res/ColorStateList;)V
    return-void
    :group
    instance-of v2, p1, Landroid/view/ViewGroup;
    if-eqz v2, :end
    check-cast p1, Landroid/view/ViewGroup;
    const/4 v2, 0x0
    invoke-virtual {{p1, v2}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v0
    instance-of v2, v0, Landroid/widget/ImageView;
    if-eqz v2, :end
    check-cast v0, Landroid/widget/ImageView;
    invoke-virtual {{v0, v1}}, Landroid/widget/ImageView;->setImageTintList(Landroid/content/res/ColorStateList;)V
    :end
    return-void
.end method

""")

(plus / "JsonGradient.smali").write_text(f""".class public final {G}
.super Landroid/graphics/drawable/ShapeDrawable$ShaderFactory;

.field private final colors:[I
.field private final angle:D

.method private constructor <init>([ID)V
    .locals 0
    invoke-direct {{p0}}, Landroid/graphics/drawable/ShapeDrawable$ShaderFactory;-><init>()V
    iput-object p1, p0, {G}->colors:[I
    iput-wide p2, p0, {G}->angle:D
    return-void
.end method

.method private static argb(Ljava/lang/String;)I
    .locals 3
    invoke-static {{p0}}, {T}->parse(Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v0
    if-nez v0, :has
    const/4 v0, 0x0
    return v0
    :has
    invoke-virtual {{v0}}, Ljava/lang/Long;->longValue()J
    move-result-wide v0
    const/16 v2, 0x20
    ushr-long/2addr v0, v2
    long-to-int v0, v0
    return v0
.end method

# mix two ARGB colors channel by channel, t = 0 gives a, t = 1 gives b
.method private static mix(IIF)I
    .locals 6
    const/4 v0, 0x0
    const/4 v1, 0x0
    :loop
    const/16 v2, 0x20
    if-ge v1, v2, :done
    ushr-int v3, p0, v1
    and-int/lit16 v3, v3, 0xff
    ushr-int v4, p1, v1
    and-int/lit16 v4, v4, 0xff
    sub-int/2addr v4, v3
    int-to-float v4, v4
    mul-float/2addr v4, p2
    float-to-int v4, v4
    add-int/2addr v3, v4
    and-int/lit16 v3, v3, 0xff
    shl-int/2addr v3, v1
    or-int/2addr v0, v3
    add-int/lit8 v1, v1, 0x8
    goto :loop
    :done
    return v0
.end method

# linear gradient at the theme angle plus soft glows from elipseColors
.method public static background(Lorg/json/JSONObject;)Landroid/graphics/drawable/Drawable;
    .locals 12
    const-string v0, "backgroundColors"
    invoke-virtual {{p0, v0}}, Lorg/json/JSONObject;->optJSONArray(Ljava/lang/String;)Lorg/json/JSONArray;
    move-result-object v0
    if-eqz v0, :none
    invoke-virtual {{v0}}, Lorg/json/JSONArray;->length()I
    move-result v1
    if-eqz v1, :none
    const-string v2, "backgroundGradientColorIntensity"
    const-wide/high16 v3, 0x3ff0000000000000L
    invoke-virtual {{p0, v2, v3, v4}}, Lorg/json/JSONObject;->optDouble(Ljava/lang/String;D)D
    move-result-wide v2
    double-to-float v2, v2
    const/4 v3, 0x2
    invoke-static {{v1, v3}}, Ljava/lang/Math;->max(II)I
    move-result v3
    new-array v4, v3, [I
    const/4 v5, 0x0
    invoke-virtual {{v0, v5}}, Lorg/json/JSONArray;->optString(I)Ljava/lang/String;
    move-result-object v6
    invoke-static {{v6}}, {G}->argb(Ljava/lang/String;)I
    move-result v6
    :loop
    if-ge v5, v3, :filled
    add-int/lit8 v7, v1, -0x1
    invoke-static {{v5, v7}}, Ljava/lang/Math;->min(II)I
    move-result v7
    invoke-virtual {{v0, v7}}, Lorg/json/JSONArray;->optString(I)Ljava/lang/String;
    move-result-object v7
    invoke-static {{v7}}, {G}->argb(Ljava/lang/String;)I
    move-result v7
    invoke-static {{v6, v7, v2}}, {G}->mix(IIF)I
    move-result v7
    aput v7, v4, v5
    add-int/lit8 v5, v5, 0x1
    goto :loop
    :filled
    const-string v0, "backgroundGradientRotationAngle"
    const-wide/16 v5, 0x0
    invoke-virtual {{p0, v0, v5, v6}}, Lorg/json/JSONObject;->optDouble(Ljava/lang/String;D)D
    move-result-wide v5
    new-instance v0, {G}
    invoke-direct {{v0, v4, v5, v6}}, {G}-><init>([ID)V
    new-instance v1, Landroid/graphics/drawable/PaintDrawable;
    invoke-direct {{v1}}, Landroid/graphics/drawable/PaintDrawable;-><init>()V
    new-instance v2, Landroid/graphics/drawable/shapes/RectShape;
    invoke-direct {{v2}}, Landroid/graphics/drawable/shapes/RectShape;-><init>()V
    invoke-virtual {{v1, v2}}, Landroid/graphics/drawable/ShapeDrawable;->setShape(Landroid/graphics/drawable/shapes/Shape;)V
    invoke-virtual {{v1, v0}}, Landroid/graphics/drawable/ShapeDrawable;->setShaderFactory(Landroid/graphics/drawable/ShapeDrawable$ShaderFactory;)V
    new-instance v2, Ljava/util/ArrayList;
    invoke-direct {{v2}}, Ljava/util/ArrayList;-><init>()V
    invoke-virtual {{v2, v1}}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    const-string v3, "elipseColors"
    invoke-virtual {{p0, v3}}, Lorg/json/JSONObject;->optJSONArray(Ljava/lang/String;)Lorg/json/JSONArray;
    move-result-object v3
    if-eqz v3, :layers
    const/4 v4, 0x0
    :glow
    invoke-virtual {{v3}}, Lorg/json/JSONArray;->length()I
    move-result v5
    if-ge v4, v5, :layers
    const/4 v5, 0x3
    if-ge v4, v5, :layers
    invoke-virtual {{v3, v4}}, Lorg/json/JSONArray;->optString(I)Ljava/lang/String;
    move-result-object v5
    invoke-static {{v5}}, {G}->argb(Ljava/lang/String;)I
    move-result v5
    const v6, 0xffffff
    and-int v7, v5, v6
    const/4 v6, 0x2
    new-array v6, v6, [I
    const/4 v8, 0x0
    aput v5, v6, v8
    const/4 v8, 0x1
    aput v7, v6, v8
    new-instance v7, Landroid/graphics/drawable/GradientDrawable;
    invoke-direct {{v7}}, Landroid/graphics/drawable/GradientDrawable;-><init>()V
    invoke-virtual {{v7, v6}}, Landroid/graphics/drawable/GradientDrawable;->setColors([I)V
    invoke-virtual {{v7, v8}}, Landroid/graphics/drawable/GradientDrawable;->setGradientType(I)V
    invoke-static {{}}, Landroid/content/res/Resources;->getSystem()Landroid/content/res/Resources;
    move-result-object v8
    invoke-virtual {{v8}}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v8
    iget v8, v8, Landroid/util/DisplayMetrics;->widthPixels:I
    int-to-float v8, v8
    const v9, 0x3f19999a    # 0.6f
    mul-float/2addr v8, v9
    invoke-virtual {{v7, v8}}, Landroid/graphics/drawable/GradientDrawable;->setGradientRadius(F)V
    const/high16 v9, 0x3e800000    # 0.25f
    int-to-float v10, v4
    mul-float/2addr v10, v9
    add-float/2addr v10, v9
    int-to-float v11, v4
    mul-float/2addr v11, v9
    const v9, 0x3e19999a    # 0.15f
    add-float/2addr v11, v9
    invoke-virtual {{v7, v10, v11}}, Landroid/graphics/drawable/GradientDrawable;->setGradientCenter(FF)V
    invoke-virtual {{v2, v7}}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z
    add-int/lit8 v4, v4, 0x1
    goto :glow
    :layers
    invoke-virtual {{v2}}, Ljava/util/ArrayList;->size()I
    move-result v3
    new-array v3, v3, [Landroid/graphics/drawable/Drawable;
    invoke-virtual {{v2, v3}}, Ljava/util/ArrayList;->toArray([Ljava/lang/Object;)[Ljava/lang/Object;
    new-instance v0, Landroid/graphics/drawable/LayerDrawable;
    invoke-direct {{v0, v3}}, Landroid/graphics/drawable/LayerDrawable;-><init>([Landroid/graphics/drawable/Drawable;)V
    return-object v0
    :none
    const/4 v0, 0x0
    return-object v0
.end method

.method public resize(II)Landroid/graphics/Shader;
    .locals 8
    iget-wide v0, p0, {G}->angle:D
    invoke-static {{v0, v1}}, Ljava/lang/Math;->toRadians(D)D
    move-result-wide v0
    invoke-static {{v0, v1}}, Ljava/lang/Math;->sin(D)D
    move-result-wide v2
    double-to-float v2, v2
    invoke-static {{v0, v1}}, Ljava/lang/Math;->cos(D)D
    move-result-wide v0
    double-to-float v0, v0
    int-to-float v3, p1
    const/high16 v1, 0x3f000000    # 0.5f
    mul-float/2addr v3, v1
    int-to-float v4, p2
    mul-float/2addr v4, v1
    mul-float/2addr v2, v3
    mul-float/2addr v0, v4
    sub-float v1, v3, v2
    add-float v5, v3, v2
    sub-float v2, v4, v0
    add-float v6, v4, v0
    move v3, v5
    move v4, v6
    iget-object v5, p0, {G}->colors:[I
    const/4 v6, 0x0
    sget-object v7, Landroid/graphics/Shader$TileMode;->CLAMP:Landroid/graphics/Shader$TileMode;
    new-instance v0, Landroid/graphics/LinearGradient;
    invoke-direct/range {{v0 .. v7}}, Landroid/graphics/LinearGradient;-><init>(FFFF[I[FLandroid/graphics/Shader$TileMode;)V
    return-object v0
.end method
""")

# Add a dedicated foreground glyph: btn_power's native PNG contains the entire button,
# not a standalone symbol. Tinting that PNG as an icon hides the glyph.
layout = root / "res/layout/activity_main.xml"
xml = layout.read_text()
circle = re.compile(r'(<androidx\.appcompat\.widget\.AppCompatImageView android:id="@id/btn_power_circle".*? />)', re.S)
overlay = """\n                <androidx.appcompat.widget.AppCompatImageView android:id="@+id/json_power_symbol" android:layout_width="52.0dip" android:layout_height="52.0dip" android:importantForAccessibility="no" app:srcCompat="@drawable/json_power_symbol" app:layout_constraintBottom_toBottomOf="@id/btn_power" app:layout_constraintEnd_toEndOf="@id/btn_power" app:layout_constraintStart_toStartOf="@id/btn_power" app:layout_constraintTop_toTopOf="@id/btn_power" />"""
xml, n = circle.subn(lambda m: m.group(1) + overlay, xml)
assert n == 1, f"btn_power_circle layout match count: {n}"
layout.write_text(xml)
drawable = root / "res/drawable/json_power_symbol.xml"
drawable.write_text("""<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="52.0dip" android:height="52.0dip" android:viewportWidth="24.0" android:viewportHeight="24.0">\n    <path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.8" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M12,3.0 L12,11.0 M6.35,6.35 A8.0,8.0 0,1 0,17.65 6.35" />\n</vector>\n""")

move_to_classes3(main)
move_to_classes3(bc)
print("Theme patch applied")
