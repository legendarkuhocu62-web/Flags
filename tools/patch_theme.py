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
main.write_text(s)

f = plus / "JsonTheme.smali"
s = f.read_text().replace(".super Ljava/lang/Object;\n", """.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;

.field private final activity:Landroid/app/Activity;
""", 1)
s += f"""
.method private constructor <init>(Landroid/app/Activity;)V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {T}->activity:Landroid/app/Activity;
    return-void
.end method

# run after the activity has finished its own view setup
.method public static styleMain(Landroid/app/Activity;)V
    .locals 2
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v0
    new-instance v1, {T}
    invoke-direct {{v1, p0}}, {T}-><init>(Landroid/app/Activity;)V
    invoke-virtual {{v0, v1}}, Landroid/view/View;->post(Ljava/lang/Runnable;)Z
    return-void
.end method

.method public run()V
    .locals 8
    :try_start
    iget-object v0, p0, {T}->activity:Landroid/app/Activity;
    invoke-static {{v0}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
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
    const v3, 0x1020002    # android.R.id.content
    invoke-virtual {{v0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    check-cast v3, Landroid/view/ViewGroup;
    const/4 v4, 0x0
    invoke-virtual {{v3, v4}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v3
    invoke-static {{v3, v2}}, {T}->background(Landroid/view/View;Lorg/json/JSONObject;)V
    invoke-static {{v3, v2}}, {T}->paint(Landroid/view/View;Lorg/json/JSONObject;)V
    :end
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    return-void
    :fail
    move-exception v0
    return-void
.end method

# ARGB int of a theme color, 0 when the key is absent
.method private static argb(Lorg/json/JSONObject;Ljava/lang/String;)I
    .locals 3
    invoke-static {{p0, p1}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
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

.method private static background(Landroid/view/View;Lorg/json/JSONObject;)V
    .locals 8
    const-string v0, "backgroundColors"
    invoke-virtual {{p1, v0}}, Lorg/json/JSONObject;->optJSONArray(Ljava/lang/String;)Lorg/json/JSONArray;
    move-result-object v0
    if-eqz v0, :end
    invoke-virtual {{v0}}, Lorg/json/JSONArray;->length()I
    move-result v1
    if-eqz v1, :end
    const/4 v2, 0x2
    invoke-static {{v1, v2}}, Ljava/lang/Math;->max(II)I
    move-result v2
    new-array v3, v2, [I
    const/4 v4, 0x0
    :loop
    if-ge v4, v2, :done
    add-int/lit8 v5, v1, -0x1
    invoke-static {{v4, v5}}, Ljava/lang/Math;->min(II)I
    move-result v5
    invoke-virtual {{v0, v5}}, Lorg/json/JSONArray;->optString(I)Ljava/lang/String;
    move-result-object v5
    invoke-static {{v5}}, {T}->parse(Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v5
    if-eqz v5, :next
    invoke-virtual {{v5}}, Ljava/lang/Long;->longValue()J
    move-result-wide v5
    const/16 v7, 0x20
    ushr-long/2addr v5, v7
    long-to-int v5, v5
    aput v5, v3, v4
    :next
    add-int/lit8 v4, v4, 0x1
    goto :loop
    :done
    new-instance v0, Landroid/graphics/drawable/GradientDrawable;
    sget-object v1, Landroid/graphics/drawable/GradientDrawable$Orientation;->TOP_BOTTOM:Landroid/graphics/drawable/GradientDrawable$Orientation;
    invoke-direct {{v0, v1, v3}}, Landroid/graphics/drawable/GradientDrawable;-><init>(Landroid/graphics/drawable/GradientDrawable$Orientation;[I)V
    invoke-virtual {{p0, v0}}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V
    :end
    return-void
.end method

# Apply JSON colors to concrete XML ids used by activity_main, item_server and item_subscription.
.method private static styleId(Landroid/view/View;Lorg/json/JSONObject;)V
    .locals 4
    invoke-virtual {{p0}}, Landroid/view/View;->getId()I
    move-result v0
    const v1, 0x7f0b012b
    if-eq v0, v1, :server_bg
    const v1, 0x7f0b012a
    if-eq v0, v1, :selected_bg
    const v1, 0x7f0b0130
    if-eq v0, v1, :subs_bg
    const v1, 0x7f0b0134
    if-eq v0, v1, :subs_bg
    const v1, 0x7f0b0139
    if-eq v0, v1, :subs_bg
    const v1, 0x7f0b0145
    if-eq v0, v1, :title_text
    const v1, 0x7f0b012d
    if-eq v0, v1, :subtitle_text
    return-void
    :server_bg
    const-string v1, "serverRowBackgroundColor"
    goto :apply_bg
    :selected_bg
    const-string v1, "selectedServerRowColor"
    goto :apply_bg
    :subs_bg
    const-string v1, "subsHeaderColor"
    :apply_bg
    invoke-static {{p1, v1}}, Lsu/happ/proxyutility/plus/JsonTheme;->argb(Lorg/json/JSONObject;Ljava/lang/String;)I
    move-result v2
    if-eqz v2, :done
    invoke-virtual {{p0, v2}}, Landroid/view/View;->setBackgroundColor(I)V
    goto :done
    :title_text
    const-string v1, "serverRowTitleTextColor"
    goto :apply_text
    :subtitle_text
    const-string v1, "serverRowSubTitleTextColor"
    :apply_text
    invoke-static {{p1, v1}}, Lsu/happ/proxyutility/plus/JsonTheme;->argb(Lorg/json/JSONObject;Ljava/lang/String;)I
    move-result v2
    if-eqz v2, :done
    instance-of v3, p0, Landroid/widget/TextView;
    if-eqz v3, :done
    check-cast p0, Landroid/widget/TextView;
    invoke-virtual {{p0, v2}}, Landroid/widget/TextView;->setTextColor(I)V
    :done
    return-void
.end method

# walk the tree: drop opaque layers, recolor text and icons
.method private static paint(Landroid/view/View;Lorg/json/JSONObject;)V
    .locals 6
    invoke-static {{p0, p1}}, Lsu/happ/proxyutility/plus/JsonTheme;->styleId(Landroid/view/View;Lorg/json/JSONObject;)V
    invoke-virtual {{p0}}, Ljava/lang/Object;->getClass()Ljava/lang/Class;
    move-result-object v0
    invoke-virtual {{v0}}, Ljava/lang/Class;->getName()Ljava/lang/String;
    move-result-object v0
    const-string v1, "ComposeView"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z
    move-result v1
    if-nez v1, :end
    const-string v1, "HappDebouncedImageButton"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z
    move-result v1
    if-eqz v1, :not_power
    const-string v1, "powerIconColor"
    invoke-static {{p1, v1}}, {T}->argb(Lorg/json/JSONObject;Ljava/lang/String;)I
    move-result v1
    if-eqz v1, :end
    check-cast p0, Landroid/widget/ImageView;
    invoke-virtual {{p0, v1}}, Landroid/widget/ImageView;->setColorFilter(I)V
    return-void
    :not_power
    instance-of v1, p0, Landroid/widget/ImageButton;
    if-eqz v1, :not_icon
    const-string v1, "topBarButtonsColor"
    invoke-static {{p1, v1}}, {T}->argb(Lorg/json/JSONObject;Ljava/lang/String;)I
    move-result v1
    if-eqz v1, :end
    check-cast p0, Landroid/widget/ImageView;
    invoke-virtual {{p0, v1}}, Landroid/widget/ImageView;->setColorFilter(I)V
    return-void
    :not_icon
    instance-of v1, p0, Landroid/widget/TextView;
    if-eqz v1, :not_text
    const-string v1, "serverRowTitleTextColor"
    invoke-static {{p1, v1}}, {T}->argb(Lorg/json/JSONObject;Ljava/lang/String;)I
    move-result v1
    if-eqz v1, :end
    check-cast p0, Landroid/widget/TextView;
    invoke-virtual {{p0, v1}}, Landroid/widget/TextView;->setTextColor(I)V
    return-void
    :not_text
    instance-of v1, p0, Landroid/view/ViewGroup;
    if-eqz v1, :end
    check-cast p0, Landroid/view/ViewGroup;
    const/4 v2, 0x0
    :loop
    invoke-virtual {{p0}}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v3
    if-ge v2, v3, :end
    invoke-virtual {{p0, v2}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v3
    # the full-screen LinearLayout/RelativeLayout layers would hide the gradient
    invoke-virtual {{v3}}, Ljava/lang/Object;->getClass()Ljava/lang/Class;
    move-result-object v4
    const-class v5, Landroid/widget/LinearLayout;
    if-ne v4, v5, :keep
    const/4 v4, 0x0
    invoke-virtual {{v3, v4}}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V
    :keep
    invoke-static {{v3, p1}}, {T}->paint(Landroid/view/View;Lorg/json/JSONObject;)V
    add-int/lit8 v2, v2, 0x1
    goto :loop
    :end
    return-void
.end method
"""
f.write_text(s)

move_to_classes3(main)
move_to_classes3(bc)
print("Theme patch applied")
