"""checkpoint.Checkpoint ve doctor.run icin testler."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..",
                                "agent-upgrade", "core"))

from checkpoint import Checkpoint, PHASES


def _mk():
    return Checkpoint(base=tempfile.mkdtemp())


def test_baslangicta_hic_faz_yapilmamis():
    cp = _mk()
    assert cp.done_list() == []
    assert cp.pending() == PHASES


def test_mark_ve_done():
    cp = _mk()
    cp.mark("recon")
    assert cp.done("recon") is True
    assert cp.done("exploit") is False
    assert cp.done_list() == ["recon"]
    assert cp.pending() == ["specialists", "exploit", "post", "report"]


def test_boze_json_dosyasi_done_sayilmaz():
    cp = _mk()
    with open(cp.path("recon"), "w") as f:
        f.write("{bozuk")
    assert cp.done("recon") is False


def test_clear_temizler():
    cp = _mk()
    for p in PHASES:
        cp.mark(p)
    cp.clear()
    assert cp.done_list() == []


def test_age_isaretlenmemis_faz_none_doner():
    cp = _mk()
    assert cp.age("recon") is None


def test_age_isaretli_faz_pozitif_saniye_doner():
    cp = _mk()
    cp.mark("recon")
    age = cp.age("recon")
    assert age is not None
    assert 0 <= age < 5  # az once isaretlendi


# ---- doctor ----

def test_doctor_tum_bagimliliklar_enjekte_edilebilir():
    from doctor import run, render
    checks = run(
        host="http://127.0.0.1:1",           # ollama ulasilamaz
        sock="/tmp/karafsa-test-yok.sock",
        which=lambda t: "/usr/bin/%s" % t,   # tum araclar var
        statvfs=lambda p: type("S", (), {"f_bavail": 10**8, "f_frsize": 4096})(),
    )
    names = [c[0] for c in checks]
    assert "ollama" in names and "disk" in names and "agent-socket" in names
    d = dict((n, ok) for n, ok, _ in checks)
    assert d["ollama"] is False          # kapali port
    assert d["arac:nmap"] is True
    assert d["disk"] is True             # ~381 GB bos
    assert d["agent-socket"] is False
    assert "kritik sorun" in render(checks)


def test_doctor_eksik_arac_bildirir():
    from doctor import run
    checks = run(which=lambda t: None,
                 statvfs=lambda p: type("S", (), {"f_bavail": 1, "f_frsize": 4096})())
    d = dict((n, ok) for n, ok, _ in checks)
    assert d["arac:nmap"] is False
    assert d["disk"] is False            # ~0 GB bos


def test_doctor_ilk_kurulum_isareti_yoksa_false():
    from doctor import run
    checks = run(which=lambda t: "/usr/bin/%s" % t,
                 statvfs=lambda p: type("S", (), {"f_bavail": 10**8, "f_frsize": 4096})(),
                 firstboot_mark="/tmp/karafsa-test-yok-firstboot-mark")
    d = dict((n, ok) for n, ok, _ in checks)
    assert d["opsiyonel:ilk-kurulum"] is False


def test_doctor_ilk_kurulum_isareti_varsa_true(tmp_path=None):
    import tempfile
    mark = os.path.join(tempfile.mkdtemp(), "firstboot-done")
    with open(mark, "w") as f:
        f.write("ok")
    from doctor import run
    checks = run(which=lambda t: "/usr/bin/%s" % t,
                 statvfs=lambda p: type("S", (), {"f_bavail": 10**8, "f_frsize": 4096})(),
                 firstboot_mark=mark)
    d = dict((n, ok) for n, ok, _ in checks)
    assert d["opsiyonel:ilk-kurulum"] is True


def test_doctor_render_renkli_ve_duz_calisir():
    from doctor import render
    checks = [("ollama", True, "1 model"), ("disk", False, "0.5 GB bos")]
    duz = render(checks, color=False)
    renkli = render(checks, color=True)
    assert "[OK]" in duz and "[!!]" in duz
    assert "\033[" in renkli
    assert "kritik sorun" in duz
