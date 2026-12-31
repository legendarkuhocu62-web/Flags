# Theme library, stage 1. Run AFTER patch_theme.py and patch_theme_import.py (before patch_crashlog.py is fine too):
#   python3 tools/patch_theme_library.py decoded
# Graphic themes use an independent persisted theme id and palette data. JSON import remains separate.
from pathlib import Path
import json, re, sys

root = Path(sys.argv[1])

# id, ru, en, backgrounds, ring, button, icon, card, selected, header, subtitle, accent
RAW = """
neon|Неон|Neon|0B0A1F,120C2E,08081A|7B5CFF|141B45|3FE6FF|15163A|2A2470|1A1B44|4FC3F7|7B8CFF
vice|Вайс-Сити|Vice City|2A0B33,1A0A2E,0E0818|FF2E93|1D1440|FF5FB0|2A1038|5A1650|301240|4FE3E8|FF4FA3
aqua|Аква-пульс|Aqua Pulse|072A33,05202B,03121A|3FF5E0|0A3540|6FFFF0|0A2C36|11545C|0D343F|4FD8D0|35E8D8
industrial|Индастриал|Industrial|1F1712,14100E,0B0908|FF6A2B|2A1C14|FF9A4A|221A15|45271A|2A201A|C9A184|FF7A33
gold|Золотая мистика|Mystic Gold|1E0E33,140A26,0A0616|D9A441|2A1747|FFD47A|22123A|4A2A6A|2A1745|B79BE0|F2B94B
cyber|Киберпанк|Cyberpunk|1A0E30,0E1424,070A14|2BFF88|0F2B2A|5CFFB0|14182C|17463A|1B1F36|FF8A3D|33F08A
sonic|Соник|Sonic|0A3AA8,072A7A,041650|FFC629|0B46C0|FFD84D|0B2F80|1450C8|0D378F|8FB8FF|FFC933
fr|Франция|France|0E2458,101830,3A0F1C|FFFFFF|14306E|FFFFFF|13224A|7A1E2E|182A58|AFC3F0|E8485A
jp|Япония|Japan|3A1218,210B10,120608|FFFFFF|B3192F|FFFFFF|2A0F15|6E1A28|33121A|E6B7BD|FF5A6E
us|США|USA|14224F,101736,330D17|FFFFFF|1D2F6B|FFFFFF|131D40|6E1B2A|18244E|AAB8E8|FF5566
br|Бразилия|Brazil|0A3A22,08271A,04140D|FFDF00|0E5A34|FFDF00|0C2F1F|1C6B3C|103A26|8FD6A8|FFD93A
it|Италия|Italy|12381F,151A14,361210|FFFFFF|156B3A|FFFFFF|17261A|2F5F3A|1C2E20|CFE3C8|E5533C
gb|Великобритания|United Kingdom|0A1D5C,08123A,2E0A16|FFFFFF|0D2A80|FFFFFF|0F1D4C|8A1230|12235A|AFC0F5|FF4D64
de|Германия|Germany|0E0D0B,1C1407,2A0D08|FFCE00|241A08|FFCE00|1A150C|5A2410|201A0E|D8B86A|FFC400
ca|Канада|Canada|3D0C10,26090C,120405|FFFFFF|B5121B|FFFFFF|2C0C10|7A131C|350F14|F0B9BD|FF4B55
au|Австралия|Australia|08204A,071634,030A1C|FFD23F|0C2F6E|FFD23F|0D1F44|1C4A8C|102550|9FC0EE|FFCA3A
es|Испания|Spain|4A0E0E,2E0C08,160504|FFC400|A3121A|FFC400|35100C|7E2A0E|3F140E|F2C58A|FFBB22
cn|Китай|China|4A0B0B,300707,160303|FFD24A|B1121A|FFD24A|3A0C0C|7A1A10|44100F|F0B48A|FFC83D
kr|Южная Корея|South Korea|10183A,121228,30101C|FFFFFF|1B2A66|FFFFFF|171C3C|2E3E86|1D2248|B9C4EE|E8485E
mx|Мексика|Mexico|0C3B28,092416,300E0C|FFFFFF|12603F|FFFFFF|102C1F|1E6A45|143526|BFE0C9|E0483A
in|Индия|India|3A1E08,1C1430,08240F|FF9933|1A1E5C|FF9933|261A14|5E3410|2E2018|A8D8A0|FF9933
ae|ОАЭ|UAE|0B2A1A,101010,300C0C|D9B45A|0F4A2C|F4DFA0|16201A|1F5236|1C2A20|CFC3A0|E0463C
eg|Египет|Egypt|2A1C08,1A1106,0C0803|E2B04A|3A2708|FFD77A|251A0A|5A3E10|2E200C|D6BD84|F0B93F
ch|Швейцария|Switzerland|4A0A10,30060A,180305|FFFFFF|C21022|FFFFFF|3A0A10|8A101E|440C14|F5C0C6|FFFFFF
gr|Греция|Greece|0A3470,08234C,041228|FFFFFF|0E4C9E|FFFFFF|0E2850|1C5AA8|12305E|AFCBF2|5AA8FF
ar|Аргентина|Argentina|144068,0E2C48,071624|F6C445|2A6A9C|FFFFFF|153450|2F719F|1A3E5E|BFE0F5|7FCBF5
tr|Турция|Turkey|420810,2A050A,140204|FFFFFF|A80C1C|FFFFFF|350910|78101C|3E0B13|EFB4BA|FF4654
se|Швеция|Sweden|0A3560,082442,041424|FECC02|0D4A86|FECC02|0E2A4A|17538C|12325A|A9CCEA|FFD21F
nl|Нидерланды|Netherlands|3A1208,141A34,0A1024|FF8A1F|8A2E0A|FFFFFF|251A24|7A3210|2C1F2A|F5C29A|FF8A1F
no|Норвегия|Norway|3A0A14,0E1B40,070E22|FFFFFF|9E1028|FFFFFF|1A1830|23357A|201C38|C3CDF0|EF2B45
"""

def c(x): return "#" + x + "FF"

def preset(row):
    i, ru, en, bg, ring, button, icon, card, sel, head, sub, acc = row.split("|")
    bg = [c(x) for x in bg.split(",")]
    d = {"happPreset": i, "backgroundGradientRotationAngle": 20, "backgroundGradientColorIntensity": 1,
         "backgroundColors": bg, "elipseColors": [c(ring), c(acc), bg[1]],
         "buttonColor": c(button), "powerIconColor": c(icon), "buttonTextColor": "#FFFFFFFF",
         "buttonTimerColor": c(icon), "serverRowBackgroundColor": c(card), "selectedServerRowColor": c(sel),
         "subsHeaderColor": c(head), "subscriptionInfoBackgroundColor": c(card),
         "subscriptionTrafficBackgroundColor": c(sel), "subscriptionInfoTextColor": "#FFFFFFFF",
         "serverRowTitleTextColor": "#FFFFFFFF", "serverRowSubTitleTextColor": c(sub),
         "disclosureHeaderTextColor": "#FFFFFFFF", "disclosureSubHeaderTextColor": c(sub)}
    for k in ("topBarButtonsColor", "supportIconColor", "profileWebPageIconColor", "subHeaderButtonColor",
              "serverRowChevronColor", "additionalOptionsButtonColor", "settingsControlsTintColor"):
        d[k] = c(acc)
    return ru, en, json.dumps(d, separators=(",", ":"))

THEMES = [preset(r) for r in RAW.strip().splitlines()]
assert len(THEMES) == 30

P = "Lsu/happ/proxyutility/plus/"
L, A, T = P + "ThemeLib;", P + "ThemeArt;", P + "JsonTheme;"

def esc(s):  # smali string literal
    out = ""
    for ch in s:
        if ch in '"\\': out += "\\" + ch
        elif 31 < ord(ch) < 127: out += ch
        else:
            b = ch.encode("utf-16-be")
            out += "".join("\\u%02x%02x" % (b[k], b[k + 1]) for k in range(0, len(b), 2))
    return out

def table(name, values):
    body = "".join(f'    const/16 v1, {hex(i)}\n    const-string v2, "{esc(v)}"\n    aput-object v2, v0, v1\n' for i, v in enumerate(values))
    return f""".method private static {name}(I)Ljava/lang/String;
    .locals 3
    const/16 v0, {hex(len(values))}
    new-array v0, v0, [Ljava/lang/String;
{body}    aget-object v0, v0, p0
    return-object v0
.end method
"""

main = list(root.glob("smali*/su/happ/proxyutility/feature/main/MainActivity.smali"))
assert len(main) == 1
s = main[0].read_text()
s, n = re.subn(r"( *)invoke-static \{([vp]\d+)\}, " + re.escape(T) + r"->styleMain\(Landroid/app/Activity;\)V\n",
               lambda m: m[0] + f"{m[1]}invoke-static {{{m[2]}}}, {L}->attach(Landroid/app/Activity;)V\n", s)
assert n == 1, "styleMain hook not found: run patch_theme.py first"
main[0].write_text(s)

plus = root / "smali_classes3/su/happ/proxyutility/plus"
assert (plus / "JsonTheme.smali").exists()

# ---------------------------------------------------------------- drawing: icon and preview
def paint_color(reg_key, dst):
    return f'    const-string v0, "{reg_key}"\n    invoke-direct {{p0, v0}}, {A}->col(Ljava/lang/String;)I\n    move-result {dst}\n'

def set_color(reg):
    return f"    invoke-virtual {{v1, {reg}}}, Landroid/graphics/Paint;->setColor(I)V\n"

def f32(x):  # float literal as raw bits
    import struct
    return "0x%08x" % struct.unpack(">I", struct.pack(">f", x))[0]

# shapes are written in a 100 x 200 design space
def rrect(x0, y0, x1, y1, r):
    vals = (x0, y0, x1, y1, r, r)
    return "".join(f"    const v{3+i}, {f32(v)}\n" for i, v in enumerate(vals)) + \
        "    move-object v2, p1\n    move-object v9, v1\n    invoke-virtual/range {v2 .. v9}, Landroid/graphics/Canvas;->drawRoundRect(FFFFFFLandroid/graphics/Paint;)V\n"

def circle(x, y, r):
    return f"    const v3, {f32(x)}\n    const v4, {f32(y)}\n    const v5, {f32(r)}\n    invoke-virtual {{p1, v3, v4, v5, v1}}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V\n"

def style(name):
    return f"    sget-object v2, Landroid/graphics/Paint$Style;->{name}:Landroid/graphics/Paint$Style;\n    invoke-virtual {{v1, v2}}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V\n"

def stroke(w):
    return f"    const v2, {f32(w)}\n    invoke-virtual {{v1, v2}}, Landroid/graphics/Paint;->setStrokeWidth(F)V\n"

def key(k):
    return paint_color(k, "v2") + set_color("v2")

preview = key("topBarButtonsColor") + circle(9, 10, 3.5) + circle(79, 10, 3.5) + circle(91, 10, 3.5)
preview += key("elipseColors") + style("STROKE") + stroke(0.8) + circle(50, 55, 36) + stroke(2.5) + circle(50, 55, 28)
preview += style("FILL") + key("buttonColor") + circle(50, 55, 22)
preview += key("powerIconColor") + style("STROKE") + stroke(2.2) + circle(50, 55, 7) + rrect(49, 44, 51, 55, 1) + style("FILL")
preview += key("subsHeaderColor") + rrect(5, 98, 95, 120, 4)
preview += key("disclosureHeaderTextColor") + rrect(20, 103, 58, 107, 1.5)
preview += key("disclosureSubHeaderTextColor") + rrect(20, 111, 68, 113.5, 1)
preview += key("subHeaderButtonColor") + circle(75, 108, 2.5) + circle(84, 108, 2.5)
for n_, y in enumerate((123, 142, 161, 180)):
    preview += key("selectedServerRowColor" if n_ == 0 else "serverRowBackgroundColor") + rrect(5, y, 95, y + 17, 3)
    if n_ == 0:
        preview += key("serverRowChevronColor") + rrect(5, y, 7, y + 17, 1)
    preview += key("serverRowTitleTextColor") + rrect(21, y + 4, 62, y + 8, 1.5)
    preview += key("serverRowSubTitleTextColor") + rrect(21, y + 11, 52, y + 13.5, 1)
    preview += key("serverRowChevronColor") + circle(87, y + 8.5, 2) + circle(13, y + 8.5, 4)

(plus / "ThemeArt.smali").write_text(f""".class public final {A}
.super Landroid/view/View;

.field private final json:Lorg/json/JSONObject;
.field private final icon:I

.method public constructor <init>(Landroid/content/Context;Ljava/lang/String;I)V
    .locals 2
    invoke-direct {{p0, p1}}, Landroid/view/View;-><init>(Landroid/content/Context;)V
    iput p3, p0, {A}->icon:I
    const/4 v0, 0x0
    if-eqz p2, :none
    :try_start
    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {{v1, p2}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    move-object v0, v1
    :try_end
    .catch Lorg/json/JSONException; {{:try_start .. :try_end}} :none
    :none
    iput-object v0, p0, {A}->json:Lorg/json/JSONObject;
    return-void
.end method

.method private col(Ljava/lang/String;)I
    .locals 3
    iget-object v0, p0, {A}->json:Lorg/json/JSONObject;
    invoke-static {{v0, p1}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v0
    if-nez v0, :has
    const v0, -0x777778
    return v0
    :has
    invoke-virtual {{v0}}, Ljava/lang/Long;->longValue()J
    move-result-wide v0
    const/16 v2, 0x20
    ushr-long/2addr v0, v2
    long-to-int v0, v0
    return v0
.end method

# palette icon: ring with four paint dots, in the color of the other toolbar buttons
.method private drawIcon(Landroid/graphics/Canvas;Landroid/graphics/Paint;)V
    .locals 6
    invoke-virtual {{p0}}, Landroid/view/View;->getWidth()I
    move-result v0
    int-to-float v0, v0
    const/high16 v1, 0x42c80000    # 100.0f
    div-float/2addr v0, v1
    invoke-virtual {{p1, v0, v0}}, Landroid/graphics/Canvas;->scale(FF)V
    iget v0, p0, {A}->icon:I
    invoke-virtual {{p2, v0}}, Landroid/graphics/Paint;->setColor(I)V
    sget-object v0, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;
    invoke-virtual {{p2, v0}}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V
    const/high16 v0, 0x40e00000    # 7.0f
    invoke-virtual {{p2, v0}}, Landroid/graphics/Paint;->setStrokeWidth(F)V
    const/high16 v0, 0x42480000    # 50.0f
    const/high16 v1, 0x41f00000    # 30.0f
    invoke-virtual {{p1, v0, v0, v1, p2}}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V
    sget-object v1, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;
    invoke-virtual {{p2, v1}}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V
    const/high16 v1, 0x40c00000    # 6.0f
    const/high16 v2, 0x42180000    # 38.0f
    const/high16 v3, 0x42780000    # 62.0f
    invoke-virtual {{p1, v2, v2, v1, p2}}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V
    invoke-virtual {{p1, v3, v2, v1, p2}}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V
    invoke-virtual {{p1, v2, v3, v1, p2}}, Landroid/graphics/Canvas;->drawCircle(FFFLandroid/graphics/Paint;)V
    return-void
.end method

.method protected onDraw(Landroid/graphics/Canvas;)V
    .locals 11
    new-instance v1, Landroid/graphics/Paint;
    const/4 v0, 0x1
    invoke-direct {{v1, v0}}, Landroid/graphics/Paint;-><init>(I)V
    iget-object v0, p0, {A}->json:Lorg/json/JSONObject;
    if-nez v0, :preview
    invoke-direct {{p0, p1, v1}}, {A}->drawIcon(Landroid/graphics/Canvas;Landroid/graphics/Paint;)V
    return-void
    :preview
    invoke-static {{v0}}, {P}JsonGradient;->background(Lorg/json/JSONObject;)Landroid/graphics/drawable/Drawable;
    move-result-object v0
    if-eqz v0, :no_bg
    const/4 v2, 0x0
    invoke-virtual {{p0}}, Landroid/view/View;->getWidth()I
    move-result v3
    invoke-virtual {{p0}}, Landroid/view/View;->getHeight()I
    move-result v4
    invoke-virtual {{v0, v2, v2, v3, v4}}, Landroid/graphics/drawable/Drawable;->setBounds(IIII)V
    invoke-virtual {{v0, p1}}, Landroid/graphics/drawable/Drawable;->draw(Landroid/graphics/Canvas;)V
    :no_bg
    invoke-virtual {{p0}}, Landroid/view/View;->getWidth()I
    move-result v2
    int-to-float v2, v2
    const/high16 v3, 0x42c80000    # 100.0f
    div-float/2addr v2, v3
    invoke-virtual {{p0}}, Landroid/view/View;->getHeight()I
    move-result v3
    int-to-float v3, v3
    const/high16 v4, 0x43480000    # 200.0f
    div-float/2addr v3, v4
    invoke-static {{v2, v3}}, Ljava/lang/Math;->min(FF)F
    move-result v2
    invoke-virtual {{p1, v2, v2}}, Landroid/graphics/Canvas;->scale(FF)V
{preview}    return-void
.end method
""")

# ---------------------------------------------------------------- library, preview, apply
# what: 0 open library, 1 open preview of theme n, 2 apply theme n, 3 back, 4 return to JSON
(plus / "ThemeLib.smali").write_text(f""".class public final {L}
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;
.implements Landroid/view/View$OnClickListener;

.field private static library:Landroid/app/Dialog;
.field private static preview:Landroid/app/Dialog;
.field private final activity:Landroid/app/Activity;
.field private final what:I
.field private final n:I

.method private constructor <init>(Landroid/app/Activity;II)V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {L}->activity:Landroid/app/Activity;
    iput p2, p0, {L}->what:I
    iput p3, p0, {L}->n:I
    return-void
.end method

.method public static attach(Landroid/app/Activity;)V
    .locals 4
    new-instance v0, {L}
    const/4 v1, 0x0
    invoke-direct {{v0, p0, v1, v1}}, {L}-><init>(Landroid/app/Activity;II)V
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v1
    invoke-virtual {{v1}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v1
    const-wide/16 v2, 0x12c
    invoke-virtual {{v1, v0, v2, v3}}, Landroid/view/View;->postDelayed(Ljava/lang/Runnable;J)Z
    return-void
.end method

.method private tr(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .locals 2
    iget-object v0, p0, {L}->activity:Landroid/app/Activity;
    invoke-virtual {{v0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/content/res/Resources;->getConfiguration()Landroid/content/res/Configuration;
    move-result-object v0
    iget-object v0, v0, Landroid/content/res/Configuration;->locale:Ljava/util/Locale;
    invoke-virtual {{v0}}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;
    move-result-object v0
    const-string v1, "ru"
    invoke-virtual {{v1, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :en
    return-object p1
    :en
    return-object p2
.end method

.method private prefs()Landroid/content/SharedPreferences;
    .locals 3
    iget-object v0, p0, {L}->activity:Landroid/app/Activity;
    const-string v1, "happ_plus_theme"
    const/4 v2, 0x0
    invoke-virtual {{v0, v1, v2}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    return-object v0
.end method

.method private current()Ljava/lang/String;
    .locals 3
    invoke-direct {{p0}}, {L}->prefs()Landroid/content/SharedPreferences;
    move-result-object v0
    const-string v1, "graphic_theme_id"
    const-string v2, ""
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method private dp(I)I
    .locals 2
    iget-object v0, p0, {L}->activity:Landroid/app/Activity;
    invoke-virtual {{v0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v0
    iget v0, v0, Landroid/util/DisplayMetrics;->density:F
    int-to-float v1, p1
    mul-float/2addr v0, v1
    float-to-int v0, v0
    return v0
.end method

# add the palette button to the toolbar, left of "+"
.method public run()V
    .locals 8
    iget-object v0, p0, {L}->activity:Landroid/app/Activity;
    invoke-virtual {{v0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v1
    const-string v2, "toolbar_main_add"
    const-string v3, "id"
    invoke-virtual {{v0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v4
    invoke-virtual {{v1, v2, v3, v4}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v1
    invoke-virtual {{v0, v1}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v1
    if-eqz v1, :done
    invoke-virtual {{v1}}, Landroid/view/View;->getWidth()I
    move-result v2
    if-nez v2, :ready
    const-wide/16 v3, 0x12c
    invoke-virtual {{v1, p0, v3, v4}}, Landroid/view/View;->postDelayed(Ljava/lang/Runnable;J)Z
    return-void
    :ready
    const v3, -0x424243
    instance-of v4, v1, Landroid/widget/ImageView;
    if-eqz v4, :colored
    move-object v4, v1
    check-cast v4, Landroid/widget/ImageView;
    invoke-virtual {{v4}}, Landroid/widget/ImageView;->getImageTintList()Landroid/content/res/ColorStateList;
    move-result-object v4
    if-eqz v4, :colored
    invoke-virtual {{v4}}, Landroid/content/res/ColorStateList;->getDefaultColor()I
    move-result v3
    :colored
    new-instance v4, {A}
    const/4 v5, 0x0
    invoke-direct {{v4, v0, v5, v3}}, {A}-><init>(Landroid/content/Context;Ljava/lang/String;I)V
    invoke-virtual {{v1}}, Landroid/view/View;->getLeft()I
    move-result v5
    sub-int/2addr v5, v2
    int-to-float v5, v5
    invoke-virtual {{v4, v5}}, Landroid/view/View;->setTranslationX(F)V
    invoke-virtual {{v1}}, Landroid/view/View;->getTop()I
    move-result v5
    int-to-float v5, v5
    invoke-virtual {{v4, v5}}, Landroid/view/View;->setTranslationY(F)V
    new-instance v5, {L}
    const/4 v6, 0x0
    invoke-direct {{v5, v0, v6, v6}}, {L}-><init>(Landroid/app/Activity;II)V
    invoke-virtual {{v4, v5}}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    invoke-virtual {{v1}}, Landroid/view/View;->getHeight()I
    move-result v5
    invoke-virtual {{v1}}, Landroid/view/View;->getParent()Landroid/view/ViewParent;
    move-result-object v6
    check-cast v6, Landroid/view/ViewGroup;
    invoke-virtual {{v6, v4, v2, v5}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;II)V
    :done
    return-void
.end method

.method public onClick(Landroid/view/View;)V
    .locals 4
    iget v0, p0, {L}->what:I
    if-nez v0, :not_open
    invoke-direct {{p0}}, {L}->openLibrary()V
    return-void
    :not_open
    const/4 v1, 0x1
    if-ne v0, v1, :not_tile
    invoke-direct {{p0}}, {L}->openPreview()V
    return-void
    :not_tile
    const/4 v1, 0x3
    if-ne v0, v1, :not_back
    sget-object v0, {L}->preview:Landroid/app/Dialog;
    invoke-virtual {{v0}}, Landroid/app/Dialog;->dismiss()V
    return-void
    :not_back
    invoke-direct {{p0, v0}}, {L}->apply(I)V
    return-void
.end method

.method private apply(I)V
    .locals 7
    invoke-direct {{p0}}, {L}->prefs()Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {{v0}}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const/4 v4, 0x2
    if-ne p1, v4, :return_json
    iget v4, p0, {L}->n:I
    invoke-static {{v4}}, {L}->id(I)Ljava/lang/String;
    move-result-object v2
    const-string v3, "graphic_theme_id"
    invoke-interface {{v1, v3, v2}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    # Preserve the active JSON before deactivating it. Older installs may not
    # have json_user yet, so capture json on the first graphic-theme switch.
    const-string v3, "json"
    const-string v4, ""
    invoke-interface {{v0, v3, v4}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{v5}}, Ljava/lang/String;->length()I
    move-result v6
    if-lez v6, :json_saved
    const-string v3, "json_user"
    invoke-interface {{v1, v3, v5}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    :json_saved
    const-string v3, "json"
    const-string v4, ""
    invoke-interface {{v1, v3, v4}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    const-string v3, "mode"
    const-string v4, "graphic"
    invoke-interface {{v1, v3, v4}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    goto :commit_mode
    :return_json
    const-string v3, "json_user"
    const-string v4, ""
    invoke-interface {{v0, v3, v4}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    invoke-virtual {{v2}}, Ljava/lang/String;->length()I
    move-result v5
    if-nez v5, :have_json
    const-string v3, "json"
    invoke-interface {{v0, v3, v4}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    :have_json
    const-string v3, "json"
    invoke-interface {{v1, v3, v2}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    const-string v3, "mode"
    const-string v4, "json"
    invoke-interface {{v1, v3, v4}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    :commit_mode
    invoke-interface {{v1}}, Landroid/content/SharedPreferences$Editor;->commit()Z
    sget-object v0, {L}->preview:Landroid/app/Dialog;
    if-eqz v0, :no_preview
    invoke-virtual {{v0}}, Landroid/app/Dialog;->dismiss()V
    :no_preview
    sget-object v0, {L}->library:Landroid/app/Dialog;
    if-eqz v0, :no_library
    invoke-virtual {{v0}}, Landroid/app/Dialog;->dismiss()V
    :no_library
    const/4 v0, 0x0
    sput-object v0, {L}->preview:Landroid/app/Dialog;
    sput-object v0, {L}->library:Landroid/app/Dialog;
    iget-object v0, p0, {L}->activity:Landroid/app/Activity;
    invoke-virtual {{v0}}, Landroid/app/Activity;->recreate()V
    return-void
.end method

.method private text(Ljava/lang/String;I)Landroid/widget/TextView;
    .locals 4
    new-instance v0, Landroid/widget/TextView;
    iget-object v1, p0, {L}->activity:Landroid/app/Activity;
    invoke-direct {{v0, v1}}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V
    invoke-virtual {{v0, p1}}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    int-to-float v1, p2
    invoke-virtual {{v0, v1}}, Landroid/widget/TextView;->setTextSize(F)V
    const/4 v1, -0x1
    invoke-virtual {{v0, v1}}, Landroid/widget/TextView;->setTextColor(I)V
    const/16 v1, 0x11
    invoke-virtual {{v0, v1}}, Landroid/widget/TextView;->setGravity(I)V
    const/16 v1, 0x8
    invoke-direct {{p0, v1}}, {L}->dp(I)I
    move-result v1
    invoke-virtual {{v0, v1, v1, v1, v1}}, Landroid/view/View;->setPadding(IIII)V
    return-object v0
.end method

.method private button(Ljava/lang/String;I)Landroid/widget/Button;
    .locals 5
    new-instance v0, Landroid/widget/Button;
    iget-object v1, p0, {L}->activity:Landroid/app/Activity;
    invoke-direct {{v0, v1}}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V
    invoke-virtual {{v0, p1}}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
    new-instance v2, {L}
    iget v3, p0, {L}->n:I
    invoke-direct {{v2, v1, p2, v3}}, {L}-><init>(Landroid/app/Activity;II)V
    invoke-virtual {{v0, v2}}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    return-object v0
.end method

.method private dialog(Landroid/view/View;)Landroid/app/Dialog;
    .locals 3
    new-instance v0, Landroid/app/Dialog;
    iget-object v1, p0, {L}->activity:Landroid/app/Activity;
    sget v2, Landroid/R$style;->Theme_Material_NoActionBar:I
    invoke-direct {{v0, v1, v2}}, Landroid/app/Dialog;-><init>(Landroid/content/Context;I)V
    invoke-virtual {{p1}}, Landroid/view/View;->getFitsSystemWindows()Z
    const/4 v1, 0x1
    invoke-virtual {{p1, v1}}, Landroid/view/View;->setFitsSystemWindows(Z)V
    invoke-virtual {{v0, p1}}, Landroid/app/Dialog;->setContentView(Landroid/view/View;)V
    invoke-virtual {{v0}}, Landroid/app/Dialog;->show()V
    return-object v0
.end method

.method private openLibrary()V
    .locals 12
    iget-object v0, p0, {L}->activity:Landroid/app/Activity;
    new-instance v1, Landroid/widget/LinearLayout;
    invoke-direct {{v1, v0}}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    const/4 v2, 0x1
    invoke-virtual {{v1, v2}}, Landroid/widget/LinearLayout;->setOrientation(I)V
    const-string v2, "\\u0422\\u0435\\u043c\\u044b"
    const-string v3, "Themes"
    invoke-direct {{p0, v2, v3}}, {L}->tr(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    const/16 v3, 0x16
    invoke-direct {{p0, v2, v3}}, {L}->text(Ljava/lang/String;I)Landroid/widget/TextView;
    move-result-object v2
    invoke-virtual {{v1, v2}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V
    invoke-virtual {{v0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v2
    invoke-virtual {{v2}}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v2
    iget v2, v2, Landroid/util/DisplayMetrics;->widthPixels:I
    div-int/lit8 v2, v2, 0x2    # v2 = column width
    const/4 v3, 0x0            # v3 = theme index
    const/4 v4, 0x0            # v4 = current row
    :loop
    const/16 v5, 0x1e
    if-ge v3, v5, :filled
    rem-int/lit8 v5, v3, 0x2
    if-nez v5, :same_row
    new-instance v4, Landroid/widget/LinearLayout;
    invoke-direct {{v4, v0}}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    invoke-virtual {{v1, v4}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V
    :same_row
    new-instance v5, Landroid/widget/LinearLayout;
    invoke-direct {{v5, v0}}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    const/4 v6, 0x1
    invoke-virtual {{v5, v6}}, Landroid/widget/LinearLayout;->setOrientation(I)V
    invoke-virtual {{v5, v6}}, Landroid/widget/LinearLayout;->setGravity(I)V
    new-instance v7, {L}
    invoke-direct {{v7, v0, v6, v3}}, {L}-><init>(Landroid/app/Activity;II)V
    invoke-virtual {{v5, v7}}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    new-instance v6, {A}
    invoke-static {{v3}}, {L}->preset(I)Ljava/lang/String;
    move-result-object v7
    const/4 v8, 0x0
    invoke-direct {{v6, v0, v7, v8}}, {A}-><init>(Landroid/content/Context;Ljava/lang/String;I)V
    mul-int/lit8 v8, v2, 0x4
    div-int/lit8 v8, v8, 0x5    # preview width
    mul-int/lit8 v9, v8, 0x2    # preview height
    invoke-virtual {{v5, v6, v8, v9}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;II)V
    invoke-static {{v3}}, {L}->ru(I)Ljava/lang/String;
    move-result-object v8
    invoke-static {{v3}}, {L}->en(I)Ljava/lang/String;
    move-result-object v9
    invoke-direct {{p0, v8, v9}}, {L}->tr(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v8
    invoke-direct {{p0}}, {L}->current()Ljava/lang/String;
    move-result-object v9
    invoke-virtual {{v9, v7}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v9
    if-eqz v9, :not_active
    const-string v9, "\\u2713 "
    invoke-virtual {{v9, v8}}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v8
    :not_active
    const/16 v9, 0xe
    invoke-direct {{p0, v8, v9}}, {L}->text(Ljava/lang/String;I)Landroid/widget/TextView;
    move-result-object v8
    invoke-virtual {{v5, v8}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V
    const/4 v8, -0x2
    invoke-virtual {{v4, v5, v2, v8}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;II)V
    add-int/lit8 v3, v3, 0x1
    goto :loop
    :filled
    new-instance v2, Landroid/widget/ScrollView;
    invoke-direct {{v2, v0}}, Landroid/widget/ScrollView;-><init>(Landroid/content/Context;)V
    invoke-virtual {{v2, v1}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V
    invoke-direct {{p0, v2}}, {L}->dialog(Landroid/view/View;)Landroid/app/Dialog;
    move-result-object v0
    sput-object v0, {L}->library:Landroid/app/Dialog;
    return-void
.end method

.method private openPreview()V
    .locals 8
    iget-object v0, p0, {L}->activity:Landroid/app/Activity;
    new-instance v1, Landroid/widget/LinearLayout;
    invoke-direct {{v1, v0}}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V
    const/4 v2, 0x1
    invoke-virtual {{v1, v2}}, Landroid/widget/LinearLayout;->setOrientation(I)V
    invoke-virtual {{v1, v2}}, Landroid/widget/LinearLayout;->setGravity(I)V
    iget v2, p0, {L}->n:I
    invoke-static {{v2}}, {L}->ru(I)Ljava/lang/String;
    move-result-object v3
    invoke-static {{v2}}, {L}->en(I)Ljava/lang/String;
    move-result-object v4
    invoke-direct {{p0, v3, v4}}, {L}->tr(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    const/16 v4, 0x16
    invoke-direct {{p0, v3, v4}}, {L}->text(Ljava/lang/String;I)Landroid/widget/TextView;
    move-result-object v3
    invoke-virtual {{v1, v3}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V
    new-instance v3, {A}
    invoke-static {{v2}}, {L}->preset(I)Ljava/lang/String;
    move-result-object v4
    const/4 v5, 0x0
    invoke-direct {{v3, v0, v4, v5}}, {A}-><init>(Landroid/content/Context;Ljava/lang/String;I)V
    invoke-virtual {{v0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v4
    invoke-virtual {{v4}}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v4
    iget v4, v4, Landroid/util/DisplayMetrics;->heightPixels:I
    mul-int/lit8 v4, v4, 0x3
    div-int/lit8 v4, v4, 0x5    # preview height
    div-int/lit8 v5, v4, 0x2
    invoke-virtual {{v1, v3, v5, v4}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;II)V
    const-string v3, "\\u041f\\u0440\\u0438\\u043c\\u0435\\u043d\\u0438\\u0442\\u044c"
    const-string v4, "Apply"
    invoke-direct {{p0, v3, v4}}, {L}->tr(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    const/4 v4, 0x2
    invoke-direct {{p0, v3, v4}}, {L}->button(Ljava/lang/String;I)Landroid/widget/Button;
    move-result-object v3
    invoke-virtual {{v1, v3}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V
    const-string v3, "\\u041d\\u0430\\u0437\\u0430\\u0434"
    const-string v4, "Back"
    invoke-direct {{p0, v3, v4}}, {L}->tr(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    const/4 v4, 0x3
    invoke-direct {{p0, v3, v4}}, {L}->button(Ljava/lang/String;I)Landroid/widget/Button;
    move-result-object v3
    invoke-virtual {{v1, v3}}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V
    invoke-direct {{p0, v1}}, {L}->dialog(Landroid/view/View;)Landroid/app/Dialog;
    move-result-object v0
    sput-object v0, {L}->preview:Landroid/app/Dialog;
    return-void
.end method

""" + table("preset", [t[2] for t in THEMES]) + table("id", [r.split("|")[0] for r in RAW.strip().splitlines()]) + table("ru", [t[0] for t in THEMES]) + table("en", [t[1] for t in THEMES]))
print("Theme library patch applied: %d themes" % len(THEMES))
