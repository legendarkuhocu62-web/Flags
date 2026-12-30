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

# The stock main-screen composable passes null as ev4.c's gradient argument
# at both background call sites. Supply the imported gradient from preferences.
s = bc.read_text()
d_start = s.index(".method public static final d(Lsu/happ/proxyutility/feature/main/MainViewModel;")
d_end = s.index(".end method", d_start) + len(".end method")
d_body = s[d_start:d_end]
calls = list(re.finditer(r"invoke-static/range \\{v0 \.\. v7\\}, Lev4;->c\\(Lns2;La65;Lgi4;", d_body))
assert len(calls) == 2, f"Expected 2 main background calls, got {len(calls)}"
for match in reversed(calls):
    pos = d_body.rfind("const/4 v2, 0x0", 0, match.start())
    assert pos >= 0, "Could not locate null gradient argument"
    end = pos + len("const/4 v2, 0x0")
    d_body = d_body[:end] + f"\\n    invoke-static {{}}, {T}->backgroundGradient()Lgi4;\\n    move-result-object v2" + d_body[end:]
bc.write_text(s[:d_start] + d_body + s[d_end:])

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
    const-string v4, "\\u0422\\u0435\\u043c\\u0430 \\u043f\\u0440\\u0438\\u043c\\u0435\\u043d\\u0435\\u043d\\u0430"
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

.method public static backgroundGradient()Lgi4;
    .locals 4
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
    if-eqz v0, :empty
    new-instance v0, Lorg/json/JSONObject;
    invoke-direct {{v0, v1}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    invoke-static {{v0}}, {T}->gradient(Lorg/json/JSONObject;)Lgi4;
    move-result-object v0
    return-object v0
    :empty
    const/4 v0, 0x0
    return-object v0
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    :fail
    move-exception v0
    const/4 v0, 0x0
    return-object v0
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

move_to_classes3(main)
move_to_classes3(bc)
print("Theme patch applied")
