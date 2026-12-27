"""Kara kutu testleri: eşdeğerlik sınıfları ve sınır değerleri."""
import pandas as pd
import pytest

from kazanim_gorev.__main__ import main
from kazanim_gorev.modeller import duzey_belirle

pytestmark = pytest.mark.kara_kutu


@pytest.mark.parametrize("skor, beklenen", [
    (0, "Düşük"), (49.9, "Düşük"), (50, "Yüksek"), (50.1, "Yüksek"), (100, "Yüksek")],
    ids=["0", "49.9", "50", "50.1", "100"])
def test_duzey_sinir_degerleri(skor, beklenen):
    assert duzey_belirle(skor) == beklenen


@pytest.mark.parametrize("skor", [-0.1, 100.1])
def test_duzey_gecersiz_araligi_reddeder(skor):
    with pytest.raises(ValueError):
        duzey_belirle(skor)


def test_bozuk_istihdam_orani_kullaniciya_bildirilir(kucuk_veri, tmp_path, capsys):
    yol = kucuk_veri / "istihdam.csv"
    t = pd.read_csv(yol)
    t.loc[0, "istihdam_orani"] = 140
    t.to_csv(yol, index=False)
    assert main(["--veri", str(kucuk_veri), "--cikti", str(tmp_path / "s")]) == 2
    assert "0-100 aralığı dışında" in capsys.readouterr().err
    assert not (tmp_path / "s").exists()


def test_olmayan_klasor_hata_kodu_dondurur(tmp_path, capsys):
    assert main(["--veri", str(tmp_path / "yok")]) == 2
    assert "dosya bulunamadı" in capsys.readouterr().err


@pytest.mark.parametrize("guven", ["0", "1", "-3"])
def test_gecersiz_guven_duzeyi(kucuk_veri, guven, capsys):
    assert main(["--veri", str(kucuk_veri), "--guven", guven]) == 2
    assert "Güven" in capsys.readouterr().err
