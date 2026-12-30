# Temporary diagnostics: after a crash, the next launch copies the stack trace to the clipboard.
# Run LAST:  python3 tools/patch_crashlog.py decoded
from pathlib import Path
import re, sys

root = Path(sys.argv[1])
C = "Lsu/happ/proxyutility/plus/CrashLog;"
found = list(root.glob("smali*/su/happ/proxyutility/feature/main/MainActivity.smali"))
assert len(found) == 1, found
main = found[0]
s = main.read_text()
s, n = re.subn(r"(\.method (?:public |protected )?(?:final )?onCreate\(Landroid/os/Bundle;\)V\n    \.(?:locals|registers) \d+\n)",
               lambda m: m[1] + f"    invoke-static/range {{p0 .. p0}}, {C}->install(Landroid/content/Context;)V\n", s)
assert n == 1, n
main.write_text(s)
if main.relative_to(root).parts[0] != "smali_classes3":
    dest = root / "smali_classes3" / Path(*main.relative_to(root).parts[1:])
    dest.parent.mkdir(parents=True, exist_ok=True)
    main.rename(dest)

plus = root / "smali_classes3/su/happ/proxyutility/plus"
plus.mkdir(parents=True, exist_ok=True)
(plus / "CrashLog.smali").write_text(f""".class public final {C}
.super Ljava/lang/Object;
.implements Ljava/lang/Thread$UncaughtExceptionHandler;

.field private static installed:Z
.field private final prefs:Landroid/content/SharedPreferences;
.field private final previous:Ljava/lang/Thread$UncaughtExceptionHandler;

.method private constructor <init>(Landroid/content/SharedPreferences;Ljava/lang/Thread$UncaughtExceptionHandler;)V
    .locals 0
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {C}->prefs:Landroid/content/SharedPreferences;
    iput-object p2, p0, {C}->previous:Ljava/lang/Thread$UncaughtExceptionHandler;
    return-void
.end method

.method public static install(Landroid/content/Context;)V
    .locals 5
    const-string v0, "happ_plus_crash"
    const/4 v1, 0x0
    invoke-virtual {{p0, v0, v1}}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    const-string v2, "trace"
    const/4 v3, 0x0
    invoke-interface {{v0, v2, v3}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v3
    if-eqz v3, :no_report
    const-string v4, "clipboard"
    invoke-virtual {{p0, v4}}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v4
    check-cast v4, Landroid/content/ClipboardManager;
    invoke-static {{v2, v3}}, Landroid/content/ClipData;->newPlainText(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Landroid/content/ClipData;
    move-result-object v3
    invoke-virtual {{v4, v3}}, Landroid/content/ClipboardManager;->setPrimaryClip(Landroid/content/ClipData;)V
    const-string v3, "\\u041b\\u043e\\u0433 \\u0432\\u044b\\u043b\\u0435\\u0442\\u0430 \\u0441\\u043a\\u043e\\u043f\\u0438\\u0440\\u043e\\u0432\\u0430\\u043d"
    const/4 v4, 0x1
    invoke-static {{p0, v3, v4}}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
    move-result-object v3
    invoke-virtual {{v3}}, Landroid/widget/Toast;->show()V
    invoke-interface {{v0}}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v3
    invoke-interface {{v3, v2}}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v3
    invoke-interface {{v3}}, Landroid/content/SharedPreferences$Editor;->apply()V
    :no_report
    sget-boolean v1, {C}->installed:Z
    if-nez v1, :done
    const/4 v1, 0x1
    sput-boolean v1, {C}->installed:Z
    invoke-static {{}}, Ljava/lang/Thread;->getDefaultUncaughtExceptionHandler()Ljava/lang/Thread$UncaughtExceptionHandler;
    move-result-object v1
    new-instance v2, {C}
    invoke-direct {{v2, v0, v1}}, {C}-><init>(Landroid/content/SharedPreferences;Ljava/lang/Thread$UncaughtExceptionHandler;)V
    invoke-static {{v2}}, Ljava/lang/Thread;->setDefaultUncaughtExceptionHandler(Ljava/lang/Thread$UncaughtExceptionHandler;)V
    :done
    return-void
.end method

.method public uncaughtException(Ljava/lang/Thread;Ljava/lang/Throwable;)V
    .locals 3
    invoke-static {{p2}}, Landroid/util/Log;->getStackTraceString(Ljava/lang/Throwable;)Ljava/lang/String;
    move-result-object v0
    iget-object v1, p0, {C}->prefs:Landroid/content/SharedPreferences;
    invoke-interface {{v1}}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    const-string v2, "trace"
    invoke-interface {{v1, v2, v0}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v1
    invoke-interface {{v1}}, Landroid/content/SharedPreferences$Editor;->commit()Z
    iget-object v1, p0, {C}->previous:Ljava/lang/Thread$UncaughtExceptionHandler;
    if-eqz v1, :done
    invoke-interface {{v1, p1, p2}}, Ljava/lang/Thread$UncaughtExceptionHandler;->uncaughtException(Ljava/lang/Thread;Ljava/lang/Throwable;)V
    :done
    return-void
.end method
""")
print("Crash log patch applied")