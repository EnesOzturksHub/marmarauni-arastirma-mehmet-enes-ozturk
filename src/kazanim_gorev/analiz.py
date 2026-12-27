"""Veri okuma, skor hesaplama ve istatistiksel karşılaştırma akışı."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

from .eslestirici import MetinEslestirici
from .modeller import AnalizSonucu, Gorev, Kazanim, VeriSeti

EN_AZ_KOK = 5  # daha kısa içeriklerin (staj, bitirme projesi vb.) konusu ölçülemez
ERISIM = "27.12.2026"
VERI_SETLERI = {
    "kazanim": VeriSeti("Ders içerikleri", "ODTÜ Akademik Katalog", "Hakları saklıdır; yalnızca "
                        "türetilmiş kök listesi", ERISIM, "kazanimlar.csv",
                        ("ders_kodu", "ders_adi", "program", "kokler"), ("ders_kodu",)),
    "gorev": VeriSeti("Meslek görevleri", "O*NET 31.1", "CC BY 4.0", ERISIM, "gorevler.csv",
                      ("gorev_id", "soc", "meslek", "tanim"), ("gorev_id", "meslek")),
    "harita": VeriSeti("Program-meslek eşlemesi", "NCES CIP 2020-SOC 2018", "Kamu malı", ERISIM,
                       "program_meslek.csv", ("program", "soc"), ("program", "soc")),
    "istihdam": VeriSeti("İstihdam göstergeleri", "TÜİK 2025 (ikincil yayım)", "Kaynak gösterilerek",
                         ERISIM, "istihdam.csv",
                         ("program", "istihdam_orani", "is_bulma_ay", "kazanc_grubu"), ("program",)),
}
GOSTERGELER = {"istihdam_orani": "Kayıtlı istihdam oranı (%)",
               "is_bulma_ay": "İlk iş bulma süresi (ay)",
               "kazanc_grubu": "Kazanç grubu (1-5)"}


def verileri_oku(dizin):
    return {ad: vs.ice_aktar(dizin) for ad, vs in VERI_SETLERI.items()}


def kazanimlari_olustur(tablo):
    liste = [Kazanim(r.ders_kodu, r.ders_adi, r.program, tuple(r.kokler.split()))
             for r in tablo.itertuples()]
    return [k for k in liste if len(k.kokler) >= EN_AZ_KOK]


def gorevleri_olustur(tablo):
    return [Gorev(str(r.gorev_id), r.soc, r.meslek, r.tanim) for r in tablo.itertuples()]


def hedef_meslekler(harita):
    return harita.groupby("program")["soc"].agg(set).to_dict()


def egitilmis_eslestirici(veriler, guven=0.95):
    return MetinEslestirici(guven).egit(kazanimlari_olustur(veriler["kazanim"]),
                                        gorevleri_olustur(veriler["gorev"]))


def analiz_et(veriler, eslestirici):
    """Meslek eşlemesi ve istihdam verisi bulunan her program için sonuç üretir."""
    hedefler = hedef_meslekler(veriler["harita"])
    istihdam = veriler["istihdam"].set_index("program")
    sonuclar = {}
    for i, k in enumerate(eslestirici.kazanimlar):
        if k.program not in hedefler or k.program not in istihdam.index:
            continue
        if k.program not in sonuclar:
            g = istihdam.loc[k.program]
            sonuclar[k.program] = AnalizSonucu(k.program, [], float(g["istihdam_orani"]),
                                               float(g["is_bulma_ay"]), float(g["kazanc_grubu"]))
        sonuclar[k.program].eslestirmeler.append(eslestirici.eslestir(i, hedefler[k.program]))
    return sorted(sonuclar.values(), key=lambda s: (-s.skor_hesapla(), s.program))


def sonuc_tablosu(sonuclar):
    return pd.DataFrame([{
        "program": s.program, "kazanim": len(s.eslestirmeler),
        "eslesen": sum(e.eslesti for e in s.eslestirmeler),
        "skor": round(s.skor_hesapla(), 1), "duzey": s.duzey,
        "ort_benzerlik": round(float(np.mean([e.benzerlik for e in s.eslestirmeler])), 3),
        "istihdam_orani": s.istihdam_orani, "is_bulma_ay": s.is_bulma_ay,
        "kazanc_grubu": s.kazanc_grubu} for s in sonuclar])


def holm(p_degerleri):
    """Çoklu karşılaştırma için Holm düzeltmesi."""
    p = np.asarray(p_degerleri, float)
    sonuc, onceki = np.empty(len(p)), 0.0
    for sira, i in enumerate(np.argsort(p)):
        onceki = max(onceki, min(1.0, (len(p) - sira) * p[i]))
        sonuc[i] = onceki
    return sonuc


def _satir_korelasyonu(a, b):
    """İki matrisin karşılıklı satırları arasındaki Pearson korelasyonu."""
    a, b = a - a.mean(axis=1, keepdims=True), b - b.mean(axis=1, keepdims=True)
    payda = np.sqrt((a ** 2).sum(axis=1) * (b ** 2).sum(axis=1))
    return np.divide((a * b).sum(axis=1), payda, out=np.full(len(a), np.nan), where=payda > 0)


def korelasyonlar(tablo, olcut="skor", tekrar=2000, tohum=42):
    """Spearman rho, p, Holm düzeltmeli p ve %95 bootstrap güven aralığı."""
    if len(tablo) < 4:
        raise ValueError("Korelasyon için en az dört bölüm gereklidir")
    rng, satirlar = np.random.default_rng(tohum), []
    for sutun in GOSTERGELER:
        x, y = tablo[olcut].to_numpy(float), tablo[sutun].to_numpy(float)
        rho, p = spearmanr(x, y)
        i = rng.integers(0, len(x), (tekrar, len(x)))
        ornek = _satir_korelasyonu(rankdata(x[i], axis=1), rankdata(y[i], axis=1))
        alt, ust = np.nanpercentile(ornek, [2.5, 97.5])
        satirlar.append({"gosterge": sutun, "n": len(x), "rho": rho, "p": p,
                         "ga_alt": alt, "ga_ust": ust})
    sonuc = pd.DataFrame(satirlar)
    sonuc["p_holm"] = holm(sonuc["p"])
    return sonuc


def plasebo_skorlari(veriler, eslestirici):
    """Her programın kazanımlarını bütün programların hedef meslekleriyle eşleştirir.

    Köşegen gerçek skorları, köşegen dışı ilgisiz mesleklerle elde edilen skorları verir.
    """
    hedefler = hedef_meslekler(veriler["harita"])
    adlar = sorted(set(k.program for k in eslestirici.kazanimlar) & set(hedefler))
    matris = pd.DataFrame(index=adlar, columns=adlar, dtype=float)
    siralar = {a: [i for i, k in enumerate(eslestirici.kazanimlar) if k.program == a]
               for a in adlar}
    for satir in adlar:
        for sutun in adlar:
            matris.loc[satir, sutun] = 100 * np.mean(
                [eslestirici.eslestir(i, hedefler[sutun]).eslesti for i in siralar[satir]])
    return matris
