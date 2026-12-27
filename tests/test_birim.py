"""Birim testleri (beyaz kutu): tek fonksiyon ve sınıfların dalları."""
import numpy as np
import pandas as pd
import pytest

from kazanim_gorev.analiz import holm, korelasyonlar
from kazanim_gorev.eslestirici import MetinEslestirici, sans_esigi
from kazanim_gorev.metin import koklere_ayir
from kazanim_gorev.modeller import (AnalizSonucu, Eslestirme, Gorev, Kazanim, VeriHatasi, VeriSeti)
from kazanim_gorev.rapor import Rapor

pytestmark = [pytest.mark.birim, pytest.mark.beyaz_kutu]

K = Kazanim("K1", "Ders", "P", ("tax",))
G = Gorev("1", "11-1111", "Meslek", "Prepare tax forms.")
VS = VeriSeti("Deneme", "-", "-", "-", "x.csv", ("a", "b"), ("a",))


def test_kok_bulma_ayni_kokteki_sozcukleri_birlestirir():
    assert koklere_ayir("Designing designs") == ["design", "design"]


def test_durak_ve_ders_sozcukleri_atilir():
    assert koklere_ayir("Introduction to the course") == []


def test_metin_olmayan_girdi_bos_liste_verir():
    assert koklere_ayir(float("nan")) == []


def test_skor_eslesen_oranidir():
    e = [Eslestirme(K, G, b, 0.2) for b in (0.5, 0.3, 0.1, 0.0)]
    assert AnalizSonucu("P", e).skor_hesapla() == 50.0


def test_esige_esit_benzerlik_eslesme_sayilmaz():
    assert not Eslestirme(K, G, 0.2, 0.2).eslesti


def test_bos_eslestirme_hata_verir():
    with pytest.raises(ValueError, match="eşleştirme yok"):
        AnalizSonucu("P").skor_hesapla()


def test_eksik_sutun_bildirilir():
    assert VS.kontrol_et(pd.DataFrame({"a": [1]})) == ["eksik sütun: b"]


def test_bos_tablo_bildirilir():
    assert VS.kontrol_et(pd.DataFrame({"a": [], "b": []})) == ["tablo boş"]


def test_temizleme_eksik_ve_tekrar_satirlari_atar():
    t = VS.temizle(pd.DataFrame({"a": [1, 1, 2, 3], "b": [4, 4, None, 5]}))
    assert t["a"].tolist() == [1, 3]


def test_olmayan_dosya_hata_verir(tmp_path):
    with pytest.raises(VeriHatasi, match="bulunamadı"):
        VS.ice_aktar(tmp_path)


def test_sans_esigi_hedef_sayisi_ile_artar():
    havuz = np.linspace(0, 1, 10001)
    assert sans_esigi(havuz, 1, 0.95) == pytest.approx(0.95, abs=1e-3)
    assert sans_esigi(havuz, 50, 0.95) > sans_esigi(havuz, 5, 0.95)


@pytest.mark.parametrize("n, guven", [(0, 0.95), (5, 0), (5, 1)])
def test_sans_esigi_gecersiz_parametre(n, guven):
    with pytest.raises(ValueError):
        sans_esigi([0.1, 0.2], n, guven)


def test_eslestirici_gecersiz_kullanimlar():
    with pytest.raises(ValueError):
        MetinEslestirici(1.5)
    with pytest.raises(ValueError):
        MetinEslestirici().egit([], [G])
    with pytest.raises(ValueError, match="Hedef"):
        MetinEslestirici().egit([K], [G]).eslestir(0, {"99-9999"})


def test_holm_duzeltmesi():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_az_bolumle_korelasyon_reddedilir():
    with pytest.raises(ValueError, match="dört"):
        korelasyonlar(pd.DataFrame({"skor": [1, 2]}))


def test_bos_rapor_reddedilir():
    with pytest.raises(ValueError):
        Rapor("x", [])
