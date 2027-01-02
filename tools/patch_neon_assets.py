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
# the extracted ring is faint on a phone: raise its opacity (glow stays soft)
from PIL import Image
ring = Image.open(assets / "power_button.png").convert("RGBA")
ring.putalpha(ring.getchannel("A").point(lambda v: min(255, int(v * 1.7))))
from PIL import Image,ImageFilter,ImageChops
def halo(ring):
    # pad 18% so the light can fade out, then add a wide soft and a tighter bloom under the sharp rings
    w=ring.width; W=int(w*1.18); base=Image.new("RGBA",(W,W),(0,0,0,0)); base.paste(ring,((W-w)//2,(W-w)//2))
    # colour runs from cyan (top left) to violet (bottom right), like the reference
    grad=Image.new("RGB",(2,2)); grad.putdata([(40,235,255),(60,150,255),(60,150,255),(165,60,255)])
    grad=grad.resize((W,W),Image.BILINEAR)
    a=base.getchannel("A").point(lambda v:255 if v>135 else 0)
    wide=a.filter(ImageFilter.GaussianBlur(W*0.055)).point(lambda v:min(85,int(v*1.6)))
    tight=a.filter(ImageFilter.GaussianBlur(W*0.016)).point(lambda v:min(140,int(v*1.35)))
    light=grad.convert("RGBA"); light.putalpha(ImageChops.screen(wide,tight))
    return Image.alpha_composite(light,base)
halo(ring).save(res / "neon_power_button.png")
# Keep the individually extracted reference shells in the APK resources. These
# are not flattened into live text; they remain available for the independent
# Neon layout and prevent future patches from guessing at card proportions.
for index in range(1, 6):
    source = assets / f"server_card_{index}.png"
    assert source.is_file(), f"Neon reference server card {index} missing"
    shutil.copy2(source, res / f"neon_server_card_ref_{index}.png")
assert (assets / "subscription_card.png").is_file(), "Neon subscription shell missing"
shutil.copy2(assets / "subscription_card.png", res / "neon_subscription_card_ref.png")
# Cards are shape drawables: a stretched bitmap bends the corners and moves a
# baked-in divider across the announcement text.
shapes = root / "res/drawable"
shapes.mkdir(parents=True, exist_ok=True)
for name, fill, stroke in (("neon_server_card_1", "#FF14172A", "#FF343A5E"),
                           ("neon_subscription_card", "#FF171B2E", "#FF3D4366")):
    (shapes / f"{name}.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">\n'
        f'    <solid android:color="{fill}" />\n'
        f'    <stroke android:width="1dp" android:color="{stroke}" />\n'
        '    <corners android:radius="12dp" />\n'
        '</shape>\n')

# Neon has its own layout resource. Keep every native ID and widget type so
# MainActivity's generated ViewBinding and all existing listeners remain valid.
base_layout = root / "res/layout/activity_main.xml"
assert base_layout.is_file(), "Native main layout missing"
neon_layout = root / "res/layout/activity_main_neon.xml"
layout_text = base_layout.read_text()
row_tag = re.search(r'<RelativeLayout android:id="@id/rl_config_groups"[^>]*>', layout_text)
assert row_tag, "Server-list container not found in activity_main.xml"
old_constraint = 'app:layout_constraintBottom_toTopOf="@id/layout_no_configs"'
new_constraint = 'app:layout_constraintBottom_toTopOf="@id/btn_ai_helper"'
assert old_constraint in row_tag.group(0), "Unexpected server-list bottom constraint"
fixed_tag = row_tag.group(0).replace(old_constraint, new_constraint, 1)
layout_text = layout_text[:row_tag.start()] + fixed_tag + layout_text[row_tag.end():]
def restyle(text, view_id, changes, extra=""):
    tag = re.search(r'<[\w.]+ android:id="@id/%s"[^>]*?(/?)>' % view_id, text)
    assert tag, view_id + " not found in activity_main.xml"
    new = tag.group(0)
    for old, value in changes:
        assert old in new, (view_id, old)
        new = new.replace(old, value)
    end = " />" if tag.group(1) else ">"
    new = new[:-len(end)] + extra + end
    return text[:tag.start()] + new + text[tag.end():]

layout_text = restyle(layout_text, "btn_power_circle", [
    ('android:maxWidth="217.0dip"', 'android:maxWidth="316.0dip"'),
    ('android:maxHeight="217.0dip"', 'android:maxHeight="316.0dip"'),
    ('app:layout_constraintHeight_max="217.0dip"', 'app:layout_constraintHeight_max="316.0dip"')])
# The native button keeps its id, listeners and state; its violet bitmap is made invisible
# and a dark face with a cyan power symbol is drawn as the background.
layout_text = restyle(layout_text, "btn_power", [
    ('android:layout_width="0.0dip"', 'android:layout_width="150.0dip"'),
    ('android:layout_height="0.0dip"', 'android:layout_height="150.0dip"'),
    ('android:maxWidth="217.0dip"', 'android:maxWidth="150.0dip"'),
    ('android:maxHeight="217.0dip"', 'android:maxHeight="150.0dip"')],
    ' android:background="@drawable/neon_power_face" android:tint="#00000000" android:tintMode="src_in"')
neon_layout.write_text(layout_text)

NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
(root / "res/drawable/neon_power_glyph.xml").write_text(
    f'<vector {NS} android:width="38dp" android:height="38dp" android:viewportWidth="24" android:viewportHeight="24">\n'
    '    <path android:strokeColor="#FF48E9FF" android:strokeWidth="2.2" android:strokeLineCap="round"\n'
    '        android:pathData="M12,3 L12,11 M7.2,6.3 A8,8 0 1,0 16.8,6.3" />\n'
    '</vector>\n')
(root / "res/drawable/neon_power_face.xml").write_text(
    f'<layer-list {NS}>\n'
    '    <item><shape android:shape="oval"><solid android:color="#FF0E1328" />'
    '</shape></item>\n'
    '    <item android:width="38dp" android:height="38dp" android:top="24dp" android:gravity="top|center_horizontal"\n'
    '        android:drawable="@drawable/neon_power_glyph" />\n'
    '</layer-list>\n')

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
    move-object v4, v0
    const-string v1, "mode"
    const-string v2, "json"
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    const-string v2, "graphic"
    invoke-virtual {{v2, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :done
    const-string v1, "graphic_theme_id"
    const-string v2, ""
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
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
    const-string v4, "ThemeArt"
    const-string v5, "Neon active: graphic preset matched"
    invoke-static {{v4, v5}}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    if-eqz v2, :power
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :content_fallback
    invoke-virtual {{v3, v2}}, Landroid/view/View;->setBackgroundResource(I)V
    goto :power
    :content_fallback
    # Match JsonPainter: use the first child of android.R.id.content as the screen root.
    const v3, 0x1020002
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    instance-of v4, v3, Landroid/view/ViewGroup;
    if-eqz v4, :power
    check-cast v3, Landroid/view/ViewGroup;
    invoke-virtual {{v3}}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v4
    if-lez v4, :power
    const/4 v4, 0x0
    invoke-virtual {{v3, v4}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :power
    invoke-virtual {{v3, v2}}, Landroid/view/View;->setBackgroundResource(I)V

    :power
    const-string v2, "neon_power_button"
    const-string v3, "drawable"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    const-string v3, "ThemeArt"
    const-string v4, "Neon power artwork lookup"
    invoke-static {{v3, v4}}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    if-eqz v2, :cards
    const-string v3, "btn_power_circle"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :cards
    check-cast v3, Landroid/widget/ImageView;
    # btn_power_circle is decorative; btn_power and live labels are separate siblings.
    invoke-virtual {{v3, v2}}, Landroid/widget/ImageView;->setImageResource(I)V
    # The ring is a decorative sibling declared after the native power button.
    # Restore native controls above it so the glyph, status and touch target stay visible.
    const-string v3, "btn_power"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :status_labels
    invoke-virtual {{v3}}, Landroid/view/View;->bringToFront()V
    :status_labels
    const-string v3, "btn_power_disconnect"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :time_label
    invoke-virtual {{v3}}, Landroid/view/View;->bringToFront()V
    :time_label
    const-string v3, "btn_power_connected_time"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :cards
    invoke-virtual {{v3}}, Landroid/view/View;->bringToFront()V

    :cards
    # Apply the extracted transparent shell to every native clickable server row.
    const-string v2, "neon_server_card_1"
    const-string v3, "drawable"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    const-string v3, "cl_config"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    if-eqz v2, :subscription
    if-eqz v3, :subscription
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v4
    invoke-virtual {{v4}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v4
    invoke-static {{v4, v3, v2}}, {A}->skinServerRows(Landroid/view/View;II)V

    :subscription
    const-string v2, "neon_subscription_card"
    const-string v3, "drawable"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    const-string v3, "config_group_collapsed_part"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    if-eqz v2, :text_style
    if-eqz v3, :text_style
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v4
    invoke-virtual {{v4}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v4
    invoke-static {{v4, v3, v2}}, {A}->skinServerRows(Landroid/view/View;II)V
    # Remove opaque native theme fills so the extracted subscription shell is visible.
    const-string v2, "config_group_meta_info"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    const-string v2, "config_group_meta_info_layout"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    const-string v2, "config_group_meta_info_announce_layout"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    const-string v2, "config_group_meta_progress"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    const-string v4, "ThemeArt"
    const-string v5, "Neon subscription and server card artwork attached"
    invoke-static {{v4, v5}}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    :text_style
    invoke-static {{p0}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->apply(Landroid/app/Activity;)V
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

# RecyclerView rows and subscription contents may attach after MainActivity's
# first theme pass. Re-apply only their decorative shells after the first layout.
.method public static refreshCards(Landroid/app/Activity;)V
    .locals 7
    :try_start
    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v1
    const-string v2, "neon_server_card_1"
    const-string v3, "drawable"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    const-string v3, "cl_config"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    if-eqz v2, :subscription
    if-eqz v3, :subscription
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v4
    invoke-virtual {{v4}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v4
    invoke-static {{v4, v3, v2}}, Lsu/happ/proxyutility/plus/NeonAssets;->skinServerRows(Landroid/view/View;II)V
    :subscription
    const-string v2, "neon_subscription_card"
    const-string v3, "drawable"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    const-string v3, "config_group_collapsed_part"
    const-string v4, "id"
    invoke-virtual {{v0, v3, v4, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    if-eqz v2, :done
    if-eqz v3, :done
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v4
    invoke-virtual {{v4}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v4
    invoke-static {{v4, v3, v2}}, Lsu/happ/proxyutility/plus/NeonAssets;->skinServerRows(Landroid/view/View;II)V
    const-string v2, "config_group_meta_info"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, Lsu/happ/proxyutility/plus/NeonAssets;->clearBackgroundById(Landroid/view/View;I)V
    const-string v2, "config_group_meta_info_layout"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, Lsu/happ/proxyutility/plus/NeonAssets;->clearBackgroundById(Landroid/view/View;I)V
    const-string v2, "config_group_meta_info_announce_layout"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, Lsu/happ/proxyutility/plus/NeonAssets;->clearBackgroundById(Landroid/view/View;I)V
    const-string v2, "config_group_meta_progress"
    const-string v3, "id"
    invoke-virtual {{v0, v2, v3, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-static {{v4, v3}}, Lsu/happ/proxyutility/plus/NeonAssets;->clearBackgroundById(Landroid/view/View;I)V
    :done
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :failed
    return-void
    :failed
    move-exception v0
    const-string v1, "ThemeArt"
    const-string v2, "Delayed Neon card skin failed"
    invoke-static {{v1, v2, v0}}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    return-void
.end method

.method public static bound(Landroid/view/View;)V
    .locals 5
    :try_start
    invoke-virtual {{p0}}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v0
    const-string v1, "happ_plus_theme"
    const/4 v2, 0x0
    invoke-virtual {{v0, v1, v2}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v1
    # The graphic theme ID is intentionally retained when switching back to JSON.
    # Never style dynamically-bound rows from that stale ID unless graphic mode is active.
    const-string v2, "mode"
    const-string v3, "json"
    invoke-interface {{v1, v2, v3}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    const-string v3, "graphic"
    invoke-virtual {{v3, v2}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v2
    if-eqz v2, :done
    const-string v2, "graphic_theme_id"
    const-string v3, ""
    invoke-interface {{v1, v2, v3}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    const-string v2, "neon"
    invoke-virtual {{v2, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :done

    const-string v1, "neon_server_card_1"
    const-string v2, "drawable"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    const-string v1, "cl_config"
    const-string v2, "id"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    if-eqz v3, :subscription
    invoke-static {{p0, v4, v3}}, {A}->skinServerRows(Landroid/view/View;II)V

    :subscription
    const-string v1, "neon_subscription_card"
    const-string v2, "drawable"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    const-string v1, "config_group_collapsed_part"
    const-string v2, "id"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    if-eqz v3, :marker
    invoke-static {{p0, v4, v3}}, {A}->skinServerRows(Landroid/view/View;II)V
    const-string v1, "config_group_meta_info"
    const-string v2, "id"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    invoke-static {{p0, v4}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    const-string v1, "config_group_meta_info_layout"
    const-string v2, "id"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    invoke-static {{p0, v4}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    const-string v1, "config_group_meta_info_announce_layout"
    const-string v2, "id"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    invoke-static {{p0, v4}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    const-string v1, "config_group_meta_progress"
    const-string v2, "id"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    invoke-static {{p0, v4}}, {A}->clearBackgroundById(Landroid/view/View;I)V

    :marker
    const-string v1, "config_activated"
    const-string v2, "id"
    invoke-static {{v0, v1, v2}}, {A}->id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    move-result v4
    if-eqz v4, :done
    invoke-virtual {{p0, v4}}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v1
    if-eqz v1, :done
    const v2, -0xb71601
    invoke-static {{v2}}, Landroid/content/res/ColorStateList;->valueOf(I)Landroid/content/res/ColorStateList;
    move-result-object v2
    invoke-virtual {{v1, v2}}, Landroid/view/View;->setBackgroundTintList(Landroid/content/res/ColorStateList;)V
    :done
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :failed
    return-void
    :failed
    move-exception v0
    return-void
.end method

.method private static id(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)I
    .locals 2
    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v1
    invoke-virtual {{v0, p1, p2, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    return v0
.end method

# Clear only opaque theme fills inside the subscription card shell.
.method private static clearBackgroundById(Landroid/view/View;I)V
    .locals 4
    if-eqz p0, :done
    invoke-virtual {{p0}}, Landroid/view/View;->getId()I
    move-result v0
    if-ne v0, p1, :children
    const/4 v1, 0x0
    invoke-virtual {{p0, v1}}, Landroid/view/View;->setBackgroundColor(I)V
    :children
    instance-of v0, p0, Landroid/view/ViewGroup;
    if-eqz v0, :done
    check-cast p0, Landroid/view/ViewGroup;
    invoke-virtual {{p0}}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v2
    const/4 v3, 0x0
    :loop
    if-ge v3, v2, :done
    invoke-virtual {{p0, v3}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v0
    invoke-static {{v0, p1}}, {A}->clearBackgroundById(Landroid/view/View;I)V
    add-int/lit8 v3, v3, 0x1
    goto :loop
    :done
    return-void
.end method

# Locate the native clickable row container (cl_config). The outer
# RoundableLayout clips the rounded bitmap shell; the click target stays live.
.method private static skinServerRows(Landroid/view/View;II)V
    .locals 5
    if-eqz p0, :done
    invoke-virtual {{p0}}, Landroid/view/View;->getId()I
    move-result v0
    if-ne v0, p1, :children
    invoke-virtual {{p0, p2}}, Landroid/view/View;->setBackgroundResource(I)V
    :children
    instance-of v0, p0, Landroid/view/ViewGroup;
    if-eqz v0, :done
    check-cast p0, Landroid/view/ViewGroup;
    invoke-virtual {{p0}}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v3
    const/4 v4, 0x0
    :loop
    if-ge v4, v3, :done
    invoke-virtual {{p0, v4}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v0
    invoke-static {{v0, p1, p2}}, {A}->skinServerRows(Landroid/view/View;II)V
    add-int/lit8 v4, v4, 0x1
    goto :loop
    :done
    return-void
.end method

# Select the independent Neon layout before MainActivity inflates its ViewBinding.
.method public static layoutId(Landroid/content/Context;I)I
    .locals 5
    const-string v0, "happ_plus_theme"
    const/4 v1, 0x0
    invoke-virtual {{p0, v0, v1}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    move-object v4, v0
    const-string v1, "mode"
    const-string v2, "json"
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    const-string v1, "graphic"
    invoke-virtual {{v1, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :original
    const-string v1, "graphic_theme_id"
    const-string v2, ""
    invoke-interface {{v4, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    const-string v1, "neon"
    invoke-virtual {{v1, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :original
    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v3
    const-string v1, "activity_main_neon"
    const-string v2, "layout"
    invoke-virtual {{v0, v1, v2, v3}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    if-eqz v0, :original
    return v0
    :original
    return p1
.end method
"""
(smali / "NeonAssets.smali").write_text(cls)

(smali / "NeonTextStyle.smali").write_text(f""".class public final Lsu/happ/proxyutility/plus/NeonTextStyle;
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;

.field private final activity:Landroid/app/Activity;

.method private constructor <init>(Landroid/app/Activity;)V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lsu/happ/proxyutility/plus/NeonTextStyle;->activity:Landroid/app/Activity;
    return-void
.end method

.method public static apply(Landroid/app/Activity;)V
    .locals 4
    new-instance v0, Lsu/happ/proxyutility/plus/NeonTextStyle;
    invoke-direct {{v0, p0}}, Lsu/happ/proxyutility/plus/NeonTextStyle;-><init>(Landroid/app/Activity;)V
    invoke-virtual {{p0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v1
    invoke-virtual {{v1}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v1
    const-wide/16 v2, 0x258
    invoke-virtual {{v1, v0, v2, v3}}, Landroid/view/View;->postDelayed(Ljava/lang/Runnable;J)Z
    return-void
.end method

.method public run()V
    .locals 4
    :try_start
    iget-object v0, p0, Lsu/happ/proxyutility/plus/NeonTextStyle;->activity:Landroid/app/Activity;
    const-string v1, "happ_plus_theme"
    const/4 v2, 0x0
    invoke-virtual {{v0, v1, v2}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v1
    const-string v2, "mode"
    const-string v3, "json"
    invoke-interface {{v1, v2, v3}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    const-string v3, "graphic"
    invoke-virtual {{v3, v2}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v2
    if-eqz v2, :done
    # Graphic themes are independent of JSON presets. Supply Neon colors directly.
    new-instance v1, Lorg/json/JSONObject;
    invoke-direct {{v1}}, Lorg/json/JSONObject;-><init>()V
    const-string v2, "buttonTimerColor"
    const-string v3, "#48E9FF"
    invoke-virtual {{v1, v2, v3}}, Lorg/json/JSONObject;->put(Ljava/lang/String;Ljava/lang/Object;)Lorg/json/JSONObject;
    move-result-object v1
    const-string v2, "disclosureHeaderTextColor"
    const-string v3, "#A77BFF"
    invoke-virtual {{v1, v2, v3}}, Lorg/json/JSONObject;->put(Ljava/lang/String;Ljava/lang/Object;)Lorg/json/JSONObject;
    move-result-object v1
    const-string v2, "disclosureSubHeaderTextColor"
    const-string v3, "#79B9E8"
    invoke-virtual {{v1, v2, v3}}, Lorg/json/JSONObject;->put(Ljava/lang/String;Ljava/lang/Object;)Lorg/json/JSONObject;
    move-result-object v1
    const-string v2, "subscriptionInfoTextColor"
    const-string v3, "#6FD7FF"
    invoke-virtual {{v1, v2, v3}}, Lorg/json/JSONObject;->put(Ljava/lang/String;Ljava/lang/Object;)Lorg/json/JSONObject;
    move-result-object v2
    const-string v1, "btn_power_disconnect"
    const-string v3, "buttonTimerColor"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "btn_power_connected_time"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "tv_test_current_config"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "config_group_name"
    const-string v3, "disclosureHeaderTextColor"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "config_name"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "config_group_description"
    const-string v3, "disclosureSubHeaderTextColor"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "config_description"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "tv_config_affiliation_info"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "traffic_count"
    const-string v3, "subscriptionInfoTextColor"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "expire_text"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    const-string v1, "announce_text"
    invoke-static {{v0, v2, v1, v3}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    # Also style visible brand/title labels by their actual text, not guessed resource IDs.
    invoke-virtual {{v0}}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v1
    invoke-virtual {{v1}}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v1
    invoke-static {{v1, v2}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glowVpnTree(Landroid/view/View;Lorg/json/JSONObject;)V
    # This Runnable is posted to the main view, so the refresh stays on the UI thread.
    # Re-skin rows after RecyclerView has attached its first visible children.
    invoke-static {{v0}}, Lsu/happ/proxyutility/plus/NeonAssets;->refreshCards(Landroid/app/Activity;)V
    :done
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :failed
    return-void
    :failed
    move-exception v0
    const-string v1, "ThemeArt"
    const-string v2, "Neon text glow failed"
    invoke-static {{v1, v2, v0}}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    return-void
.end method

.method private static glow(Landroid/app/Activity;Lorg/json/JSONObject;Ljava/lang/String;Ljava/lang/String;)V
    .locals 6
    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v1
    const-string v2, "id"
    invoke-virtual {{v0, p2, v2, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    if-eqz v0, :done
    invoke-virtual {{p0, v0}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v0
    instance-of v1, v0, Landroid/widget/TextView;
    if-eqz v1, :done
    check-cast v0, Landroid/widget/TextView;
    invoke-virtual {{p1, p3}}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    invoke-static {{v1}}, Landroid/graphics/Color;->parseColor(Ljava/lang/String;)I
    move-result v1
    const/high16 v2, 0x41000000
    const/4 v3, 0x0
    invoke-virtual {{v0, v2, v3, v3, v1}}, Landroid/widget/TextView;->setShadowLayer(FFFI)V
    :done
    return-void
.end method

# Walk the live view tree so the visible VPN title glows even when Happ changes its ID.
.method private static glowVpnTree(Landroid/view/View;Lorg/json/JSONObject;)V
    .locals 8
    if-eqz p0, :done
    instance-of v0, p0, Landroid/widget/TextView;
    if-eqz v0, :children
    check-cast p0, Landroid/widget/TextView;
    invoke-virtual {{p0}}, Landroid/widget/TextView;->getText()Ljava/lang/CharSequence;
    move-result-object v0
    if-eqz v0, :children
    invoke-interface {{v0}}, Ljava/lang/CharSequence;->toString()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {{v0}}, Ljava/lang/String;->toLowerCase()Ljava/lang/String;
    move-result-object v0
    const-string v1, "vpn"
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
    move-result v0
    if-eqz v0, :children
    const-string v0, "disclosureHeaderTextColor"
    invoke-virtual {{p1, v0}}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    invoke-static {{v0}}, Landroid/graphics/Color;->parseColor(Ljava/lang/String;)I
    move-result v0
    const/high16 v1, 0x41400000
    const/4 v2, 0x0
    invoke-virtual {{p0, v1, v2, v2, v0}}, Landroid/widget/TextView;->setShadowLayer(FFFI)V
    :children
    instance-of v0, p0, Landroid/view/ViewGroup;
    if-eqz v0, :done
    check-cast p0, Landroid/view/ViewGroup;
    invoke-virtual {{p0}}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v0
    const/4 v1, 0x0
    :loop
    if-ge v1, v0, :done
    invoke-virtual {{p0, v1}}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v2
    invoke-static {{v2, p1}}, Lsu/happ/proxyutility/plus/NeonTextStyle;->glowVpnTree(Landroid/view/View;Lorg/json/JSONObject;)V
    add-int/lit8 v1, v1, 0x1
    goto :loop
    :done
    return-void
.end method
""")

# ThemeLib.attach is called after JsonPainter.styleMain on every MainActivity creation.
painter = smali / "JsonPainter.smali"
ps = painter.read_text()
assert ps.count("    # graphic-bound-hook\n") == 1, "JsonPainter.bound hook missing"
painter.write_text(ps.replace("    # graphic-bound-hook\n",
    f"    invoke-static {{p0}}, {A}->bound(Landroid/view/View;)V\n"))

main = list(root.glob("smali*/su/happ/proxyutility/feature/main/MainActivity.smali"))
assert len(main) == 1, "Expected exactly one MainActivity Smali"
s = main[0].read_text()
# Pick the Neon layout before the native binding walks the view tree.
layout_pattern = re.compile(r"(?m)^(\s*)sget ([vp]\d+), Lle6;->activity_main:I$")
s, layout_n = layout_pattern.subn(
    lambda m: m.group(0) + f"\n{m.group(1)}invoke-static {{v1, {m.group(2)}}}, {A}->layoutId(Landroid/content/Context;I)I"
                  + f"\n{m.group(1)}move-result {m.group(2)}",
    s)
assert layout_n == 1, "MainActivity activity_main inflate site not found exactly once"
pattern = re.compile(r"(?m)^(\s*)invoke-static \{([vp]\d+)\}, " + re.escape(T) + r"->attach\(Landroid/app/Activity;\)V$")
matches = list(pattern.finditer(s))
assert len(matches) == 1, "ThemeLib.attach hook not found exactly once"
m = matches[0]
replacement = m.group(0) + f"\n{m.group(1)}invoke-static {{{m.group(2)}}}, {A}->apply(Landroid/app/Activity;)V"
s = s[:m.start()] + replacement + s[m.end():]
main[0].write_text(s)
print("Neon reference artwork installed; native power control and other views remain native.")


# ---------------------------------------------------------------- fixes on top of the Neon patch
def only(pattern):
    found = list(root.glob(pattern)); assert len(found) == 1, (pattern, found); return found[0]
PP = "Lsu/happ/proxyutility/plus/"

# JSON residue after JSON -> Neon: bound() fell through to the old JSON painter that is still in memory
jp = only("smali*/su/happ/proxyutility/plus/JsonPainter.smali")
t, n = re.subn(r"( *invoke-static \{p0\}, " + PP + r"NeonAssets;->bound\(Landroid/view/View;\)V\n)", lambda m: m[1] + "    return-void\n", jp.read_text())
assert n == 1, "bound() changed"
jp.write_text(t)

# soft glow: translucent wider strokes under the sharp line
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
ARC = "M12,3 L12,11 M7.2,6.3 A8,8 0 1,0 16.8,6.3"
paths = "".join(f'    <path android:strokeColor="{c}" android:strokeWidth="{w}" android:strokeLineCap="round" android:pathData="{ARC}" />\n'
                for c, w in (("#1848E9FF", "5.5"), ("#3848E9FF", "3.8"), ("#FF6FEFFF", "2")))
(root / "res/drawable/neon_power_glyph.xml").write_text(
    f'<vector {NS} android:width="40dp" android:height="40dp" android:viewportWidth="24" android:viewportHeight="24">\n{paths}</vector>\n')
rings = "".join(f'    <item android:left="{i}dp" android:top="{i}dp" android:right="{i}dp" android:bottom="{i}dp"><shape android:shape="oval">'
                f'<stroke android:width="{w}dp" android:color="{c}" /></shape></item>\n'
                for i, w, c in ((0, 9, "#0C48E9FF"), (2, 5, "#1648E9FF"), (3.5, 2, "#3A5AB8FF")))
for name, glyph in (("neon_power_face", 'android:gravity="center"'),
                    ("neon_power_face_on", 'android:top="24dp" android:gravity="top|center_horizontal"')):
    (root / f"res/drawable/{name}.xml").write_text(
        f'<layer-list {NS}>\n'
        '    <item><shape android:shape="oval"><solid android:color="#FF0B0F20" /></shape></item>\n'
        '    <item><shape android:shape="oval"><gradient android:type="radial" android:gradientRadius="76dp" android:centerX="0.22" android:centerY="0.30" android:startColor="#6048E9FF" android:centerColor="#263B9BEA" android:endColor="#000B0F20" /></shape></item>\n'
        '    <item><shape android:shape="oval"><gradient android:type="radial" android:gradientRadius="76dp" android:centerX="0.78" android:centerY="0.32" android:startColor="#568C48FF" android:centerColor="#243B3C9D" android:endColor="#000B0F20" /></shape></item>\n'
        f'{rings}'
        f'    <item android:width="40dp" android:height="40dp" {glyph} android:drawable="@drawable/neon_power_glyph" />\n</layer-list>\n')

# symbol centred while off, above the status text while connecting/connected
F = PP + "NeonFace;"
face = only("smali*/su/happ/proxyutility/plus/NeonAssets.smali").parent / "NeonFace.smali"
face.write_text(f""".class public final {F}
.super Ljava/lang/Object;
.implements Landroid/view/ViewTreeObserver$OnPreDrawListener;

.field private final button:Landroid/view/View;
.field private final status:Landroid/view/View;
.field private final time:Landroid/view/View;
.field private shown:I

.method private constructor <init>(Landroid/view/View;Landroid/view/View;Landroid/view/View;)V
    .locals 1
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {F}->button:Landroid/view/View;
    iput-object p2, p0, {F}->status:Landroid/view/View;
    iput-object p3, p0, {F}->time:Landroid/view/View;
    const/4 v0, -0x1
    iput v0, p0, {F}->shown:I
    return-void
.end method

.method private static find(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)I
    .locals 2
    invoke-virtual {{p0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{p0}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v1
    invoke-virtual {{v0, p1, p2, v1}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    return v0
.end method

.method public static attach(Landroid/app/Activity;)V
    .locals 5
    const-string v0, "id"
    const-string v1, "btn_power"
    invoke-static {{p0, v1, v0}}, {F}->find(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)I
    move-result v1
    invoke-virtual {{p0, v1}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v1
    const-string v2, "btn_power_disconnect"
    invoke-static {{p0, v2, v0}}, {F}->find(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)I
    move-result v2
    invoke-virtual {{p0, v2}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v2
    const-string v3, "btn_power_connected_time"
    invoke-static {{p0, v3, v0}}, {F}->find(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)I
    move-result v3
    invoke-virtual {{p0, v3}}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v1, :done
    if-eqz v2, :done
    if-eqz v3, :done
    new-instance v4, {F}
    invoke-direct {{v4, v1, v2, v3}}, {F}-><init>(Landroid/view/View;Landroid/view/View;Landroid/view/View;)V
    invoke-virtual {{v1}}, Landroid/view/View;->getViewTreeObserver()Landroid/view/ViewTreeObserver;
    move-result-object v0
    invoke-virtual {{v0, v4}}, Landroid/view/ViewTreeObserver;->addOnPreDrawListener(Landroid/view/ViewTreeObserver$OnPreDrawListener;)V
    :done
    return-void
.end method

.method public onPreDraw()Z
    .locals 5
    const/4 v0, 0x0
    iget-object v1, p0, {F}->status:Landroid/view/View;
    invoke-virtual {{v1}}, Landroid/view/View;->getVisibility()I
    move-result v1
    if-eqz v1, :on
    iget-object v1, p0, {F}->time:Landroid/view/View;
    invoke-virtual {{v1}}, Landroid/view/View;->getVisibility()I
    move-result v1
    if-nez v1, :state
    :on
    const/4 v0, 0x1
    :state
    iget v1, p0, {F}->shown:I
    if-eq v0, v1, :same
    iput v0, p0, {F}->shown:I
    const-string v1, "neon_power_face"
    if-eqz v0, :name
    const-string v1, "neon_power_face_on"
    :name
    iget-object v2, p0, {F}->button:Landroid/view/View;
    invoke-virtual {{v2}}, Landroid/view/View;->getResources()Landroid/content/res/Resources;
    move-result-object v3
    invoke-virtual {{v2}}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v4
    invoke-virtual {{v4}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v4
    const-string v0, "drawable"
    invoke-virtual {{v3, v1, v0, v4}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v0
    invoke-virtual {{v2, v0}}, Landroid/view/View;->setBackgroundResource(I)V
    :same
    const/4 v0, 0x1
    return v0
.end method
""")
ts = only("smali*/su/happ/proxyutility/plus/NeonTextStyle.smali")
t = ts.read_text()
a_ = t.index(".method public run()V"); b_ = t.index(".end method", a_)
body, n = re.subn(r"( *iget-object v0, p0, " + PP + r"NeonTextStyle;->activity:Landroid/app/Activity;\n)",
                  lambda m: m[1] + f"    invoke-static {{v0}}, {F}->attach(Landroid/app/Activity;)V\n", t[a_:b_], count=1)
assert n == 1
ts.write_text(t[:a_] + body + t[b_:])
print("Neon fixes applied")

# ---- button block drawn to the reference proportions, with fixed sizes
from PIL import Image, ImageDraw, ImageFilter, ImageChops
def rings():
    # measured on the reference (px): bright ring d=250, middle d=326, outer d=402, canvas 475
    K = 2; W = 475 * K; c = W / 2
    grad = Image.new("RGB", (2, 2)); grad.putdata([(46, 240, 255), (70, 165, 255), (80, 150, 255), (170, 60, 255)])
    grad = grad.resize((W, W), Image.BILINEAR)
    def ring(d, width, alpha):
        m = Image.new("L", (W * 2, W * 2), 0); r = d * K; w = width * K * 2
        ImageDraw.Draw(m).ellipse((W - r - w / 2, W - r - w / 2, W + r + w / 2, W + r + w / 2), fill=alpha)
        ImageDraw.Draw(m).ellipse((W - r + w / 2, W - r + w / 2, W + r - w / 2, W + r - w / 2), fill=0)
        return m.resize((W, W), Image.LANCZOS)
    blur = lambda m, r: m.filter(ImageFilter.GaussianBlur(r * K))
    a = Image.new("L", (W, W), 0)
    for layer in (blur(ring(326, 30, 120), 22), blur(ring(258, 16, 210), 9),      # wide light
                  ring(288, 38, 42),                                              # glass band
                  ring(402, 2, 62), ring(326, 3.5, 150),                          # outer and middle rings
                  blur(ring(254, 9, 255), 3), ring(254, 5.5, 255)):               # bright ring at the button edge
        a = ImageChops.screen(a, layer)
    art = grad.convert("RGBA"); art.putalpha(a)
    return art.resize((712, 712), Image.LANCZOS)

rings().save(next(root.glob("res/drawable*/neon_power_button.png")))

layout = root / "res/layout/activity_main_neon.xml"
text = layout.read_text()
def resize(text, view_id, dp):
    tag = re.search(r'<[\w.]+ android:id="@id/%s"[^>]*?/?>' % view_id, text); assert tag, view_id
    new = tag.group(0)
    for attr in ("android:layout_width", "android:layout_height"):
        new, n = re.subn(attr + r'="[^"]*"', f'{attr}="{dp}.0dip"', new); assert n == 1
    new = re.sub(r'(android:max(?:Width|Height)|app:layout_constraint(?:Width|Height)_max)="[^"]*"', lambda m: f'{m[1]}="{dp}.0dip"', new)
    new = re.sub(r' app:layout_constraint(?:Width|Height)_(?:percent|min)="[^"]*"| app:layout_constraintDimensionRatio="[^"]*"', "", new)
    return text[:tag.start()] + new + text[tag.end():]
text = resize(text, "btn_power_circle", 285)   # 150dp button * 475 / 250
text = resize(text, "btn_power", 150)
layout.write_text(text)

for name, glyph in (("neon_power_face", 'android:gravity="center"'),
                    ("neon_power_face_on", 'android:top="33dp" android:gravity="top|center_horizontal"')):
    (root / f"res/drawable/{name}.xml").write_text(
        f'<layer-list {NS}>\n    <item android:left="1.5dp" android:top="1.5dp" android:right="1.5dp" android:bottom="1.5dp">'
        '<shape android:shape="oval"><solid android:color="#F20B0F20" /></shape></item>\n'
        f'    <item android:width="32dp" android:height="32dp" {glyph} android:drawable="@drawable/neon_power_glyph" />\n</layer-list>\n')
g = root / "res/drawable/neon_power_glyph.xml"
g.write_text(g.read_text().replace('"40dp"', '"32dp"'))

# The native bitmap is hidden with image alpha: a JSON color filter replaces a tint, but cannot undo alpha.
f = face.read_text()
f, n = re.subn(r"(\.method public onPreDraw\(\)Z\n    \.locals 5\n)", lambda m: m[1] + f"""    iget-object v0, p0, {F}->button:Landroid/view/View;
    instance-of v1, v0, Landroid/widget/ImageView;
    if-eqz v1, :hidden
    check-cast v0, Landroid/widget/ImageView;
    invoke-virtual {{v0}}, Landroid/widget/ImageView;->getImageAlpha()I
    move-result v1
    if-eqz v1, :hidden
    const/4 v1, 0x0
    invoke-virtual {{v0, v1}}, Landroid/widget/ImageView;->setImageAlpha(I)V
    :hidden
""", f)
assert n == 1
face.write_text(f)
# attach as soon as the Neon views exist, not 600 ms later
t = ts.read_text()
t, n = re.subn(r" *invoke-static \{v0\}, " + re.escape(F) + r"->attach\(Landroid/app/Activity;\)V\n", "", t); assert n == 1
ts.write_text(t)
main = only("smali*/su/happ/proxyutility/feature/main/MainActivity.smali")
t, n = re.subn(r"( *)invoke-static \{([vp]\d+)\}, " + PP + r"NeonAssets;->apply\(Landroid/app/Activity;\)V\n",
               lambda m: m[0] + f"{m[1]}invoke-static {{{m[2]}}}, {F}->attach(Landroid/app/Activity;)V\n", main.read_text())
assert n == 1, n
main.write_text(t)
print("Neon button block applied")


# ---- 1:1 geometry: every size and position is a fraction of the screen width, measured on the reference
#      (672 px wide: ring canvas 475, button 250, centre 376 px from the top of the screen)
g = root / "res/drawable/neon_power_face_on.xml"
g.write_text(g.read_text().replace('android:top="33dp"', 'android:top="28dp"'))
f = face.read_text()
f, n = re.subn(r"(\.method public onPreDraw\(\)Z\n    \.locals 5\n)", lambda m: m[1] + f"    invoke-direct {{p0}}, {F}->fit()V\n", f)
assert n == 1
f += f"""
.method private static set(Landroid/view/View;II)Z
    .locals 2
    invoke-virtual {{p0}}, Landroid/view/View;->getLayoutParams()Landroid/view/ViewGroup$LayoutParams;
    move-result-object v0
    check-cast v0, Landroid/view/ViewGroup$MarginLayoutParams;
    iget v1, v0, Landroid/view/ViewGroup$LayoutParams;->width:I
    if-ne v1, p1, :change
    iget v1, v0, Landroid/view/ViewGroup$MarginLayoutParams;->topMargin:I
    if-ltz p2, :same
    if-ne v1, p2, :change
    :same
    const/4 v0, 0x0
    return v0
    :change
    iput p1, v0, Landroid/view/ViewGroup$LayoutParams;->width:I
    iput p1, v0, Landroid/view/ViewGroup$LayoutParams;->height:I
    if-ltz p2, :keep_margin
    iput p2, v0, Landroid/view/ViewGroup$MarginLayoutParams;->topMargin:I
    :keep_margin
    invoke-virtual {{p0, v0}}, Landroid/view/View;->setLayoutParams(Landroid/view/ViewGroup$LayoutParams;)V
    const/4 v0, 0x1
    return v0
.end method

.method private fit()V
    .locals 9
    iget-object v0, p0, {F}->button:Landroid/view/View;
    invoke-virtual {{v0}}, Landroid/view/View;->getResources()Landroid/content/res/Resources;
    move-result-object v1
    invoke-virtual {{v1}}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v2
    iget v3, v2, Landroid/util/DisplayMetrics;->widthPixels:I    # v3 = screen width
    iget v4, v2, Landroid/util/DisplayMetrics;->heightPixels:I
    if-ge v3, v4, :done    # portrait only
    const-string v2, "btn_power_circle"
    const-string v4, "id"
    invoke-virtual {{v0}}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v5
    invoke-virtual {{v5}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{v1, v2, v4, v5}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result v1
    invoke-virtual {{v0}}, Landroid/view/View;->getParent()Landroid/view/ViewParent;
    move-result-object v2
    instance-of v4, v2, Landroid/view/View;
    if-eqz v4, :done
    check-cast v2, Landroid/view/View;    # v2 = parent of the button block
    invoke-virtual {{v2, v1}}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v1    # v1 = ring
    if-eqz v1, :done
    const/4 v4, 0x2
    new-array v4, v4, [I
    invoke-virtual {{v2, v4}}, Landroid/view/View;->getLocationInWindow([I)V
    const/4 v5, 0x1
    aget v4, v4, v5    # v4 = parent top
    mul-int/lit16 v5, v3, 707
    div-int/lit16 v5, v5, 1000    # v5 = ring size
    mul-int/lit16 v6, v3, 560
    div-int/lit16 v6, v6, 1000    # centre of the ring on screen
    div-int/lit8 v7, v5, 0x2
    sub-int/2addr v6, v7
    sub-int/2addr v6, v4    # v6 = wanted top margin, may be negative
    const/4 v7, 0x0
    invoke-static {{v6, v7}}, Ljava/lang/Math;->max(II)I
    move-result v8    # layout margin; the negative rest is a translation
    invoke-static {{v1, v5, v8}}, {F}->set(Landroid/view/View;II)Z
    mul-int/lit16 v5, v3, 372
    div-int/lit16 v5, v5, 1000    # button size
    const/4 v7, -0x1
    invoke-static {{v0, v5, v7}}, {F}->set(Landroid/view/View;II)Z
    sub-int/2addr v6, v8
    int-to-float v6, v6
    invoke-virtual {{v1, v6}}, Landroid/view/View;->setTranslationY(F)V
    invoke-virtual {{v0, v6}}, Landroid/view/View;->setTranslationY(F)V
    iget-object v1, p0, {F}->status:Landroid/view/View;
    invoke-virtual {{v1, v6}}, Landroid/view/View;->setTranslationY(F)V
    const v7, -0xa0190b    # cyan, as on the reference
    const/high16 v8, 0x3f800000    # 1.0f
    invoke-virtual {{v1, v8}}, Landroid/view/View;->setAlpha(F)V
    instance-of v2, v1, Landroid/widget/TextView;
    if-eqz v2, :time
    check-cast v1, Landroid/widget/TextView;
    invoke-virtual {{v1, v7}}, Landroid/widget/TextView;->setTextColor(I)V
    :time
    iget-object v1, p0, {F}->time:Landroid/view/View;
    invoke-virtual {{v1, v6}}, Landroid/view/View;->setTranslationY(F)V
    instance-of v2, v1, Landroid/widget/TextView;
    if-eqz v2, :done
    check-cast v1, Landroid/widget/TextView;
    invoke-virtual {{v1, v7}}, Landroid/widget/TextView;->setTextColor(I)V
    :done
    return-void
.end method
"""
face.write_text(f)
print("Neon geometry follows the screen width")


# ---- button block on the geometry of the stock Happ button, and NeonFace only inside the Neon layout
def swap(text, old, new, count=1):
    assert text.count(old) == count, (old[:60], text.count(old))
    return text.replace(old, new)
f = face.read_text()
# attach() ran on every screen and painted the dark face over the stock button. Only the Neon
# layout gives btn_power a background, so that is the marker.
f, n = re.subn(r"(    if-eqz v1, :done\n)(    if-eqz v2, :done\n)",
               lambda m: m[1] + "    invoke-virtual {v1}, Landroid/view/View;->getBackground()Landroid/graphics/drawable/Drawable;\n"
                                "    move-result-object v4\n    if-eqz v4, :done\n" + m[2], f, count=1)
assert n == 1
# image alpha is overridden by TransitionDrawable while it animates; a zero image matrix is not
f, n = re.subn(r"    invoke-virtual \{v0\}, Landroid/widget/ImageView;->getImageAlpha\(\)I\n.*?    :hidden\n",
               """    invoke-virtual {v0}, Landroid/widget/ImageView;->getScaleType()Landroid/widget/ImageView$ScaleType;
    move-result-object v1
    sget-object v2, Landroid/widget/ImageView$ScaleType;->MATRIX:Landroid/widget/ImageView$ScaleType;
    if-eq v1, v2, :hidden
    invoke-virtual {v0, v2}, Landroid/widget/ImageView;->setScaleType(Landroid/widget/ImageView$ScaleType;)V
    new-instance v1, Landroid/graphics/Matrix;
    invoke-direct {v1}, Landroid/graphics/Matrix;-><init>()V
    const/4 v2, 0x0
    invoke-virtual {v1, v2, v2}, Landroid/graphics/Matrix;->setScale(FF)V
    invoke-virtual {v0, v1}, Landroid/widget/ImageView;->setImageMatrix(Landroid/graphics/Matrix;)V
    :hidden
""", f, flags=re.S)
assert n == 1
# stock Happ on this screen: button 0.487 of the width, outer ring 0.60, centre 0.563
f = swap(f, "mul-int/lit16 v5, v3, 707", "mul-int/lit16 v5, v3, 760")
f = swap(f, "mul-int/lit16 v6, v3, 560", "mul-int/lit16 v6, v3, 563")
f = swap(f, "mul-int/lit16 v5, v3, 372", "mul-int/lit16 v5, v3, 487")
# translate from where the ring really is after layout; let the glow draw outside its parent
f = swap(f, "    sub-int/2addr v6, v8\n    int-to-float v6, v6\n", """    invoke-virtual {v1}, Landroid/view/View;->getTop()I
    move-result v7
    invoke-virtual {v1}, Landroid/view/View;->getHeight()I
    move-result v8
    if-eqz v8, :done
    div-int/lit8 v8, v8, 0x2
    add-int/2addr v7, v8
    add-int/2addr v7, v4
    mul-int/lit16 v6, v3, 563
    div-int/lit16 v6, v6, 1000
    sub-int/2addr v6, v7
    int-to-float v6, v6
    instance-of v7, v2, Landroid/view/ViewGroup;
    if-eqz v7, :move
    move-object v7, v2
    check-cast v7, Landroid/view/ViewGroup;
    const/4 v8, 0x0
    invoke-virtual {v7, v8}, Landroid/view/ViewGroup;->setClipChildren(Z)V
    invoke-virtual {v7, v8}, Landroid/view/ViewGroup;->setClipToPadding(Z)V
    :move
""")
face.write_text(f)

def rings():
    # units: thousandths of the screen width. Canvas 760, bright ring on the button edge 487,
    # glass band to 547, outer ring 600, light fading out to the canvas edge
    K = 1.4; W = int(760 * K)
    grad = Image.new("RGB", (2, 2)); grad.putdata([(40, 244, 255), (50, 175, 255), (80, 140, 255), (178, 55, 255)])
    grad = grad.resize((W, W), Image.BILINEAR)
    def ring(d, width, alpha):
        m = Image.new("L", (W * 2, W * 2), 0); draw = ImageDraw.Draw(m); r = d * K; w = width * K * 2
        draw.ellipse((W - r - w / 2, W - r - w / 2, W + r + w / 2, W + r + w / 2), fill=alpha)
        draw.ellipse((W - r + w / 2, W - r + w / 2, W + r - w / 2, W + r - w / 2), fill=0)
        return m.resize((W, W), Image.LANCZOS)
    blur = lambda m, r: m.filter(ImageFilter.GaussianBlur(r * K))
    a = Image.new("L", (W, W), 0)
    for layer in (blur(ring(600, 50, 150), 40), blur(ring(512, 36, 235), 17),   # wide light
                  ring(528, 44, 55),                                          # glass band
                  ring(600, 3, 95), ring(547, 5, 185),                        # outer and middle rings
                  blur(ring(494, 16, 255), 6), ring(494, 9, 255)):            # bright ring
        a = ImageChops.screen(a, layer)
    art = grad.convert("RGBA"); art.putalpha(a)
    return art
rings().save(next(root.glob("res/drawable*/neon_power_button.png")))
for name, glyph, size in (("neon_power_face", 'android:gravity="center"', 56),
                          ("neon_power_face_on", 'android:top="26dp" android:gravity="top|center_horizontal"', 42)):
    (root / f"res/drawable/{name}.xml").write_text(
        f'<layer-list {NS}>\n    <item android:left="4dp" android:top="4dp" android:right="4dp" android:bottom="4dp">'
        '<shape android:shape="oval"><gradient android:type="radial" android:gradientRadius="80dp" '
        'android:startColor="#FF18203F" android:endColor="#F50A0E20" /></shape></item>\n'
        f'    <item android:width="{size}dp" android:height="{size}dp" {glyph} android:drawable="@drawable/neon_power_glyph" />\n</layer-list>\n')
g = root / "res/drawable/neon_power_glyph.xml"
g.write_text(g.read_text().replace('android:width="32dp"', 'android:width="56dp"').replace('android:height="32dp"', 'android:height="56dp"'))
layout = root / "res/layout/activity_main_neon.xml"
text = layout.read_text()
text = text.replace('150.0dip', '190.0dip').replace('285.0dip', '300.0dip')   # upper limits; NeonFace sets the real size
layout.write_text(text)
print("Neon button on stock geometry")


# ---- glow measured from the reference: light comes from a thin line and dies off quickly.
#      Same canvas (760 units) and ring radii as above, so no geometry changes.
def thin_neon():
    import math
    K = 1.4; W = int(760 * K); S = 2; c = W * S / 2
    def value(r):                                    # alpha at radius r, in units
        d = r - 247
        line = 255 if abs(d) <= 3.6 else 0
        near = 150 * math.exp(-abs(d) / (9 if d > 0 else 5))
        far = 70 * math.exp(-(d / 85) ** 2) if d > 0 else 0
        a = 255 - (255 - near) * (255 - far) / 255
        if 247 < r < 273: a += 12                    # faint glass band
        if abs(r - 273.5) <= 1.8: a += 55            # two thin dim outer rings
        if abs(r - 300) <= 1.3: a += 42
        if r > 300: a *= max(0.0, (340 - r) / 40)    # fully gone before the edge of the picture
        return int(max(line, min(255, a)))
    m = Image.new("L", (W * S, W * S), 0); draw = ImageDraw.Draw(m)
    for px in range(int(341 * K * S), int(225 * K * S), -1):
        v = value(px / (K * S))
        draw.ellipse((c - px, c - px, c + px, c + px), fill=v)
    draw.ellipse((c - 225 * K * S, c - 225 * K * S, c + 225 * K * S, c + 225 * K * S), fill=0)   # clean centre
    m = m.resize((W, W), Image.LANCZOS)
    grad = Image.new("RGB", (2, 2)); grad.putdata([(40, 244, 255), (52, 176, 255), (74, 150, 255), (176, 62, 255)])
    art = grad.resize((W, W), Image.BILINEAR).convert("RGBA"); art.putalpha(m)
    return art
thin_neon().save(next(root.glob("res/drawable*/neon_power_button.png")))
print("Neon glow: thin ring profile")


# ---- approved button (2027-01): ring layer taken from the reference screenshot, dark centre = 41.4% of width
approved = Path(__file__).resolve().parent / "neon_rings_ref.png"
assert approved.exists(), "put neon_rings_ref.png next to patch_neon_assets.py (tools/)"
shutil.copy2(approved, next(root.glob("res/drawable*/neon_power_button.png")))
f = face.read_text()
f = swap(f, "mul-int/lit16 v5, v3, 487", "mul-int/lit16 v5, v3, 414")   # centre stays at 563, ring view at 760
face.write_text(f)
for name, glyph, size in (("neon_power_face", 'android:gravity="center"', 56),
                          ("neon_power_face_on", 'android:top="23dp" android:gravity="top|center_horizontal"', 42)):
    (root / f"res/drawable/{name}.xml").write_text(
        f'<layer-list {NS}>\n    <item><shape android:shape="oval"><solid android:color="#FF0E1327" /></shape></item>\n'
        f'    <item android:width="{size}dp" android:height="{size}dp" {glyph} android:drawable="@drawable/neon_power_glyph" />\n</layer-list>\n')
print("Neon approved button applied")
