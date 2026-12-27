"""Entegrasyon testleri: okuma, eşleştirme ve skor modüllerinin birlikte çalışması."""
import pytest

from kazanim_gorev.__main__ import main
from kazanim_gorev.analiz import (analiz_et, egitilmis_eslestirici, hedef_meslekler,
                                  plasebo_skorlari, sonuc_tablosu, verileri_oku)

pytestmark = pytest.mark.entegrasyon


def test_kucuk_veride_bilinen_skorlar(kucuk_veri):
    v = verileri_oku(kucuk_veri)
    t = sonuc_tablosu(analiz_et(v, egitilmis_eslestirici(v))).set_index("program")
    assert t["skor"].to_dict() == {"A": 100, "B": 100, "C": 100, "D": 0}
    assert t.loc["D", "duzey"] == "Düşük"


def test_istihdam_verisi_olmayan_program_analize_girmez(kucuk_veri):
    v = verileri_oku(kucuk_veri)
    v["istihdam"] = v["istihdam"][v["istihdam"]["program"] != "B"]
    assert {s.program for s in analiz_et(v, egitilmis_eslestirici(v))} == {"A", "C", "D"}


def test_gercek_verinin_butunlugu(gercek_veriler):
    hedefler = hedef_meslekler(gercek_veriler["harita"])
    soclar = set(gercek_veriler["gorev"]["soc"])
    assert all(h <= soclar for h in hedefler.values())
    assert set(hedefler) <= set(gercek_veriler["istihdam"]["program"])


def test_bilgisayar_muhendisligi_dogru_mesleklere_baglanir(gercek_veriler, gercek_eslestirici):
    s = {x.program: x for x in analiz_et(gercek_veriler, gercek_eslestirici)}
    hedef = hedef_meslekler(gercek_veriler["harita"])["Bilgisayar mühendisliği"]
    assert {e.gorev.soc for e in s["Bilgisayar mühendisliği"].eslestirmeler} <= hedef


def test_plasebo_kosegende_yuksek_disinda_dusuk(kucuk_veri):
    v = verileri_oku(kucuk_veri)
    m = plasebo_skorlari(v, egitilmis_eslestirici(v))
    assert [m.loc[p, p] for p in "ABC"] == [100, 100, 100]
    assert m.loc["A", "B"] == 0 and m.loc["B", "A"] == 0


def test_komut_satiri_rapor_modulunu_calistirir(kucuk_veri, tmp_path, capsys):
    assert main(["--veri", str(kucuk_veri), "--cikti", str(tmp_path / "s")]) == 0
    cikti = capsys.readouterr().out
    assert "Spearman" in cikti and "skorlar.png" in cikti
    assert (tmp_path / "s" / "skorlar.png").stat().st_size > 0
