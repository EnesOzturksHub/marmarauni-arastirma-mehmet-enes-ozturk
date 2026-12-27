from pathlib import Path

import pandas as pd
import pytest

from kazanim_gorev.analiz import egitilmis_eslestirici, verileri_oku

KOK = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def veri_dizini():
    return KOK / "data"


@pytest.fixture(scope="session")
def gercek_veriler(veri_dizini):
    return verileri_oku(veri_dizini)


@pytest.fixture(scope="session")
def gercek_eslestirici(gercek_veriler):
    return egitilmis_eslestirici(gercek_veriler)


@pytest.fixture
def kucuk_veri(tmp_path):
    """Beklenen sonucu elle bilinen dört programlık yapay veri seti."""
    d = tmp_path / "veri"
    d.mkdir()
    konular = {"A": "bridg concret beam load structur", "B": "patient nurs clinic diseas care",
               "C": "tax ledger audit account invoic", "D": "poem novel rhyme metaphor stanza"}
    metin = {"A": "bridge concrete beam load structure", "B": "patient nurse clinic disease care",
             "C": "tax ledger audit accounting invoice"}
    pd.DataFrame([{"ders_kodu": f"{p}1", "ders_adi": p, "program": p, "kokler": k}
                  for p, k in konular.items()]).to_csv(d / "kazanimlar.csv", index=False)
    gorevler = [{"gorev_id": i, "soc": s, "meslek": s, "tanim": metin[s]}
                for i, s in enumerate("ABC")]
    gorevler += [{"gorev_id": 100 + i, "soc": "X", "meslek": "X", "tanim": f"zebra{chr(97 + i)} qux"}
                 for i in range(26)]
    pd.DataFrame(gorevler).to_csv(d / "gorevler.csv", index=False)
    # D programının hedefi bilerek ilgisiz (C) seçilmiştir: skoru 0 olmalıdır.
    pd.DataFrame({"program": list("ABCD"), "soc": list("ABCC")}).to_csv(
        d / "program_meslek.csv", index=False)
    pd.DataFrame({"program": list("ABCD"), "istihdam_orani": [90, 80, 70, 60],
                  "is_bulma_ay": [5, 6, 7, 8], "kazanc_grubu": [5, 4, 3, 2]}).to_csv(
        d / "istihdam.csv", index=False)
    return d
