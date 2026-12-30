from pathlib import Path
import re, sys

root = Path(sys.argv[1])
server = root / "smali_classes2/su/happ/proxyutility/ui/ServerActivity.smali"
wg = root / "smali_classes2/wg7.smali"
manifest = root / "AndroidManifest.xml"
assert server.exists() and wg.exists() and manifest.exists()

# Bind a selected image URI to the server's stable GUID and retain the original flag as fallback.
s = wg.read_text()
old = ".method public final e(Lzc8;I)V\n    .locals 1\n"
assert old in s
s = s.replace(old, ".method public final e(Lzc8;I)V\n    .locals 4\n", 1)
needle = "    iget-object p0, p0, Lqc8;->a:Lsu/happ/proxyutility/dto/ServerCache;\n"
assert needle in s
s = s.replace(needle, needle + "    invoke-virtual {p0}, Lsu/happ/proxyutility/dto/ServerCache;->d()Ljava/lang/String;\n    move-result-object v1\n", 1)
pattern = r"    iget-object p1, p1, Ljq3;->i0:Ljava/lang/Object;\n.*?    return-void\n(?=\.end method)"
replacement = """    iget-object p1, p1, Ljq3;->i0:Ljava/lang/Object;
    check-cast p1, Landroidx/appcompat/widget/AppCompatImageView;
    move-object v2, p1
    move v0, p0
    # Match the rounded flag tile used by Happ: clip image content to a rounded outline.
    new-instance v3, Landroid/graphics/drawable/GradientDrawable;
    invoke-direct {v3}, Landroid/graphics/drawable/GradientDrawable;-><init>()V
    const/4 p0, 0x0
    invoke-virtual {v3, p0}, Landroid/graphics/drawable/GradientDrawable;->setColor(I)V
    const/high16 p0, 0x40900000    # 4.5px radius, scaled below to density
    invoke-virtual {v2}, Landroid/view/View;->getResources()Landroid/content/res/Resources;
    move-result-object p1
    invoke-virtual {p1}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object p1
    iget p1, p1, Landroid/util/DisplayMetrics;->density:F
    mul-float/2addr p0, p1
    invoke-virtual {v3, p0}, Landroid/graphics/drawable/GradientDrawable;->setCornerRadius(F)V
    invoke-virtual {v2, v3}, Landroid/view/View;->setBackground(Landroid/graphics/drawable/Drawable;)V
    const/4 p0, 0x1
    invoke-virtual {v2, p0}, Landroid/view/View;->setClipToOutline(Z)V
    sget-object p0, Landroid/widget/ImageView$ScaleType;->CENTER_CROP:Landroid/widget/ImageView$ScaleType;
    invoke-virtual {v2, p0}, Landroid/widget/ImageView;->setScaleType(Landroid/widget/ImageView$ScaleType;)V
    invoke-virtual {v2}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v3
    const-string p0, "happ_plus_flags"
    const/4 p1, 0x0
    invoke-virtual {v3, p0, p1}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v3
    const/4 p0, 0x0
    invoke-interface {v3, v1, p0}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    if-eqz v3, :use_default_flag
    invoke-static {v3}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v3
    invoke-virtual {v2, v3}, Landroid/widget/ImageView;->setImageURI(Landroid/net/Uri;)V
    goto :flag_image_done
    :use_default_flag
    invoke-virtual {v2, v0}, Landroidx/appcompat/widget/AppCompatImageView;->setImageResource(I)V
    :flag_image_done
    return-void
"""
s, count = re.subn(pattern, replacement, s, count=1, flags=re.S)
assert count == 1
wg.write_text(s)

# Turn the existing save action view into pencil + save, preserving the original save callback.
s = server.read_text()
# Explicitly attach the custom action layout: some AppCompat menu paths return
# a null actionView for app:actionLayout unless setActionView is called.
public_xml = (root / "res/values/public.xml").read_text()
layout_match = re.search(r'<public type="layout" name="menu_item_save" id="(0x[0-9a-fA-F]+)"', public_xml)
assert layout_match, "menu_item_save resource ID not found"
layout_id = layout_match.group(1)
action_view_call = "    invoke-interface {v0}, Landroid/view/MenuItem;->getActionView()Landroid/view/View;\n"
assert action_view_call in s, "getActionView call not found"
old = ".method public final onCreateOptionsMenu(Landroid/view/Menu;)Z\n    .locals 4\n"
assert old in s
s = s.replace(old, ".method public final onCreateOptionsMenu(Landroid/view/Menu;)Z\n    .locals 5\n", 1)
old = """    const/4 v2, 0x0

    .line 24
    if-eqz v1, :cond_0

    .line 25
    .line 26
    new-instance v3, Lng7;

    .line 27
    .line 28
    invoke-direct {v3, p0, v2}, Lng7;-><init>(Lsu/happ/proxyutility/ui/ServerActivity;B)V

    .line 29
    .line 30
    .line 31
    invoke-virtual {v1, v3}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    .line 32
    .line 33
    .line 34
    :cond_0
"""
new = """    const/4 v2, 0x0
    if-eqz v1, :cond_0
    const v3, 0x01020019
    invoke-virtual {v1, v3}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :cond_0
    new-instance v4, Lng7;
    invoke-direct {v4, p0, v2}, Lng7;-><init>(Lsu/happ/proxyutility/ui/ServerActivity;B)V
    invoke-virtual {v3, v4}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    const v3, 0x0102001a
    invoke-virtual {v1, v3}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v3
    if-eqz v3, :cond_0
    new-instance v4, Lsu/happ/proxyutility/plus/FlagPickerClickListener;
    invoke-direct {v4, p0}, Lsu/happ/proxyutility/plus/FlagPickerClickListener;-><init>(Lsu/happ/proxyutility/ui/ServerActivity;)V
    invoke-virtual {v3, v4}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    :cond_0
"""
assert old in s
s = s.replace(old, new, 1)

methods = """

.method public final openFlagPicker()V
    .locals 4
    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.intent.action.OPEN_DOCUMENT"
    invoke-direct {v0, v1}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-string v1, "image/*"
    invoke-virtual {v0, v1}, Landroid/content/Intent;->setType(Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "android.intent.category.OPENABLE"
    invoke-virtual {v0, v1}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;
    const/4 v1, 0x3
    new-array v1, v1, [Ljava/lang/String;
    const/4 v2, 0x0
    const-string v3, "image/png"
    aput-object v3, v1, v2
    const/4 v2, 0x1
    const-string v3, "image/jpeg"
    aput-object v3, v1, v2
    const/4 v2, 0x2
    const-string v3, "image/webp"
    aput-object v3, v1, v2
    const-string v2, "android.intent.extra.MIME_TYPES"
    invoke-virtual {v0, v2, v1}, Landroid/content/Intent;->putExtra(Ljava/lang/String;[Ljava/lang/String;)Landroid/content/Intent;
    const/16 v1, 0x309
    invoke-virtual {p0, v0, v1}, Landroid/app/Activity;->startActivityForResult(Landroid/content/Intent;I)V
    return-void
.end method

.method protected onActivityResult(IILandroid/content/Intent;)V
    .locals 5
    invoke-super {p0, p1, p2, p3}, Lsu/happ/proxyutility/ui/BaseActivity;->onActivityResult(IILandroid/content/Intent;)V
    const/16 v0, 0x309
    if-ne p1, v0, :result_done
    const/4 v0, -0x1
    if-ne p2, v0, :result_done
    if-eqz p3, :result_done
    invoke-virtual {p3}, Landroid/content/Intent;->getData()Landroid/net/Uri;
    move-result-object v1
    if-eqz v1, :result_done
    invoke-virtual {p0}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;
    move-result-object v2
    const/16 v3, 0x41
    :try_start_flag_permission
    invoke-virtual {v2, v1, v3}, Landroid/content/ContentResolver;->takePersistableUriPermission(Landroid/net/Uri;I)V
    :try_end_flag_permission
    .catch Ljava/lang/SecurityException; {:try_start_flag_permission .. :try_end_flag_permission} :catch_flag_permission
    goto :save_flag_uri
    :catch_flag_permission
    move-exception v4
    :save_flag_uri
    const-string v2, "happ_plus_flags"
    const/4 v3, 0x0
    invoke-virtual {p0, v2, v3}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v2
    invoke-interface {v2}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v2
    invoke-virtual {p0}, Lsu/happ/proxyutility/ui/ServerActivity;->C()Ljava/lang/String;
    move-result-object v3
    invoke-virtual {v1}, Landroid/net/Uri;->toString()Ljava/lang/String;
    move-result-object v1
    invoke-interface {v2, v3, v1}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    invoke-interface {v1}, Landroid/content/SharedPreferences$Editor;->apply()V
    :result_done
    return-void
.end method
"""
s = s.rstrip() + methods + "\n"
server.write_text(s)

listener = root / "smali_classes2/su/happ/proxyutility/plus/FlagPickerClickListener.smali"
listener.parent.mkdir(parents=True, exist_ok=True)
listener.write_text(""".class public final Lsu/happ/proxyutility/plus/FlagPickerClickListener;
.super Ljava/lang/Object;
.implements Landroid/view/View$OnClickListener;

.field private final activity:Lsu/happ/proxyutility/ui/ServerActivity;

.method public constructor <init>(Lsu/happ/proxyutility/ui/ServerActivity;)V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lsu/happ/proxyutility/plus/FlagPickerClickListener;->activity:Lsu/happ/proxyutility/ui/ServerActivity;
    return-void
.end method

.method public onClick(Landroid/view/View;)V
    .locals 0
    iget-object p1, p0, Lsu/happ/proxyutility/plus/FlagPickerClickListener;->activity:Lsu/happ/proxyutility/ui/ServerActivity;
    invoke-virtual {p1}, Lsu/happ/proxyutility/ui/ServerActivity;->openFlagPicker()V
    return-void
.end method
""")

layout = root / "res/layout/menu_item_save.xml"
layout.write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="wrap_content"
    android:layout_height="match_parent"
    android:orientation="horizontal">
    <ImageView
        android:id="@android:id/button2"
        android:layout_width="48dp"
        android:layout_height="match_parent"
        android:background="?android:attr/selectableItemBackgroundBorderless"
        android:contentDescription="Choose custom flag"
        android:padding="12dp"
        android:src="@drawable/icon_edit" />
    <ImageView
        android:id="@android:id/button1"
        android:layout_width="48dp"
        android:layout_height="match_parent"
        android:background="?android:attr/selectableItemBackgroundBorderless"
        android:contentDescription="Save profile"
        android:padding="12dp"
        android:src="@drawable/ic_action_done" />
</LinearLayout>
""")

m = manifest.read_text()
m = m.replace('package="su.happ.proxyutility"', 'package="su.happ.proxyutility.plus"', 1)
m = m.replace('android:authorities="su.happ.proxyutility.', 'android:authorities="su.happ.proxyutility.plus.')
m = m.replace('android:name="su.happ.proxyutility.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"', 'android:name="su.happ.proxyutility.plus.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"')
manifest.write_text(m)

# Rewrite explicit intra-app broadcast targets to the Happ+ application ID.
# These are distinct from API bundle IDs and must follow the renamed package.
for smali_file in root.glob("smali*/**/*.smali"):
    lines = smali_file.read_text(errors="ignore").splitlines(keepends=True)
    changed = False
    for i, line in enumerate(lines):
        match = re.search(r'const-string (v\\d+|p\\d+), "su\\.happ\\.proxyutility"', line)
        if not match:
            continue
        register = match.group(1)
        for j in range(i + 1, min(i + 22, len(lines))):
            if re.search(r'->setPackage\\(Ljava/lang/String;\\)Landroid/content/Intent;', lines[j]):
                if re.search(r'\\{[^}]*\\b' + re.escape(register) + r'\\}', lines[j]):
                    lines[i] = line.replace('"su.happ.proxyutility"', '"su.happ.proxyutility.plus"')
                    changed = True
                break
    if changed:
        smali_file.write_text("".join(lines))

# Keep the FileProvider authority in bytecode synchronized with the renamed manifest authority.
for smali_file in root.glob("smali*/**/*.smali"):
    bytecode = smali_file.read_text(errors="ignore")
    updated = bytecode.replace('"su.happ.proxyutility.provider"', '"su.happ.proxyutility.plus.provider"')
    if updated != bytecode:
        smali_file.write_text(updated)

strings = root / "res/values/strings.xml"
st = strings.read_text()
st2 = re.sub(r'(<string name="app_name">).*?(</string>)', r'\1Happ+\2', st, count=1)
assert st2 != st
strings.write_text(st2)
print("Happ+ patch applied")
