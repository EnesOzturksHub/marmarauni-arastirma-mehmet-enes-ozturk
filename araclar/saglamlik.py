"""Makaledeki sağlamlık kontrollerini üretir: python araclar/saglamlik.py

1) Farklı güven düzeyleri, 2) plasebo eşleme, 3) hedef görev sayısının etkisi,
4) mühendislik ve diğer bölümlerin ayrı incelenmesi.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr, t as t_dagilimi

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))
from kazanim_gorev.analiz import (GOSTERGELER, analiz_et, egitilmis_eslestirici,  # noqa: E402
                                  hedef_meslekler, korelasyonlar, plasebo_skorlari, sonuc_tablosu,
                                  verileri_oku)


def kismi_spearman(x, y, z):
    """z sabit tutulduğunda x ile y arasındaki kısmi sıra korelasyonu ve p değeri."""
    a, b, c = (np.corrcoef(rankdata(i), rankdata(j))[0, 1] for i, j in ((x, y), (x, z), (y, z)))
    r, sd = (a - b * c) / np.sqrt((1 - b * b) * (1 - c * c)), len(x) - 3
    return r, 2 * t_dagilimi.sf(abs(r) * np.sqrt(sd / (1 - r * r)), sd)


def main():
    veriler = verileri_oku(KOK / "data")
    e = egitilmis_eslestirici(veriler)
    satirlar, tablo = [], None
    for guven in (0.90, 0.95, 0.99):
        e.guven = guven
        t = sonuc_tablosu(analiz_et(veriler, e))
        tablo = t if guven == 0.95 else tablo
        k = korelasyonlar(t, tekrar=200).set_index("gosterge")
        satirlar.append({"guven": guven, "ort_skor": t["skor"].mean(),
                         "yuksek": int((t["duzey"] == "Yüksek").sum()),
                         **{f"rho_{g}": k.loc[g, "rho"] for g in GOSTERGELER},
                         **{f"p_{g}": k.loc[g, "p"] for g in GOSTERGELER}})
    duyarlilik = pd.DataFrame(satirlar).round(3)
    duyarlilik.to_csv(KOK / "sonuc/duyarlilik.csv", index=False, encoding="utf-8-sig")
    print(duyarlilik.T.to_string())

    e.guven = 0.95
    m = plasebo_skorlari(veriler, e)
    m.round(1).to_csv(KOK / "sonuc/plasebo.csv", encoding="utf-8-sig")
    a = m.to_numpy()
    sira = m.rank(axis=1, ascending=False, method="min").to_numpy().diagonal()
    print(f"Plasebo: kendi meslekleri {a.diagonal().mean():.1f}, diğer meslekler "
          f"{a[~np.eye(len(a), dtype=bool)].mean():.1f}; ilk sırada {(sira == 1).sum()}, "
          f"ilk üçte {(sira <= 3).sum()} / {len(a)}")

    sayi = veriler["gorev"].groupby("soc").size()
    hedef = {p: int(sayi[list(s)].sum()) for p, s in hedef_meslekler(veriler["harita"]).items()}
    n = tablo["program"].map(hedef)
    print("Hedef görev sayısı: en az", n.min(), "ortanca", n.median(), "en çok", n.max())
    print("Hedef görev sayısı-skor: rho=%.3f p=%.3f" % tuple(spearmanr(n, tablo["skor"])))
    for g in GOSTERGELER:
        print("Kısmi", g, "rho=%.3f p=%.3f" % kismi_spearman(tablo["skor"], tablo[g], n))
    muh = tablo["program"].str.contains("mühendisliği")
    for ad, t in (("Mühendislik", tablo[muh]), ("Diğer", tablo[~muh])):
        r = {g: tuple(round(float(x), 3) for x in spearmanr(t["skor"], t[g])) for g in GOSTERGELER}
        print(ad, len(t), "ort skor", round(t["skor"].mean(), 1), "ort istihdam",
              round(t["istihdam_orani"].mean(), 1), r)


if __name__ == "__main__":
    main()
