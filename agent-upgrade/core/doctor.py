"""kai doctor — agent self-diagnostics. Sorunu tahmin et, komutla bildir."""
import json, os, shutil, socket, urllib.request

REQUIRED_TOOLS = ["nmap", "searchsploit", "msfconsole", "socat", "nft"]
NICE_TO_HAVE = ["bwrap", "firejail", "tor", "kai"]


def _ollama_ok(host):
    try:
        with urllib.request.urlopen(host + "/api/tags", timeout=3) as r:
            return True, "%d model" % len(json.loads(r.read()).get("models", []))
    except Exception as e:
        return False, str(e)[:80]


def _sock_ok(sock):
    return os.path.exists(sock), sock


def _firstboot_ok(mark="/var/lib/karafsa/.firstboot-done"):
    return os.path.exists(mark), ("tamam" if os.path.exists(mark) else "henuz calismadi")


def run(host="http://127.0.0.1:11434", sock="/run/karafsa/agent.sock",
        which=None, statvfs=None, firstboot_mark=None):
    """Tum kontroller; bagimliliklari enjekte edilebilir (test icin)."""
    which = which or shutil.which
    statvfs = statvfs or os.statvfs
    checks = []

    ok, detail = _ollama_ok(host)
    checks.append(("ollama", ok, detail))
    for t in REQUIRED_TOOLS:
        checks.append(("arac:%s" % t, which(t) is not None, ""))
    for t in NICE_TO_HAVE:
        checks.append(("opsiyonel:%s" % t, which(t) is not None, ""))
    ok, detail = _disk_ok_statvfs(statvfs)
    checks.append(("disk", ok, detail))
    ok, detail = _sock_ok(sock)
    checks.append(("agent-socket", ok, detail))
    ok, detail = _firstboot_ok(firstboot_mark or "/var/lib/karafsa/.firstboot-done")
    checks.append(("opsiyonel:ilk-kurulum", ok, detail))
    return checks


def _disk_ok_statvfs(statvfs, path="/"):
    st = statvfs(path)
    free_gb = st.f_bavail * st.f_frsize / (1 << 30)
    return free_gb >= 2.0, "%.1f GB bos" % free_gb


def render(checks, color=False):
    """Metin raporu. color=True ise ANSI renkleri ekler (varsayilan: duz metin,
    ADDITIONS.md'de belirtildigi gibi)."""
    def tag(ok):
        if not color:
            return "[OK]" if ok else "[!!]"
        return ("\033[32m[OK]\033[0m" if ok else "\033[31m[!!]\033[0m")

    lines = []
    for name, ok, detail in checks:
        lines.append("%s %-22s %s" % (tag(ok), name, detail))
    bad = [c for c in checks if not c[1] and not c[0].startswith("opsiyonel")]
    lines.append("")
    lines.append("sonuc: %d kontrol, %d kritik sorun"
                 % (len(checks), len(bad)))
    return "\n".join(lines)
