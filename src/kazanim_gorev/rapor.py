"""Sonuç tabloları ve grafiklerin diske yazılması."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .analiz import GOSTERGELER, korelasyonlar, sonuc_tablosu  # noqa: E402
from .modeller import YUKSEK_ESIGI  # noqa: E402

YUKSEK, DUSUK = "#1f6f8b", "#c8793a"


class Rapor:
    def __init__(self, baslik, sonuclar):
        if not sonuclar:
            raise ValueError("Rapor için en az bir analiz sonucu gereklidir")
        self.baslik = baslik
        self.sonuclar = sonuclar
        self.tablo = sonuc_tablosu(sonuclar)

    def olustur(self, dizin):
        """Tabloları ve grafikleri yazar; oluşan dosya yollarını döndürür."""
        dizin = Path(dizin)
        dizin.mkdir(parents=True, exist_ok=True)
        self.korelasyon = korelasyonlar(self.tablo)
        self.tablo.to_csv(dizin / "bolum_skorlari.csv", index=False, encoding="utf-8-sig")
        self.korelasyon.round(4).to_csv(dizin / "korelasyon.csv", index=False,
                                        encoding="utf-8-sig")
        self._eslestirme_tablosu().to_csv(dizin / "eslestirmeler.csv", index=False,
                                          encoding="utf-8-sig")
        self._skor_grafigi(dizin / "skorlar.png")
        self._sacilim_grafigi(dizin / "sacilim.png")
        return sorted(dizin / a for a in ("bolum_skorlari.csv", "korelasyon.csv",
                                          "eslestirmeler.csv", "skorlar.png", "sacilim.png"))

    def _eslestirme_tablosu(self):
        return pd.DataFrame([{
            "program": s.program, "ders_kodu": e.kazanim.kod, "ders": e.kazanim.ad,
            "meslek": e.gorev.meslek, "gorev": e.gorev.tanim,
            "benzerlik": round(e.benzerlik, 4), "esik": round(e.esik, 4),
            "eslesti": e.eslesti} for s in self.sonuclar for e in s.eslestirmeler])

    def _skor_grafigi(self, yol):
        t = self.tablo.iloc[::-1]
        fig, ax = plt.subplots(figsize=(6.4, 7.6))
        ax.barh(t["program"], t["skor"],
                color=[YUKSEK if d == "Yüksek" else DUSUK for d in t["duzey"]], height=.7)
        for i, s in enumerate(t["skor"]):
            ax.text(s + 1, i, f"{s:.0f}", va="center", fontsize=8)
        ax.axvline(YUKSEK_ESIGI, color="#555", ls="--", lw=1)
        ax.set(xlabel="Kullanım düzeyi skoru (%)", xlim=(0, 105))
        ax.tick_params(axis="y", labelsize=8)
        ax.margins(y=.01)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(yol, dpi=250)
        plt.close(fig)

    def _sacilim_grafigi(self, yol):
        fig, eksenler = plt.subplots(1, 3, figsize=(10.5, 3.4))
        for ax, (sutun, ad), k in zip(eksenler, GOSTERGELER.items(),
                                      self.korelasyon.itertuples()):
            ax.scatter(self.tablo["skor"], self.tablo[sutun], s=26, color=YUKSEK, alpha=.8,
                       edgecolor="white", linewidth=.6)
            ax.set(xlabel="Kullanım düzeyi skoru (%)", ylabel=ad)
            ax.set_title(f"ρ = {k.rho:.2f}, p = {k.p:.3f}".replace(".", ","), fontsize=10)
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(alpha=.2)
        eksenler[2].set_yticks(range(1, 6))
        fig.tight_layout()
        fig.savefig(yol, dpi=250)
        plt.close(fig)
