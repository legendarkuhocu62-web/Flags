# Pencil left of the check mark + picture instead of the flag emoji on the JSON profile screen.
# Run AFTER patch_happ_plus.py:  python3 tools/patch_json_pencil.py decoded
from pathlib import Path
import sys

root = Path(sys.argv[1])

def edit(path, old, new):
    s = path.read_text()
    assert s.count(old) == 1, f"{path.name}: expected 1 match, got {s.count(old)}: {old!r}"
    path.write_text(s.replace(old, new, 1))

def one(name):
    found = list(root.glob(f"smali*/{name}.smali"))
    assert len(found) == 1, f"{name}: {found}"
    return found[0]

PKG = "Lsu/happ/proxyutility/plus/"
ACT = "Lsu/happ/proxyutility/feature/custom_config/ServerCustomConfigActivity;"

# 1. Compose top bar actions: nj.c(), insert IconButton before the check mark
nj = one("nj")
s = nj.read_text()
start = s.index(".method private final c(Ljava/lang/Object;Ljava/lang/Object;Ljava/lang/Object;)")
end = s.index(".end method", start)
body = s[start:end]
assert "check-cast v1, Lph7;" in body
anchor = "    if-eqz v1, :cond_3\n"
assert body.count(anchor) == 1
button = f"""    new-instance v16, {PKG}JsonFlag;
    invoke-direct/range {{v16 .. v16}}, {PKG}JsonFlag;-><init>()V
    const/16 v17, 0x0
    const/16 v18, 0x0
    const/16 v19, 0x0
    const/16 v20, 0x0
    const/16 v21, 0x0
    new-instance v22, {PKG}JsonFlagIcon;
    invoke-direct/range {{v22 .. v22}}, {PKG}JsonFlagIcon;-><init>()V
    move-object/from16 v23, v13
    const/high16 v24, 0x180000
    const/16 v25, 0x3e
    invoke-static/range {{v16 .. v25}}, Lr15;->J(Lns2;La65;ZLrb3;Lw85;Lrk7;Lbt2;Luu2;II)V

"""
body = body.replace(anchor, button + anchor, 1)
nj.write_text(s[:start] + body + s[end:])

# 2. Activity: remember instance, receive the picked image
act = one("su/happ/proxyutility/feature/custom_config/ServerCustomConfigActivity")
edit(act, "    invoke-super {p0, p1}, Landroidx/activity/ComponentActivity;->onCreate(Landroid/os/Bundle;)V\n",
     "    invoke-super {p0, p1}, Landroidx/activity/ComponentActivity;->onCreate(Landroid/os/Bundle;)V\n"
     f"    invoke-static {{p0}}, {PKG}JsonFlag;->bind(Landroid/app/Activity;)V\n")
act.write_text(act.read_text().rstrip() + f"""

.method public onActivityResult(IILandroid/content/Intent;)V
    .locals 0
    invoke-super {{p0, p1, p2, p3}}, Landroidx/activity/ComponentActivity;->onActivityResult(IILandroid/content/Intent;)V
    invoke-static {{p0, p1, p2, p3}}, {PKG}JsonFlag;->result(Landroid/app/Activity;IILandroid/content/Intent;)V
    return-void
.end method
""")

# 3. Helper classes
plus = root / "smali_classes3/su/happ/proxyutility/plus"
plus.mkdir(parents=True, exist_ok=True)

(plus / "JsonFlag.smali").write_text(f""".class public final {PKG}JsonFlag;
.super Ljava/lang/Object;
.implements Lns2;
.implements Landroid/content/DialogInterface$OnClickListener;

.field private static current:Ljava/lang/ref/WeakReference;

.method public constructor <init>()V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static bind(Landroid/app/Activity;)V
    .locals 1
    new-instance v0, Ljava/lang/ref/WeakReference;
    invoke-direct {{v0, p0}}, Ljava/lang/ref/WeakReference;-><init>(Ljava/lang/Object;)V
    sput-object v0, {PKG}JsonFlag;->current:Ljava/lang/ref/WeakReference;
    return-void
.end method

.method private static activity()Landroid/app/Activity;
    .locals 1
    sget-object v0, {PKG}JsonFlag;->current:Ljava/lang/ref/WeakReference;
    if-nez v0, :has
    const/4 v0, 0x0
    return-object v0
    :has
    invoke-virtual {{v0}}, Ljava/lang/ref/WeakReference;->get()Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Landroid/app/Activity;
    return-object v0
.end method

.method private static guid(Landroid/app/Activity;)Ljava/lang/String;
    .locals 2
    invoke-virtual {{p0}}, Landroid/app/Activity;->getIntent()Landroid/content/Intent;
    move-result-object v0
    const-string v1, "guid"
    invoke-virtual {{v0, v1}}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method private static prefs(Landroid/app/Activity;)Landroid/content/SharedPreferences;
    .locals 2
    const-string v0, "happ_plus_flags"
    const/4 v1, 0x0
    invoke-virtual {{p0, v0, v1}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    return-object v0
.end method

# pencil tapped
.method public invoke()Ljava/lang/Object;
    .locals 6
    invoke-static {{}}, {PKG}JsonFlag;->activity()Landroid/app/Activity;
    move-result-object v0
    if-eqz v0, :done
    invoke-static {{v0}}, {PKG}JsonFlag;->guid(Landroid/app/Activity;)Ljava/lang/String;
    move-result-object v1
    if-nez v1, :has_guid
    const-string v2, "\\u0421\\u043d\\u0430\\u0447\\u0430\\u043b\\u0430 \\u0441\\u043e\\u0445\\u0440\\u0430\\u043d\\u0438 \\u043f\\u0440\\u043e\\u0444\\u0438\\u043b\\u044c"
    const/4 v3, 0x0
    invoke-static {{v0, v2, v3}}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
    move-result-object v2
    invoke-virtual {{v2}}, Landroid/widget/Toast;->show()V
    goto :done
    :has_guid
    invoke-static {{v0}}, {PKG}JsonFlag;->prefs(Landroid/app/Activity;)Landroid/content/SharedPreferences;
    move-result-object v2
    invoke-interface {{v2, v1}}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z
    move-result v2
    if-nez v2, :menu
    invoke-static {{v0}}, {PKG}JsonFlag;->pick(Landroid/app/Activity;)V
    goto :done
    :menu
    const/4 v2, 0x2
    new-array v2, v2, [Ljava/lang/CharSequence;
    const/4 v3, 0x0
    const-string v4, "\\u0417\\u0430\\u043c\\u0435\\u043d\\u0438\\u0442\\u044c \\u043a\\u0430\\u0440\\u0442\\u0438\\u043d\\u043a\\u0443"
    aput-object v4, v2, v3
    const/4 v3, 0x1
    const-string v4, "\\u0423\\u0434\\u0430\\u043b\\u0438\\u0442\\u044c \\u043a\\u0430\\u0440\\u0442\\u0438\\u043d\\u043a\\u0443"
    aput-object v4, v2, v3
    new-instance v3, Landroid/app/AlertDialog$Builder;
    invoke-direct {{v3, v0}}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V
    invoke-virtual {{v3, v2, p0}}, Landroid/app/AlertDialog$Builder;->setItems([Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;
    invoke-virtual {{v3}}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;
    :done
    const/4 v0, 0x0
    return-object v0
.end method

.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 3
    invoke-static {{}}, {PKG}JsonFlag;->activity()Landroid/app/Activity;
    move-result-object v0
    if-eqz v0, :done
    if-nez p2, :remove
    invoke-static {{v0}}, {PKG}JsonFlag;->pick(Landroid/app/Activity;)V
    return-void
    :remove
    invoke-static {{v0}}, {PKG}JsonFlag;->guid(Landroid/app/Activity;)Ljava/lang/String;
    move-result-object v1
    invoke-static {{v0}}, {PKG}JsonFlag;->prefs(Landroid/app/Activity;)Landroid/content/SharedPreferences;
    move-result-object v2
    invoke-interface {{v2}}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v2
    invoke-interface {{v2, v1}}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v2
    invoke-interface {{v2}}, Landroid/content/SharedPreferences$Editor;->apply()V
    :done
    return-void
.end method

.method private static pick(Landroid/app/Activity;)V
    .locals 4
    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.intent.action.OPEN_DOCUMENT"
    invoke-direct {{v0, v1}}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-string v1, "image/*"
    invoke-virtual {{v0, v1}}, Landroid/content/Intent;->setType(Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "android.intent.category.OPENABLE"
    invoke-virtual {{v0, v1}}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;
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
    invoke-virtual {{v0, v2, v1}}, Landroid/content/Intent;->putExtra(Ljava/lang/String;[Ljava/lang/String;)Landroid/content/Intent;
    const/16 v1, 0x30a
    invoke-virtual {{p0, v0, v1}}, Landroid/app/Activity;->startActivityForResult(Landroid/content/Intent;I)V
    return-void
.end method

.method public static result(Landroid/app/Activity;IILandroid/content/Intent;)V
    .locals 4
    const/16 v0, 0x30a
    if-ne p1, v0, :done
    const/4 v0, -0x1
    if-ne p2, v0, :done
    if-eqz p3, :done
    invoke-virtual {{p3}}, Landroid/content/Intent;->getData()Landroid/net/Uri;
    move-result-object v0
    if-eqz v0, :done
    invoke-static {{p0}}, {PKG}JsonFlag;->guid(Landroid/app/Activity;)Ljava/lang/String;
    move-result-object v1
    if-eqz v1, :done
    invoke-virtual {{p0}}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;
    move-result-object v2
    const/4 v3, 0x1
    :try_start
    invoke-virtual {{v2, v0, v3}}, Landroid/content/ContentResolver;->takePersistableUriPermission(Landroid/net/Uri;I)V
    :try_end
    .catch Ljava/lang/SecurityException; {{:try_start .. :try_end}} :save
    :save
    invoke-static {{p0}}, {PKG}JsonFlag;->prefs(Landroid/app/Activity;)Landroid/content/SharedPreferences;
    move-result-object v2
    invoke-interface {{v2}}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v2
    invoke-virtual {{v0}}, Landroid/net/Uri;->toString()Ljava/lang/String;
    move-result-object v0
    invoke-interface {{v2, v1, v0}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v2
    invoke-interface {{v2}}, Landroid/content/SharedPreferences$Editor;->apply()V
    :done
    return-void
.end method
""")

(plus / "JsonFlagIcon.smali").write_text(f""".class public final {PKG}JsonFlagIcon;
.super Ljava/lang/Object;
.implements Lbt2;

.method public constructor <init>()V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public J(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    .locals 10
    check-cast p1, Luu2;
    sget v0, Lid6;->icon_edit:I
    invoke-static {{v0, p1}}, Lkr7;->h(ILuu2;)Lie3;
    move-result-object v5
    sget-object v0, Ldp;->a:Lq12;
    invoke-virtual {{p1, v0}}, Luu2;->j(Lta6;)Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Lcp;
    iget-object v0, v0, Lcp;->b:Lbs;
    iget-wide v2, v0, Lbs;->a:J
    const/4 v0, 0x0
    const/4 v1, 0x2
    move-object v4, p1
    const/4 v6, 0x0
    const-string v7, "flag"
    invoke-static/range {{v0 .. v7}}, Lfv4;->c(IIJLuu2;Lie3;La65;Ljava/lang/String;)V
    sget-object v0, Lx29;->a:Lx29;
    return-object v0
.end method
""")

# 4. Fix in patch_happ_plus.py: takePersistableUriPermission accepts only read/write bits
srv = one("su/happ/proxyutility/ui/ServerActivity")
s = srv.read_text()
if "const/16 v3, 0x41\n" in s:
    edit(srv, "const/16 v3, 0x41\n", "const/4 v3, 0x1\n")
# ---- Stage 2: picture instead of the flag emoji inside the "Name" field ----
import re

def sub1(path, pattern, repl):
    s = path.read_text()
    s, n = re.subn(pattern, repl, s, flags=re.S)
    assert n == 1, f"{path.name}: {n} matches for {pattern!r}"
    path.write_text(s)

J = PKG + "JsonFlag;"
jf = plus / "JsonFlag.smali"

# redraw after pick / delete
sub1(jf, r"(move-result-object v2\n    invoke-interface \{v2\}, Landroid/content/SharedPreferences\$Editor;->apply\(\)V\n)(    :done\n    return-void\n\.end method\n\n\.method private static pick)",
     lambda m: m[1] + f"    invoke-static {{}}, {J}->changed()V\n" + m[2])
sub1(jf, r"(->putString\(Ljava/lang/String;Ljava/lang/String;\)Landroid/content/SharedPreferences\$Editor;\n    move-result-object v2\n    invoke-interface \{v2\}, Landroid/content/SharedPreferences\$Editor;->apply\(\)V\n)",
     lambda m: m[1] + f"    invoke-static {{}}, {J}->changed()V\n")

jf.write_text(jf.read_text() + f"""
# ---- Name field ----
.method private static state()Lcr5;
    .locals 2
    sget-object v0, {J}->version:Lcr5;
    if-nez v0, :has
    const/4 v1, 0x0
    invoke-static {{v1}}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v1
    invoke-static {{v1}}, Lmt7;->k(Ljava/lang/Object;)Lcr5;
    move-result-object v0
    sput-object v0, {J}->version:Lcr5;
    :has
    return-object v0
.end method

# reading it inside composition subscribes that scope
.method private static version()I
    .locals 1
    invoke-static {{}}, {J}->state()Lcr5;
    move-result-object v0
    invoke-virtual {{v0}}, Lcr5;->getValue()Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Ljava/lang/Integer;
    invoke-virtual {{v0}}, Ljava/lang/Integer;->intValue()I
    move-result v0
    return v0
.end method

.method public static changed()V
    .locals 2
    invoke-static {{}}, {J}->version()I
    move-result v0
    add-int/lit8 v0, v0, 0x1
    invoke-static {{v0}}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v0
    invoke-static {{}}, {J}->state()Lcr5;
    move-result-object v1
    invoke-virtual {{v1, v0}}, Lcr5;->setValue(Ljava/lang/Object;)V
    return-void
.end method

.method private static uri()Ljava/lang/String;
    .locals 3
    const/4 v2, 0x0
    invoke-static {{}}, {J}->activity()Landroid/app/Activity;
    move-result-object v0
    if-eqz v0, :none
    invoke-static {{v0}}, {J}->guid(Landroid/app/Activity;)Ljava/lang/String;
    move-result-object v1
    if-eqz v1, :none
    invoke-static {{v0}}, {J}->prefs(Landroid/app/Activity;)Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {{v0, v1, v2}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v2
    :none
    return-object v2
.end method

# leading country flag (two regional indicators) if a picture replaces it, else ""
.method private static prefix(Ljava/lang/String;)Ljava/lang/String;
    .locals 5
    const-string v0, ""
    invoke-static {{}}, {J}->uri()Ljava/lang/String;
    move-result-object v1
    if-eqz v1, :none
    invoke-virtual {{p0}}, Ljava/lang/String;->length()I
    move-result v1
    const/4 v2, 0x4
    if-lt v1, v2, :none
    const/4 v1, 0x0
    :loop
    invoke-virtual {{p0, v1}}, Ljava/lang/String;->codePointAt(I)I
    move-result v3
    const v4, 0x1f1e6
    if-lt v3, v4, :none
    const v4, 0x1f1ff
    if-gt v3, v4, :none
    add-int/lit8 v1, v1, 0x2
    if-lt v1, v2, :loop
    const/4 v1, 0x0
    invoke-virtual {{p0, v1, v2}}, Ljava/lang/String;->substring(II)Ljava/lang/String;
    move-result-object v0
    :none
    return-object v0
.end method

# opens a group keyed by the picture version, returns the text the field should show
.method public static begin(Luu2;Ljava/lang/String;)Ljava/lang/String;
    .locals 3
    invoke-static {{p1}}, {J}->prefix(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    invoke-virtual {{v0}}, Ljava/lang/String;->length()I
    move-result v0
    invoke-static {{}}, {J}->version()I
    move-result v1
    mul-int/lit8 v1, v1, 0x10
    add-int/2addr v1, v0
    const v2, 0x4a120000
    add-int/2addr v1, v2
    invoke-virtual {{p0, v1}}, Luu2;->X(I)V
    invoke-virtual {{p1, v0}}, Ljava/lang/String;->substring(I)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public static end(Luu2;)V
    .locals 1
    const/4 v0, 0x0
    invoke-virtual {{p0, v0}}, Luu2;->p(Z)V
    return-void
.end method

# glue the hidden emoji back before the screen stores the new name
.method public static wrap(Lqs2;Lg98;)Lqs2;
    .locals 2
    iget-object v0, p1, Lg98;->a:Ljava/lang/String;
    invoke-static {{v0}}, {J}->prefix(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    invoke-virtual {{v0}}, Ljava/lang/String;->length()I
    move-result v1
    if-eqz v1, :plain
    new-instance v1, {PKG}JsonFlagName;
    invoke-direct {{v1, p0, v0}}, {PKG}JsonFlagName;-><init>(Lqs2;Ljava/lang/String;)V
    return-object v1
    :plain
    return-object p0
.end method

# invisible mark: r15.I is shared, only this screen's Name row gets the picture
.method public static mark(Ljava/lang/String;)Ljava/lang/String;
    .locals 1
    const-string v0, "\\u2063"
    invoke-virtual {{p0, v0}}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public static arm(Ljava/lang/String;)V
    .locals 1
    const-string v0, "\\u2063"
    invoke-virtual {{p0, v0}}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z
    move-result v0
    sput-boolean v0, {J}->armed:Z
    return-void
.end method

.method private static load(Ljava/lang/String;)Landroid/graphics/drawable/Drawable;
    .locals 6
    sget-object v0, {J}->cacheUri:Ljava/lang/String;
    invoke-virtual {{p0, v0}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v0
    if-eqz v0, :decode
    sget-object v0, {J}->cache:Landroid/graphics/drawable/Drawable;
    return-object v0
    :decode
    const/4 v4, 0x0
    :try_start
    invoke-static {{}}, {J}->activity()Landroid/app/Activity;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;
    move-result-object v1
    invoke-static {{p0}}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v2
    new-instance v3, Landroid/graphics/BitmapFactory$Options;
    invoke-direct {{v3}}, Landroid/graphics/BitmapFactory$Options;-><init>()V
    const/4 v5, 0x1
    iput-boolean v5, v3, Landroid/graphics/BitmapFactory$Options;->inJustDecodeBounds:Z
    invoke-virtual {{v1, v2}}, Landroid/content/ContentResolver;->openInputStream(Landroid/net/Uri;)Ljava/io/InputStream;
    move-result-object v5
    invoke-static {{v5, v4, v3}}, Landroid/graphics/BitmapFactory;->decodeStream(Ljava/io/InputStream;Landroid/graphics/Rect;Landroid/graphics/BitmapFactory$Options;)Landroid/graphics/Bitmap;
    invoke-virtual {{v5}}, Ljava/io/InputStream;->close()V
    const/4 v5, 0x1
    :sample
    iget v0, v3, Landroid/graphics/BitmapFactory$Options;->outWidth:I
    div-int/2addr v0, v5
    const/16 v4, 0x100
    if-gt v0, v4, :bigger
    iget v0, v3, Landroid/graphics/BitmapFactory$Options;->outHeight:I
    div-int/2addr v0, v5
    if-le v0, v4, :sized
    :bigger
    mul-int/lit8 v5, v5, 0x2
    goto :sample
    :sized
    const/4 v4, 0x0
    iput v5, v3, Landroid/graphics/BitmapFactory$Options;->inSampleSize:I
    iput-boolean v4, v3, Landroid/graphics/BitmapFactory$Options;->inJustDecodeBounds:Z
    invoke-virtual {{v1, v2}}, Landroid/content/ContentResolver;->openInputStream(Landroid/net/Uri;)Ljava/io/InputStream;
    move-result-object v5
    const/4 v4, 0x0
    invoke-static {{v5, v4, v3}}, Landroid/graphics/BitmapFactory;->decodeStream(Ljava/io/InputStream;Landroid/graphics/Rect;Landroid/graphics/BitmapFactory$Options;)Landroid/graphics/Bitmap;
    move-result-object v2
    invoke-virtual {{v5}}, Ljava/io/InputStream;->close()V
    if-eqz v2, :fail
    new-instance v3, Landroid/graphics/drawable/BitmapDrawable;
    invoke-static {{}}, {J}->activity()Landroid/app/Activity;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-direct {{v3, v0, v2}}, Landroid/graphics/drawable/BitmapDrawable;-><init>(Landroid/content/res/Resources;Landroid/graphics/Bitmap;)V
    sput-object v3, {J}->cache:Landroid/graphics/drawable/Drawable;
    sput-object p0, {J}->cacheUri:Ljava/lang/String;
    :try_end
    .catch Ljava/lang/Exception; {{:try_start .. :try_end}} :error
    return-object v3
    :error
    move-exception v0
    :fail
    const/4 v0, 0x0
    return-object v0
.end method

.method public static image(Luu2;)V
    .locals 9
    sget-boolean v0, {J}->armed:Z
    if-eqz v0, :skip
    const v0, 0x4a11f1a9
    invoke-virtual {{p0, v0}}, Luu2;->X(I)V
    invoke-static {{}}, {J}->version()I
    invoke-static {{}}, {J}->uri()Ljava/lang/String;
    move-result-object v0
    if-eqz v0, :close
    invoke-static {{v0}}, {J}->load(Ljava/lang/String;)Landroid/graphics/drawable/Drawable;
    move-result-object v1
    if-eqz v1, :close
    new-instance v7, Lcom/google/accompanist/drawablepainter/DrawablePainter;
    invoke-direct {{v7, v1}}, Lcom/google/accompanist/drawablepainter/DrawablePainter;-><init>(Landroid/graphics/drawable/Drawable;)V
    new-instance v0, Landroidx/compose/foundation/layout/a;
    const/high16 v1, 0x41b00000    # 22.0f
    const/high16 v2, 0x41b00000
    const/high16 v3, 0x41b00000
    const/high16 v4, 0x41b00000
    const/4 v5, 0x1
    const/4 v6, 0x0
    invoke-direct/range {{v0 .. v6}}, Landroidx/compose/foundation/layout/a;-><init>(FFFFZI)V
    sget-object v1, Lx55;->X:Lx55;
    invoke-interface {{v1, v0}}, La65;->z(La65;)La65;
    move-result-object v1
    const/4 v2, 0x0
    const/4 v3, 0x0
    invoke-static {{v1, v7, v2, v3}}, Landroidx/compose/ui/draw/a;->a(La65;Lyp5;Lk70;I)La65;
    move-result-object v1
    invoke-static {{p0, v1}}, Luf7;->h(Luu2;La65;)V
    :close
    const/4 v0, 0x0
    invoke-virtual {{p0, v0}}, Luu2;->p(Z)V
    :skip
    return-void
.end method
""")
sub1(jf, r"(\.field private static current:Ljava/lang/ref/WeakReference;\n)",
     lambda m: m[1] + ".field private static version:Lcr5;\n.field private static armed:Z\n"
     ".field private static cacheUri:Ljava/lang/String;\n.field private static cache:Landroid/graphics/drawable/Drawable;\n")

(plus / "JsonFlagName.smali").write_text(f""".class public final {PKG}JsonFlagName;
.super Ljava/lang/Object;
.implements Lqs2;

.field private final next:Lqs2;
.field private final flag:Ljava/lang/String;

.method public constructor <init>(Lqs2;Ljava/lang/String;)V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {PKG}JsonFlagName;->next:Lqs2;
    iput-object p2, p0, {PKG}JsonFlagName;->flag:Ljava/lang/String;
    return-void
.end method

.method public B(Ljava/lang/Object;)Ljava/lang/Object;
    .locals 2
    iget-object v0, p0, {PKG}JsonFlagName;->flag:Ljava/lang/String;
    invoke-static {{p1}}, Ljava/lang/String;->valueOf(Ljava/lang/Object;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {{v0, v1}}, Ljava/lang/String;->concat(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    iget-object v1, p0, {PKG}JsonFlagName;->next:Lqs2;
    invoke-interface {{v1, v0}}, Lqs2;->B(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v0
    return-object v0
.end method
""")

kh7 = one("kh7")
sub1(kh7, r"(    invoke-static \{v3, p4, v10, v1\}, Lfn8;->U\(Ljava/lang/String;Luu2;II\)Len8;\n.*?move-result-object [vp]\d+\n)",
     lambda m: f"    invoke-static {{p4, v3}}, {J}->begin(Luu2;Ljava/lang/String;)Ljava/lang/String;\n    move-result-object v3\n"
     + m[1] + f"    invoke-static {{p4}}, {J}->end(Luu2;)V\n")

n33 = one("n33")
sub1(n33, r"(sget v5, Lqe6;->sub_properties_subscription_title:I\n.*?move-result-object v7\n)",
     lambda m: m[1] + f"    invoke-static {{v7}}, {J}->mark(Ljava/lang/String;)Ljava/lang/String;\n    move-result-object v7\n")
sub1(n33, r"(sub_properties_subscription_title.*?check-cast v12, Lqs2;\n)",
     lambda m: m[1] + f"    invoke-static {{v12, v4}}, {J}->wrap(Lqs2;Lg98;)Lqs2;\n    move-result-object v12\n")

r15 = one("r15")
s = r15.read_text()
a = s.index(".method public static final I(Ljava/lang/String;Ljava/lang/String;Lqs2;La65;Len8;")
b = s.index(".end method", a)
body = s[a:b]
assert body.count("    new-instance v7, Lac4;\n") == 1
body = body.replace("    new-instance v7, Lac4;\n",
    f"    invoke-static/range {{p0 .. p0}}, {J}->arm(Ljava/lang/String;)V\n"
    f"    invoke-static/range {{v15 .. v15}}, {J}->image(Luu2;)V\n"
    "    new-instance v7, Lac4;\n")
r15.write_text(s[:a] + body + s[b:])

extra = [one("kh7"), one("n33"), one("r15")]

# classes.dex / classes2.dex are at the 65536 reference limit: move touched classes to classes3
for cls in (one("nj"), one("su/happ/proxyutility/feature/custom_config/ServerCustomConfigActivity"), *extra):
    rel = cls.relative_to(root)
    if rel.parts[0] == "smali_classes3":
        continue
    dest = root / "smali_classes3" / Path(*rel.parts[1:])
    dest.parent.mkdir(parents=True, exist_ok=True)
    cls.rename(dest)
print("JSON pencil patch applied")