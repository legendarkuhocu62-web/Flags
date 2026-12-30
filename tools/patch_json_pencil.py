# Stage 1: pencil left of the check mark on the JSON profile screen.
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
# classes.dex / classes2.dex are at the 65536 reference limit: move touched classes to classes3
for cls in (one("nj"), one("su/happ/proxyutility/feature/custom_config/ServerCustomConfigActivity")):
    rel = cls.relative_to(root)
    dest = root / "smali_classes3" / Path(*rel.parts[1:])
    dest.parent.mkdir(parents=True, exist_ok=True)
    cls.rename(dest)
print("JSON pencil patch applied")