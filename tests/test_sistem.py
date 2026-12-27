"""Sistem testleri: programın komut satırından uçtan uca çalıştırılması."""
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

pytestmark = pytest.mark.sistem
KOK = Path(__file__).resolve().parents[1]


def calistir(veri, cikti):
    ortam = {**os.environ, "PYTHONPATH": str(KOK / "src"), "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, "-m", "kazanim_gorev", "--veri", str(veri), "--cikti",
                           str(cikti)], capture_output=True, text=True, encoding="utf-8", env=ortam)


def test_uctan_uca_gercek_veri(veri_dizini, tmp_path):
    s = calistir(veri_dizini, tmp_path / "s")
    assert s.returncode == 0, s.stderr
    assert {p.name for p in (tmp_path / "s").iterdir()} == {
        "bolum_skorlari.csv", "korelasyon.csv", "eslestirmeler.csv", "skorlar.png", "sacilim.png"}
    t = pd.read_csv(tmp_path / "s" / "bolum_skorlari.csv")
    assert t["skor"].between(0, 100).all()
    assert (100 * t["eslesen"] / t["kazanim"]).round(1).equals(t["skor"])


def test_sonuclar_tekrarlanabilir(kucuk_veri, tmp_path):
    for ad in ("bir", "iki"):
        assert calistir(kucuk_veri, tmp_path / ad).returncode == 0
    for dosya in ("bolum_skorlari.csv", "korelasyon.csv", "eslestirmeler.csv"):
        assert (tmp_path / "bir" / dosya).read_bytes() == (tmp_path / "iki" / dosya).read_bytes()
