# iOS JSON theme, stage 1. Run AFTER patch_happ_plus.py and patch_json_pencil.py:
#   python3 tools/patch_theme.py decoded
from pathlib import Path
import os, re, sys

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

# Clipboard interception intentionally disabled: preserve Happ's native paste path.
IMPORT_ONLY = os.environ.get("HAPP_THEME_IMPORT_ONLY") == "1"

if not IMPORT_ONLY:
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
        const-string v0, "clipboard"
        invoke-virtual {{p0, v0}}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
        move-result-object v0
        check-cast v0, Landroid/content/ClipboardManager;
        if-eqz v0, :no
        invoke-virtual {{v0}}, Landroid/content/ClipboardManager;->getPrimaryClip()Landroid/content/ClipData;
        move-result-object v0
        if-eqz v0, :no
        invoke-virtual {{v0}}, Landroid/content/ClipData;->getItemCount()I
        move-result v1
        if-lez v1, :no
        const/4 v1, 0x0
        invoke-virtual {{v0, v1}}, Landroid/content/ClipData;->getItemAt(I)Landroid/content/ClipData$Item;
        move-result-object v0
        invoke-virtual {{v0, p0}}, Landroid/content/ClipData$Item;->coerceToText(Landroid/content/Context;)Ljava/lang/CharSequence;
        move-result-object v0
        if-eqz v0, :no
        invoke-virtual {{v0}}, Ljava/lang/Object;->toString()Ljava/lang/String;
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
        # Keep the last JSON theme independently so switching back from a graphic
        # theme restores it instead of clearing it.
        const-string v2, "json_user"
        invoke-interface {{v1, v2, v0}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
        move-result-object v1
        # JSON and graphic renderers are mutually exclusive. Importing/resetting
        # a JSON theme must leave graphic_theme_id intact but deactivate it.
        const-string v2, "mode"
        const-string v3, "json"
        invoke-interface {{v1, v2, v3}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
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
        const-string v1, "mode"
        const-string v2, "json"
        invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
        move-result-object v1
        const-string v2, "graphic"
        invoke-virtual {{v2, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
        move-result v1
        if-nez v1, :end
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

if not IMPORT_ONLY:
    # 3. The main screen is XML Views (activity_main), Compose colors never reach it
    main = one("su/happ/proxyutility/feature/main/MainActivity")
    s = main.read_text()
    s, n = re.subn(r"    invoke-virtual \{([vp]\d+), [vp]\d+\}, Landroidx/appcompat/app/AppCompatActivity;->setContentView\(Landroid/view/View;\)V\n",
        lambda m: m[0] + f"\n    invoke-static {{{m[1]}}}, {T}->styleMain(Landroid/app/Activity;)V\n", s)
    assert n == 1, n
    main.write_text(s)
    
    
    P = "Lsu/happ/proxyutility/plus/JsonPainter;"
    G = "Lsu/happ/proxyutility/plus/JsonGradient;"
    f = plus / "JsonTheme.smali"
    s = f.read_text()
    for name in ("color(", "parse("):
        s = s.replace(".method private static " + name, ".method public static " + name)
    s += f"""
    .method public static styleMain(Landroid/app/Activity;)V
        .locals 3
        invoke-static {{}}, {T}->context()Landroid/content/Context;
        move-result-object v0
        invoke-static {{v0}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
        move-result-object v0
        const-string v1, "mode"
        const-string v2, "json"
        invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
        move-result-object v0
        const-string v1, "graphic"
        invoke-virtual {{v1, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
        move-result v0
        if-nez v0, :skip_graphic
        new-instance v0, {P}
        invoke-direct {{v0, p0}}, {P}-><init>(Landroid/app/Activity;)V
        invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
        move-result-object v1
        invoke-virtual {{v1}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
        move-result-object v1
        invoke-virtual {{v1, v0}}, Landroid/view/View;->post(Ljava/lang/Runnable;)Z
        :skip_graphic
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
    rule("btn_power_disconnect", 1, "buttonTextColor")
    rule("btn_power_connected_time", 1, "buttonTimerColor")
    rule("btn_ai_helper btn_clipboard btn_qr_code", 0, "buttonColor")
    rule("btn_ai_helper btn_clipboard btn_qr_code", 1, "buttonTextColor")
    rule("config_group_collapsed_part", 0, "subsHeaderColor")
    rule("config_group_name", 1, "disclosureHeaderTextColor")
    rule("config_group_description", 1, "disclosureSubHeaderTextColor")
    rule("config_group_expand_collapse", 2, "serverRowChevronColor")
    rule("config_group_refresh config_group_pin", 2, "subHeaderButtonColor")
    rule("config_group_ping", 2, "buttonTimerColor")
    rule("config_group_more", 2, "additionalOptionsButtonColor")
    rule("config_group_meta_info config_group_meta_info_layout config_group_meta_info_announce_layout", 0, "subscriptionInfoBackgroundColor")
    rule("config_group_meta_progress", 0, "subscriptionTrafficBackgroundColor")
    rule("traffic_count expire_text announce_text sub_info_text", 1, "subscriptionInfoTextColor")
    rule("icon_web_page", 3, "profileWebPageIconColor")
    rule("icon_link", 2, "supportIconColor")
    rule("config_name", 1, "serverRowTitleTextColor")
    rule("config_description tv_config_affiliation_info", 1, "serverRowSubTitleTextColor")
    rule("btn_power_circle", 3, "elipseColors")
    rule("tv_test_current_config", 1, "buttonTimerColor")
    rule("config_edit", 2, "serverRowChevronColor")
    # Subtle separators and selected marker: subtitle color at 0x26 alpha.
    rule("config_activated", 0, "serverRowChevronColor")
    rule("divider_top divider_middle divider_bottom", 4, "serverRowSubTitleTextColor")
    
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
        .locals 4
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
        invoke-static {{v2}}, {G}->background(Lorg/json/JSONObject;)Landroid/graphics/drawable/Drawable;
        move-result-object v2
        if-eqz v2, :no_bg
        invoke-virtual {{v1, v2}}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V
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
        const-string v1, "btn_power"
        invoke-virtual {{v0, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
        move-result v1
        if-eqz v1, :not_power
        iget-object v1, p0, {P}->json:Lorg/json/JSONObject;
        invoke-static {{p1, v1}}, Lsu/happ/proxyutility/plus/JsonPower;->attach(Landroid/view/View;Lorg/json/JSONObject;)V
        :not_power
    """ + body + f"""    return-void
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
        instance-of v2, p1, Lcom/tistory/zladnrms/roundablelayout/RoundableLayout;
        if-eqz v2, :ordinary_bg
        check-cast p1, Lcom/tistory/zladnrms/roundablelayout/RoundableLayout;
        invoke-virtual {{p1, v0}}, Lcom/tistory/zladnrms/roundablelayout/RoundableLayout;->setBackgroundColor(I)V
        return-void
        :ordinary_bg
        invoke-virtual {{p1}}, Landroid/view/View;->getBackground()Landroid/graphics/drawable/Drawable;
        move-result-object v2
        if-nez v2, :tint
        invoke-virtual {{p1, v0}}, Landroid/view/View;->setBackgroundColor(I)V
        return-void
        :tint
        invoke-virtual {{p1, v1}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
        return-void
        :not_bg
        const/4 v2, 0x4
        if-ne p3, v2, :not_alpha_bg
        const v2, 0x00ffffff
        and-int/2addr v0, v2
        const v2, 0x26000000
        or-int/2addr v0, v2
        invoke-static {{v0}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
        move-result-object v1
        invoke-virtual {{p1, v1}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
        return-void
        :not_alpha_bg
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
        if-eqz v2, :circle_bg
        check-cast p1, Landroid/widget/ImageView;
        sget-object v2, Landroid/graphics/PorterDuff$Mode;->SRC_IN:Landroid/graphics/PorterDuff$Mode;
        invoke-virtual {{p1, v0, v2}}, Landroid/widget/ImageView;->setColorFilter(ILandroid/graphics/PorterDuff$Mode;)V
        return-void
        :circle_bg
        invoke-virtual {{p1, v1}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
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
        and-int/2addr v5, v6
        const/4 v6, 0x2
        new-array v6, v6, [I
        const/high16 v7, 0x30000000
        or-int/2addr v7, v5
        const/4 v8, 0x0
        aput v7, v6, v8
        const/4 v8, 0x1
        aput v5, v6, v8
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
    
W = "Lsu/happ/proxyutility/plus/JsonPower;"
(plus / "JsonPower.smali").write_text(f""".class public final {W}
.super Ljava/lang/Object;
.implements Landroid/view/ViewTreeObserver$OnPreDrawListener;

.field private static last:Ljava/lang/ref/WeakReference;
.field private final view:Landroid/widget/ImageView;
.field private final json:Lorg/json/JSONObject;
.field private seen:Landroid/graphics/drawable/Drawable;

.method private constructor <init>(Landroid/widget/ImageView;Lorg/json/JSONObject;)V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {W}->view:Landroid/widget/ImageView;
    iput-object p2, p0, {W}->json:Lorg/json/JSONObject;
    return-void
.end method

.method public static attach(Landroid/view/View;Lorg/json/JSONObject;)V
    .locals 2
    instance-of v0, p0, Landroid/widget/ImageView;
    if-eqz v0, :done
    sget-object v0, {W}->last:Ljava/lang/ref/WeakReference;
    if-eqz v0, :new
    invoke-virtual {{v0}}, Ljava/lang/ref/WeakReference;->get()Ljava/lang/Object;
    move-result-object v0
    if-eq v0, p0, :done
    :new
    new-instance v0, Ljava/lang/ref/WeakReference;
    invoke-direct {{v0, p0}}, Ljava/lang/ref/WeakReference;-><init>(Ljava/lang/Object;)V
    sput-object v0, {W}->last:Ljava/lang/ref/WeakReference;
    move-object v0, p0
    check-cast v0, Landroid/widget/ImageView;
    new-instance v1, {W}
    invoke-direct {{v1, v0, p1}}, {W}-><init>(Landroid/widget/ImageView;Lorg/json/JSONObject;)V
    invoke-virtual {{p0}}, Landroid/view/View;->getViewTreeObserver()Landroid/view/ViewTreeObserver;
    move-result-object v0
    invoke-virtual {{v0, v1}}, Landroid/view/ViewTreeObserver;->addOnPreDrawListener(Landroid/view/ViewTreeObserver$OnPreDrawListener;)V
    :done
    return-void
.end method

# the app swaps the picture for each VPN state; refilter only when it changes
.method public onPreDraw()Z
    .locals 3
    iget-object v0, p0, {W}->view:Landroid/widget/ImageView;
    invoke-virtual {{v0}}, Landroid/widget/ImageView;->getDrawable()Landroid/graphics/drawable/Drawable;
    move-result-object v1
    iget-object v2, p0, {W}->seen:Landroid/graphics/drawable/Drawable;
    if-eq v1, v2, :done
    iput-object v1, p0, {W}->seen:Landroid/graphics/drawable/Drawable;
    :try_start
    invoke-direct {{p0, v1}}, {W}->filter(Landroid/graphics/drawable/Drawable;)Landroid/graphics/ColorFilter;
    move-result-object v2
    invoke-virtual {{v0, v2}}, Landroid/widget/ImageView;->setColorFilter(Landroid/graphics/ColorFilter;)V
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    :done
    const/4 v0, 0x1
    return v0
    :fail
    move-exception v0
    const/4 v0, 0x1
    return v0
.end method

.method private static lum(I)F
    .locals 3
    invoke-static {{p0}}, Landroid/graphics/Color;->red(I)I
    move-result v0
    int-to-float v0, v0
    const v1, 0x3e991687    # 0.299f
    mul-float/2addr v0, v1
    invoke-static {{p0}}, Landroid/graphics/Color;->green(I)I
    move-result v1
    int-to-float v1, v1
    const v2, 0x3f1645a2    # 0.587f
    mul-float/2addr v1, v2
    add-float/2addr v0, v1
    invoke-static {{p0}}, Landroid/graphics/Color;->blue(I)I
    move-result v1
    int-to-float v1, v1
    const v2, 0x3de978d5    # 0.114f
    mul-float/2addr v1, v2
    add-float/2addr v0, v1
    return v0
.end method

# face of the button -> buttonColor, power symbol -> powerIconColor, rings keep their relative shade
.method private filter(Landroid/graphics/drawable/Drawable;)Landroid/graphics/ColorFilter;
    .locals 13
    const/4 v0, 0x0
    # The app wraps its on/off power images in a TransitionDrawable.
    # Recolor both layers; bitmap layers retain separate face/icon colors,
    # vector layers fall back to the requested powerIconColor.
    instance-of v1, p1, Landroid/graphics/drawable/TransitionDrawable;
    if-eqz v1, :bitmap
    check-cast p1, Landroid/graphics/drawable/TransitionDrawable;
    const/4 v1, 0x0
    invoke-virtual {{p1, v1}}, Landroid/graphics/drawable/TransitionDrawable;->getDrawable(I)Landroid/graphics/drawable/Drawable;
    move-result-object v2
    invoke-direct {{p0, v2}}, Lsu/happ/proxyutility/plus/JsonPower;->applyLayer(Landroid/graphics/drawable/Drawable;)V
    const/4 v1, 0x1
    invoke-virtual {{p1, v1}}, Landroid/graphics/drawable/TransitionDrawable;->getDrawable(I)Landroid/graphics/drawable/Drawable;
    move-result-object v2
    invoke-direct {{p0, v2}}, Lsu/happ/proxyutility/plus/JsonPower;->applyLayer(Landroid/graphics/drawable/Drawable;)V
    const/4 v0, 0x0
    return-object v0
    :bitmap
    instance-of v1, p1, Landroid/graphics/drawable/BitmapDrawable;
    if-eqz v1, :none
    check-cast p1, Landroid/graphics/drawable/BitmapDrawable;
    invoke-virtual {{p1}}, Landroid/graphics/drawable/BitmapDrawable;->getBitmap()Landroid/graphics/Bitmap;
    move-result-object v1
    iget-object v2, p0, {W}->json:Lorg/json/JSONObject;
    const-string v3, "buttonColor"
    invoke-static {{v2, v3}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v3
    if-eqz v3, :none
    const-string v4, "powerIconColor"
    invoke-static {{v2, v4}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v4
    if-eqz v4, :none
    invoke-virtual {{v1}}, Landroid/graphics/Bitmap;->getWidth()I
    move-result v5
    invoke-virtual {{v1}}, Landroid/graphics/Bitmap;->getHeight()I
    move-result v6
    mul-int/lit8 v7, v5, 0x20
    div-int/lit8 v7, v7, 0x64
    div-int/lit8 v8, v6, 0x2
    invoke-virtual {{v1, v7, v8}}, Landroid/graphics/Bitmap;->getPixel(II)I
    move-result v7
    invoke-static {{v7}}, {W}->lum(I)F
    move-result v7    # v7 = face
    move v8, v7       # v8 = symbol: the pixel that differs most from the face
    div-int/lit8 v5, v5, 0x2
    mul-int/lit8 v9, v6, 0x1e
    div-int/lit8 v9, v9, 0x64
    mul-int/lit8 v6, v6, 0x3c
    div-int/lit8 v6, v6, 0x64
    :scan
    if-ge v9, v6, :scanned
    invoke-virtual {{v1, v5, v9}}, Landroid/graphics/Bitmap;->getPixel(II)I
    move-result v10
    invoke-static {{v10}}, Landroid/graphics/Color;->alpha(I)I
    move-result v11
    const/16 v12, 0xc8
    if-lt v11, v12, :next
    invoke-static {{v10}}, {W}->lum(I)F
    move-result v10
    sub-float v11, v10, v7
    invoke-static {{v11}}, Ljava/lang/Math;->abs(F)F
    move-result v11
    sub-float v12, v8, v7
    invoke-static {{v12}}, Ljava/lang/Math;->abs(F)F
    move-result v12
    cmpl-float v11, v11, v12
    if-lez v11, :next
    move v8, v10
    :next
    add-int/lit8 v9, v9, 0x1
    goto :scan
    :scanned
    sub-float/2addr v7, v8    # v7 = face - symbol
    invoke-static {{v7}}, Ljava/lang/Math;->abs(F)F
    move-result v1
    const/high16 v2, 0x41000000    # 8.0f
    cmpg-float v1, v1, v2
    if-ltz v1, :none
    invoke-virtual {{v3}}, Ljava/lang/Long;->longValue()J
    move-result-wide v1
    const/16 v5, 0x20
    ushr-long/2addr v1, v5
    long-to-int v3, v1    # button ARGB
    invoke-virtual {{v4}}, Ljava/lang/Long;->longValue()J
    move-result-wide v1
    ushr-long/2addr v1, v5
    long-to-int v4, v1    # icon ARGB
    const/16 v1, 0x14
    new-array v1, v1, [F
    const/high16 v2, 0x3f800000    # 1.0f
    const/16 v5, 0x12
    aput v2, v1, v5
    const/4 v2, 0x0    # channel 0..2 = R, G, B
    :channel
    const/4 v5, 0x3
    if-ge v2, v5, :built
    mul-int/lit8 v5, v2, 0x8
    rsub-int/lit8 v5, v5, 0x10
    ushr-int v6, v3, v5
    and-int/lit16 v6, v6, 0xff
    ushr-int v5, v4, v5
    and-int/lit16 v5, v5, 0xff
    sub-int/2addr v6, v5
    int-to-float v6, v6
    div-float/2addr v6, v7    # k = (button - icon) / (face - symbol)
    int-to-float v5, v5
    mul-float v9, v6, v8
    sub-float/2addr v5, v9    # offset = icon - k * symbol
    mul-int/lit8 v9, v2, 0x5
    const v10, 0x3e991687
    mul-float/2addr v10, v6
    aput v10, v1, v9
    add-int/lit8 v9, v9, 0x1
    const v10, 0x3f1645a2
    mul-float/2addr v10, v6
    aput v10, v1, v9
    add-int/lit8 v9, v9, 0x1
    const v10, 0x3de978d5
    mul-float/2addr v10, v6
    aput v10, v1, v9
    add-int/lit8 v9, v9, 0x2
    aput v5, v1, v9
    add-int/lit8 v2, v2, 0x1
    goto :channel
    :built
    new-instance v0, Landroid/graphics/ColorMatrixColorFilter;
    invoke-direct {{v0, v1}}, Landroid/graphics/ColorMatrixColorFilter;-><init>([F)V
    :none
    return-object v0
.end method

.method private applyLayer(Landroid/graphics/drawable/Drawable;)V
    .locals 4
    if-eqz p1, :end
    invoke-direct {{p0, p1}}, Lsu/happ/proxyutility/plus/JsonPower;->filter(Landroid/graphics/drawable/Drawable;)Landroid/graphics/ColorFilter;
    move-result-object v0
    if-eqz v0, :fallback
    invoke-virtual {{p1, v0}}, Landroid/graphics/drawable/Drawable;->setColorFilter(Landroid/graphics/ColorFilter;)V
    return-void
    :fallback
    iget-object v0, p0, Lsu/happ/proxyutility/plus/JsonPower;->json:Lorg/json/JSONObject;
    const-string v1, "powerIconColor"
    invoke-static {{v0, v1}}, Lsu/happ/proxyutility/plus/JsonTheme;->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v0
    if-eqz v0, :end
    invoke-virtual {{v0}}, Ljava/lang/Long;->longValue()J
    move-result-wide v0
    const/16 v2, 0x20
    ushr-long/2addr v0, v2
    long-to-int v0, v0
    sget-object v1, Landroid/graphics/PorterDuff$Mode;->SRC_IN:Landroid/graphics/PorterDuff$Mode;
    invoke-virtual {{p1, v0, v1}}, Landroid/graphics/drawable/Drawable;->setColorFilter(ILandroid/graphics/PorterDuff$Mode;)V
    :end
    return-void
.end method
""")

# Server adapter supplies the exact selected/unselected drawable resource.
wg = one("wg7")
ws = wg.read_text()
ws, wn = re.subn(r"invoke-virtual \{([vp]\d+), ([vp]\d+)\}, Landroid/view/View;->setBackgroundResource\(I\)V",
                lambda m: f"invoke-static {{{m[1]}, {m[2]}}}, {T}->rowBackground(Landroid/view/View;I)V", ws)
assert wn >= 1, wn
wg.write_text(ws)
move_to_classes3(wg)

f = plus / "JsonTheme.smali"
f.write_text(f.read_text() + f"""
.method public static rowBackground(Landroid/view/View;I)V
.locals 5
:try_start
invoke-virtual {{p0}}, Landroid/view/View;->getContext()Landroid/content/Context;
move-result-object v0
invoke-static {{v0}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
move-result-object v0
const-string v1, "mode"
const-string v2, "json"
invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
move-result-object v0
const-string v1, "graphic"
invoke-virtual {{v1, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
move-result v0
if-nez v0, :original
invoke-virtual {{p0}}, Landroid/view/View;->getResources()Landroid/content/res/Resources;
move-result-object v0
invoke-virtual {{v0, p1}}, Landroid/content/res/Resources;->getResourceEntryName(I)Ljava/lang/String;
move-result-object v0
const-string v1, "bg_server_config"
invoke-virtual {{v0, v1}}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z
move-result v1
if-eqz v1, :original
const-string v1, "selected"
invoke-virtual {{v0, v1}}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
move-result v1
const-string v0, "serverRowBackgroundColor"
if-eqz v1, :key
const-string v0, "selectedServerRowColor"
:key
invoke-virtual {{p0}}, Landroid/view/View;->getContext()Landroid/content/Context;
move-result-object v1
invoke-static {{v1}}, {T}->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
move-result-object v1
const-string v2, "json"
const-string v3, ""
invoke-interface {{v1, v2, v3}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
move-result-object v1
new-instance v2, Lorg/json/JSONObject;
invoke-direct {{v2, v1}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
invoke-static {{v2, v0}}, {T}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
move-result-object v0
if-eqz v0, :original
invoke-virtual {{v0}}, Ljava/lang/Long;->longValue()J
move-result-wide v0
const/16 v2, 0x20
ushr-long/2addr v0, v2
long-to-int v0, v0
invoke-static {{v0}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
move-result-object v0
invoke-virtual {{p0, v0}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
:try_end
.catch Ljava/lang/Exception; {{:try_start .. :try_end}} :original
return-void
:original
invoke-virtual {{p0, p1}}, Landroid/view/View;->setBackgroundResource(I)V
return-void
.end method
""")

move_to_classes3(main)
move_to_classes3(bc)

# 4. Fast scrolling: RecyclerView adds rows without a global layout, so also paint before each frame.
#    Every repeated write is skipped when nothing changed, otherwise pre-draw would redraw forever.
jp = root / "smali_classes3/su/happ/proxyutility/plus/JsonPainter.smali"
if jp.exists():
    J = "Lsu/happ/proxyutility/plus/JsonPainter;"
    t = jp.read_text()
    t, n = re.subn(r"(\.implements Landroid/view/ViewTreeObserver\$OnGlobalLayoutListener;\n)",
                   lambda m: m[1] + ".implements Landroid/view/ViewTreeObserver$OnPreDrawListener;\n", t)
    assert n == 1
    t, n = re.subn(r"( *invoke-virtual \{v1, p0\}, Landroid/view/ViewTreeObserver;->addOnGlobalLayoutListener\([^\n]*\n)",
                   lambda m: m[1] + "    invoke-virtual {v1, p0}, Landroid/view/ViewTreeObserver;->addOnPreDrawListener(Landroid/view/ViewTreeObserver$OnPreDrawListener;)V\n", t)
    assert n == 1
    for owner, name, sig, helper, hsig in (
        ("android/view/View", "setBackgroundTintList", "Landroid/content/res/ColorStateList;", "bgTint", "Landroid/view/View;Landroid/content/res/ColorStateList;"),
        ("android/widget/ImageView", "setImageTintList", "Landroid/content/res/ColorStateList;", "imageTint", "Landroid/widget/ImageView;Landroid/content/res/ColorStateList;"),
        ("android/widget/ImageView", "setColorFilter", "ILandroid/graphics/PorterDuff$Mode;", "filter", "Landroid/widget/ImageView;ILandroid/graphics/PorterDuff$Mode;"),
        ("com/tistory/zladnrms/roundablelayout/RoundableLayout", "setBackgroundColor", "I", "card", "Lcom/tistory/zladnrms/roundablelayout/RoundableLayout;I"),
    ):
        t, n = re.subn(r"invoke-virtual (\{[^}]*\}), L" + re.escape(owner) + ";->" + name + r"\(" + re.escape(sig) + r"\)V",
                       lambda m: f"invoke-static {m[1]}, {J}->{helper}({hsig})V", t)
        assert n >= 1, name
    t += f"""
.method public onPreDraw()Z
    .locals 1
    invoke-virtual {{p0}}, {J}->onGlobalLayout()V
    const/4 v0, 0x1
    return v0
.end method

.method private static bgTint(Landroid/view/View;Landroid/content/res/ColorStateList;)V
    .locals 2
    invoke-virtual {{p0}}, Landroid/view/View;->getBackgroundTintList()Landroid/content/res/ColorStateList;
    move-result-object v0
    if-eqz v0, :set
    invoke-virtual {{v0}}, Landroid/content/res/ColorStateList;->getDefaultColor()I
    move-result v0
    invoke-virtual {{p1}}, Landroid/content/res/ColorStateList;->getDefaultColor()I
    move-result v1
    if-eq v0, v1, :done
    :set
    invoke-virtual {{p0, p1}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
    :done
    return-void
.end method

.method private static imageTint(Landroid/widget/ImageView;Landroid/content/res/ColorStateList;)V
    .locals 2
    invoke-virtual {{p0}}, Landroid/widget/ImageView;->getImageTintList()Landroid/content/res/ColorStateList;
    move-result-object v0
    if-eqz v0, :set
    invoke-virtual {{v0}}, Landroid/content/res/ColorStateList;->getDefaultColor()I
    move-result v0
    invoke-virtual {{p1}}, Landroid/content/res/ColorStateList;->getDefaultColor()I
    move-result v1
    if-eq v0, v1, :done
    :set
    invoke-virtual {{p0, p1}}, Landroid/widget/ImageView;->setImageTintList(Landroid/content/res/ColorStateList;)V
    :done
    return-void
.end method

# true when this view already received this color
.method private static seen(Landroid/view/View;I)Z
    .locals 3
    sget-object v0, {J}->painted:Ljava/util/WeakHashMap;
    if-nez v0, :has
    new-instance v0, Ljava/util/WeakHashMap;
    invoke-direct {{v0}}, Ljava/util/WeakHashMap;-><init>()V
    sput-object v0, {J}->painted:Ljava/util/WeakHashMap;
    :has
    invoke-static {{p1}}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v1
    invoke-virtual {{v0, p0, v1}}, Ljava/util/WeakHashMap;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v2
    invoke-virtual {{v1, v2}}, Ljava/lang/Integer;->equals(Ljava/lang/Object;)Z
    move-result v0
    return v0
.end method

.method private static filter(Landroid/widget/ImageView;ILandroid/graphics/PorterDuff$Mode;)V
    .locals 1
    invoke-static {{p0, p1}}, {J}->seen(Landroid/view/View;I)Z
    move-result v0
    if-nez v0, :done
    invoke-virtual {{p0, p1, p2}}, Landroid/widget/ImageView;->setColorFilter(ILandroid/graphics/PorterDuff$Mode;)V
    :done
    return-void
.end method

.method private static card(Lcom/tistory/zladnrms/roundablelayout/RoundableLayout;I)V
    .locals 1
    invoke-static {{p0, p1}}, {J}->seen(Landroid/view/View;I)Z
    move-result v0
    if-nez v0, :done
    invoke-virtual {{p0, p1}}, Lcom/tistory/zladnrms/roundablelayout/RoundableLayout;->setBackgroundColor(I)V
    :done
    return-void
.end method
"""
    # the helpers themselves must keep calling the framework setters; fields go before the methods
    t = t.replace(".method public constructor <init>", ".field private static painted:Ljava/util/WeakHashMap;\n\n.method public constructor <init>", 1)
    jp.write_text(t)


# 5. The line between servers is its own layout (item_server_spacer) whose View has no id:
#    give it one that the divider rule already paints.
spacer = root / "res/layout/item_server_spacer.xml"
x, n = re.subn(r"<View ", '<View android:id="@id/divider_top" ', spacer.read_text(), count=1)
assert n == 1, "item_server_spacer.xml changed"
spacer.write_text(x)

# elipseColors is an array: color() takes its first entry
jt = root / "smali_classes3/su/happ/proxyutility/plus/JsonTheme.smali"
if jt.exists():
    R = "Lsu/happ/proxyutility/plus/JsonTheme;"
    t = jt.read_text()
    a = re.search(r"\.method public static color\(", t).start()
    b = t.index(".end method", a)
    body, n = re.subn(r"invoke-virtual \{p0, p1\}, Lorg/json/JSONObject;->optString\(Ljava/lang/String;\)Ljava/lang/String;",
                      f"invoke-static {{p0, p1}}, {R}->raw(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/String;", t[a:b])
    assert n == 1
    t = t[:a] + body + t[b:] + f"""
.method private static raw(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/String;
    .locals 2
    invoke-virtual {{p0, p1}}, Lorg/json/JSONObject;->optJSONArray(Ljava/lang/String;)Lorg/json/JSONArray;
    move-result-object v0
    if-eqz v0, :plain
    const/4 v1, 0x0
    invoke-virtual {{v0, v1}}, Lorg/json/JSONArray;->optString(I)Ljava/lang/String;
    move-result-object v0
    return-object v0
    :plain
    invoke-virtual {{p0, p1}}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method
"""
    jt.write_text(t)


# 6. Performance and server cards.
T6 = "Lsu/happ/proxyutility/plus/JsonTheme;"
jp = root / "smali_classes3/su/happ/proxyutility/plus/JsonPainter.smali"
jt = root / "smali_classes3/su/happ/proxyutility/plus/JsonTheme.smali"
if jp.exists() and jt.exists():
    # walk the screen only on layout and scroll, never on every frame (ping/connect animate constantly)
    t = jp.read_text()
    for old, new in (("Landroid/view/ViewTreeObserver$OnPreDrawListener;", "Landroid/view/ViewTreeObserver$OnScrollChangedListener;"),
                     ("->addOnPreDrawListener(", "->addOnScrollChangedListener(")):
        assert old in t, old
        t = t.replace(old, new)
    t, n = re.subn(r"\.method public onPreDraw\(\)Z.*?\.end method",
                   """.method public onScrollChanged()V
    .locals 0
    invoke-virtual {p0}, Lsu/happ/proxyutility/plus/JsonPainter;->onGlobalLayout()V
    return-void
.end method""", t, flags=re.S)
    assert n == 1
    jp.write_text(t)

    t = jt.read_text()
    # parse each color string and the theme JSON once, not for every view and every row bind
    t, n = re.subn(r"\.method public static parse\(Ljava/lang/String;\)", ".method private static parseRaw(Ljava/lang/String;)", t)
    assert n == 1
    # card color must be a real background: a tint over the transparent row drawable is invisible
    a = re.search(r"\.method public static rowBackground\(", t).start()
    b = t.index(".end method", a)
    body = t[a:b]
    body, n = re.subn(r"invoke-static \{v0\}, Landroid/content/res/ColorStateList;->valueOf\(I\)Landroid/content/res/ColorStateList;\s+move-result-object v0\s+invoke-virtual \{p0, v0\}, Landroid/view/View;->setBackgroundTintList\(Landroid/content/res/ColorStateList;\)V",
                      "invoke-virtual {p0, v0}, Landroid/view/View;->setBackgroundColor(I)V", body)
    assert n == 1, "rowBackground changed"
    body, n = re.subn(r"new-instance v2, Lorg/json/JSONObject;\s+invoke-direct \{v2, v1\}, Lorg/json/JSONObject;-><init>\(Ljava/lang/String;\)V",
                      f"invoke-static {{v1}}, {T6}->json(Ljava/lang/String;)Lorg/json/JSONObject;\n    move-result-object v2", body)
    assert n == 1
    t = t[:a] + body + t[b:]
    t += f"""
.method public static parse(Ljava/lang/String;)Ljava/lang/Long;
    .locals 2
    sget-object v0, {T6}->colors:Ljava/util/HashMap;
    if-nez v0, :has
    new-instance v0, Ljava/util/HashMap;
    invoke-direct {{v0}}, Ljava/util/HashMap;-><init>()V
    sput-object v0, {T6}->colors:Ljava/util/HashMap;
    :has
    invoke-virtual {{v0, p0}}, Ljava/util/HashMap;->get(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v1
    check-cast v1, Ljava/lang/Long;
    if-nez v1, :done
    invoke-static {{p0}}, {T6}->parseRaw(Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v1
    invoke-virtual {{v0, p0, v1}}, Ljava/util/HashMap;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    :done
    return-object v1
.end method

.method private static json(Ljava/lang/String;)Lorg/json/JSONObject;
    .locals 2
    sget-object v0, {T6}->lastText:Ljava/lang/String;
    invoke-virtual {{p0, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :fresh
    sget-object v0, {T6}->lastJson:Lorg/json/JSONObject;
    return-object v0
    :fresh
    new-instance v0, Lorg/json/JSONObject;
    invoke-direct {{v0, p0}}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V
    sput-object v0, {T6}->lastJson:Lorg/json/JSONObject;
    sput-object p0, {T6}->lastText:Ljava/lang/String;
    return-object v0
.end method
"""
    t = t.replace(".super Ljava/lang/Object;\n", ".super Ljava/lang/Object;\n\n.field private static colors:Ljava/util/HashMap;\n.field private static lastText:Ljava/lang/String;\n.field private static lastJson:Lorg/json/JSONObject;\n", 1)
    jt.write_text(t)


# 7. Black power button on state change, and cheaper walk while scrolling.
pw = root / "smali_classes3/su/happ/proxyutility/plus/JsonPower.smali"
jp = root / "smali_classes3/su/happ/proxyutility/plus/JsonPainter.smali"
if pw.exists() and jp.exists():
    W = "Lsu/happ/proxyutility/plus/JsonPower;"
    t = pw.read_text()
    # a layer that cannot be filtered (e.g. a nested TransitionDrawable) must stay as it is,
    # not be flooded with powerIconColor
    t, n = re.subn(r"(?m)^\s*:fallback\s*\n.*?(?=^\s*:end\s*\n)", "    :fallback\n", t, flags=re.S)
    assert n == 1, "applyLayer changed"
    # clear the view filter BEFORE filtering the layers, otherwise it wipes them afterwards
    t, n = re.subn(r"( *)(invoke-direct \{p0, v1\}, " + re.escape(W) + r"->filter\(Landroid/graphics/drawable/Drawable;\)Landroid/graphics/ColorFilter;\s+move-result-object v2\n)(\s*)(invoke-virtual \{v0, v2\}, Landroid/widget/ImageView;->setColorFilter\(Landroid/graphics/ColorFilter;\)V\n)",
                   lambda m: f"{m[1]}invoke-virtual {{v0}}, Landroid/widget/ImageView;->clearColorFilter()V\n{m[1]}{m[2]}{m[3]}if-eqz v2, :keep_layers\n{m[3]}{m[4]}{m[3]}:keep_layers\n", t)
    assert n == 1, "onPreDraw changed"
    pw.write_text(t)

    J = "Lsu/happ/proxyutility/plus/JsonPainter;"
    t = jp.read_text()
    t, n = re.subn(r"invoke-virtual \{v1, v0\}, Landroid/content/res/Resources;->getResourceEntryName\(I\)Ljava/lang/String;",
                   f"invoke-static {{v1, v0}}, {J}->entry(Landroid/content/res/Resources;I)Ljava/lang/String;", t)
    assert n == 1
    t += f"""
.method private static entry(Landroid/content/res/Resources;I)Ljava/lang/String;
    .locals 2
    sget-object v0, {J}->entries:Landroid/util/SparseArray;
    if-nez v0, :has
    new-instance v0, Landroid/util/SparseArray;
    invoke-direct {{v0}}, Landroid/util/SparseArray;-><init>()V
    sput-object v0, {J}->entries:Landroid/util/SparseArray;
    :has
    invoke-virtual {{v0, p1}}, Landroid/util/SparseArray;->get(I)Ljava/lang/Object;
    move-result-object v1
    check-cast v1, Ljava/lang/String;
    if-nez v1, :done
    invoke-virtual {{p0, p1}}, Landroid/content/res/Resources;->getResourceEntryName(I)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {{v0, p1, v1}}, Landroid/util/SparseArray;->put(ILjava/lang/Object;)V
    :done
    return-object v1
.end method
"""
    t = t.replace(".method public constructor <init>", ".field private static entries:Landroid/util/SparseArray;\n\n.method public constructor <init>", 1)
    jp.write_text(t)


# 8. Ping and connect relayout the list nonstop: paint at most every 150 ms.
#    "liteMode": true in the theme JSON skips the screen painter completely (for comparing lags).
jp = root / "smali_classes3/su/happ/proxyutility/plus/JsonPainter.smali"
if jp.exists():
    J = "Lsu/happ/proxyutility/plus/JsonPainter;"
    K = "Lsu/happ/proxyutility/plus/JsonTick;"
    t = jp.read_text()
    t, n = re.subn(r"\.method public onGlobalLayout\(\)V", ".method public paintNow()V", t)
    assert n == 1
    t, n = re.subn(r"(invoke-virtual \{p0\}, " + re.escape(J) + r"->)onGlobalLayout(\(\)V\s+invoke-virtual \{v1\}, Landroid/view/View;->getViewTreeObserver)",
                   r"\1paintNow\2", t)
    assert n == 1, "run() changed"
    t, n = re.subn(r"(invoke-direct \{v2, v1\}, Lorg/json/JSONObject;-><init>\(Ljava/lang/String;\)V\n)",
                   lambda m: m[1] + """    const-string v3, "liteMode"
    invoke-virtual {v2, v3}, Lorg/json/JSONObject;->optBoolean(Ljava/lang/String;)Z
    move-result v3
    if-eqz v3, :full_mode
    const v1, 0x1020002
    invoke-virtual {v0, v1}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v1
    check-cast v1, Landroid/view/ViewGroup;
    const/4 v3, 0x0
    invoke-virtual {v1, v3}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v1
    invoke-static {v2}, Lsu/happ/proxyutility/plus/JsonGradient;->background(Lorg/json/JSONObject;)Landroid/graphics/drawable/Drawable;
    move-result-object v2
    invoke-virtual {v1, v2}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V
    return-void
    :full_mode
""", t)
    assert n == 1, n
    t += f"""
.method public onGlobalLayout()V
    .locals 8
    iget-boolean v0, p0, {J}->pending:Z
    if-nez v0, :done
    invoke-static {{}}, Landroid/os/SystemClock;->uptimeMillis()J
    move-result-wide v0
    iget-wide v2, p0, {J}->paintedAt:J
    sub-long v2, v0, v2
    const-wide/16 v4, 0x96
    cmp-long v6, v2, v4
    if-ltz v6, :later
    iput-wide v0, p0, {J}->paintedAt:J
    invoke-virtual {{p0}}, {J}->paintNow()V
    goto :done
    :later
    iget-object v6, p0, {J}->root:Landroid/view/View;
    if-eqz v6, :done
    const/4 v7, 0x1
    iput-boolean v7, p0, {J}->pending:Z
    new-instance v7, {K}
    invoke-direct {{v7, p0}}, {K}-><init>({J})V
    invoke-virtual {{v6, v7, v4, v5}}, Landroid/view/View;->postDelayed(Ljava/lang/Runnable;J)Z
    :done
    return-void
.end method

# the postponed pass, so the last change is never left unpainted
.method public tick()V
    .locals 2
    const/4 v0, 0x0
    iput-boolean v0, p0, {J}->pending:Z
    invoke-static {{}}, Landroid/os/SystemClock;->uptimeMillis()J
    move-result-wide v0
    iput-wide v0, p0, {J}->paintedAt:J
    invoke-virtual {{p0}}, {J}->paintNow()V
    return-void
.end method
"""
    t = t.replace(".method public constructor <init>", ".field private pending:Z\n.field private paintedAt:J\n\n.method public constructor <init>", 1)
    jp.write_text(t)
    (jp.parent / "JsonTick.smali").write_text(f""".class public final {K}
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;

.field private final painter:{J}

.method public constructor <init>({J})V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {K}->painter:{J}
    return-void
.end method

.method public run()V
    .locals 1
    iget-object v0, p0, {K}->painter:{J}
    invoke-virtual {{v0}}, {J}->tick()V
    return-void
.end method
""")


# 9. Rows are painted at the moment the adapter binds them (no flash of the subscription's own
#    colors on a fast fling), plus the traffic bar.
jp = root / "smali_classes3/su/happ/proxyutility/plus/JsonPainter.smali"
if jp.exists():
    J = "Lsu/happ/proxyutility/plus/JsonPainter;"
    T9 = "Lsu/happ/proxyutility/plus/JsonTheme;"
    ad = one("ed8")
    t = ad.read_text()
    wrappers = ""
    for name, args, regs in (("d", "Landroidx/recyclerview/widget/l;I", "p0, p1, p2"),
                             ("e", "Landroidx/recyclerview/widget/l;ILjava/util/List;", "p0, p1, p2, p3")):
        t, n = re.subn(r"(?m)^(\.method public final (?:bridge synthetic )?)" + name + r"\(" + re.escape(args) + r"\)V",
                       lambda m: f".method private final {name}_orig({args})V", t)
        assert n == 1, ("ed8", name)
        wrappers += f"""
.method public final {name}({args})V
    .locals 1
    invoke-direct {{{regs}}}, Led8;->{name}_orig({args})V
    iget-object v0, p1, Landroidx/recyclerview/widget/l;->a:Landroid/view/View;
    invoke-static {{v0}}, {J}->bound(Landroid/view/View;)V
    return-void
.end method
"""
    ad.write_text(t + wrappers)
    move_to_classes3(ad)

    t = jp.read_text()
    t, n = re.subn(r"(\.method public paintNow\(\)V\s+\.locals \d+\n)",
                   lambda m: m[1] + f"    sput-object p0, {J}->active:{J}\n", t)
    assert n == 1
    t, n = re.subn(r"( *)(invoke-direct \{p0, p1, v0\}, " + re.escape(J) + r"->rules\(Landroid/view/View;Ljava/lang/String;\)V\n)",
                   lambda m: m[1] + m[2] + f"{m[1]}invoke-direct {{p0, p1, v0}}, {J}->traffic(Landroid/view/View;Ljava/lang/String;)V\n", t)
    assert n == 1
    t += f"""
.method public static bound(Landroid/view/View;)V
    .locals 3
    invoke-virtual {{p0}}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v0
    const-string v1, "happ_plus_theme"
    const/4 v2, 0x0
    invoke-virtual {{v0, v1, v2}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    const-string v1, "mode"
    const-string v2, "json"
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    const-string v2, "graphic"
    invoke-virtual {{v2, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :json_mode
    # graphic-bound-hook
    return-void
    :json_mode
    sget-object v0, {J}->active:{J}
    if-eqz v0, :done
    :try_start
    sget-object v1, {J}->painted:Ljava/util/WeakHashMap;
    if-eqz v1, :walk
    invoke-virtual {{v1}}, Ljava/util/WeakHashMap;->clear()V
    :walk
    invoke-direct {{v0, p0}}, {J}->walk(Landroid/view/View;)V
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :fail
    :done
    return-void
    :fail
    move-exception v0
    return-void
.end method

# traffic bar: track from the theme, filled part a soft grey instead of black
.method private traffic(Landroid/view/View;Ljava/lang/String;)V
    .locals 4
    const-string v0, "pb_horizontal"
    invoke-virtual {{v0, p2}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :done
    instance-of v0, p1, Landroid/widget/ProgressBar;
    if-eqz v0, :done
    check-cast p1, Landroid/widget/ProgressBar;
    iget-object v0, p0, {J}->json:Lorg/json/JSONObject;
    const-string v1, "subscriptionTrafficBackgroundColor"
    invoke-static {{v0, v1}}, {T9}->color(Lorg/json/JSONObject;Ljava/lang/String;)Ljava/lang/Long;
    move-result-object v0
    if-eqz v0, :done
    invoke-virtual {{v0}}, Ljava/lang/Long;->longValue()J
    move-result-wide v0
    const/16 v2, 0x20
    ushr-long/2addr v0, v2
    long-to-int v0, v0
    invoke-virtual {{p1}}, Landroid/widget/ProgressBar;->getProgressBackgroundTintList()Landroid/content/res/ColorStateList;
    move-result-object v1
    if-eqz v1, :set
    invoke-virtual {{v1}}, Landroid/content/res/ColorStateList;->getDefaultColor()I
    move-result v1
    if-eq v1, v0, :done
    :set
    invoke-static {{v0}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
    move-result-object v0
    invoke-virtual {{p1, v0}}, Landroid/widget/ProgressBar;->setProgressBackgroundTintList(Landroid/content/res/ColorStateList;)V
    const v0, 0x40808080
    invoke-static {{v0}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
    move-result-object v0
    invoke-virtual {{p1, v0}}, Landroid/widget/ProgressBar;->setProgressTintList(Landroid/content/res/ColorStateList;)V
    :done
    return-void
.end method
"""
    t = t.replace(".method public constructor <init>", f".field private static active:{J}\n\n.method public constructor <init>", 1)
    jp.write_text(t)

print("Theme patch applied")
