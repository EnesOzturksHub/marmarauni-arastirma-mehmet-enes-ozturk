"""Sınıf diyagramındaki varlık sınıfları."""
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

YUKSEK_ESIGI = 50.0


class VeriHatasi(ValueError):
    """İçe aktarılan veri seti kontrolden geçemediğinde fırlatılır."""


@dataclass(frozen=True)
class VeriSeti:
    ad: str
    kaynak: str
    lisans: str
    erisim_tarihi: str
    dosya: str
    zorunlu_sutunlar: tuple
    anahtar: tuple

    def ice_aktar(self, dizin):
        """CSV dosyasını okur, kontrol eder ve temizlenmiş tabloyu döndürür."""
        yol = Path(dizin) / self.dosya
        if not yol.exists():
            raise VeriHatasi(f"{self.ad}: dosya bulunamadı ({yol})")
        tablo = pd.read_csv(yol)
        hatalar = self.kontrol_et(tablo)
        if hatalar:
            raise VeriHatasi(f"{self.ad}: " + "; ".join(hatalar))
        return self.temizle(tablo)

    def kontrol_et(self, tablo):
        """Yapısal hataların listesini döndürür; liste boşsa veri kullanılabilir."""
        eksik = [s for s in self.zorunlu_sutunlar if s not in tablo.columns]
        if eksik:
            return ["eksik sütun: " + ", ".join(eksik)]
        if tablo.empty:
            return ["tablo boş"]
        hatalar = []
        if "istihdam_orani" in tablo.columns:
            if not tablo["istihdam_orani"].dropna().between(0, 100).all():
                hatalar.append("istihdam oranı 0-100 aralığı dışında")
        return hatalar

    def temizle(self, tablo):
        """Zorunlu alanı eksik ve anahtarı tekrar eden satırları çıkarır."""
        return (tablo.dropna(subset=list(self.zorunlu_sutunlar))
                .drop_duplicates(subset=list(self.anahtar))
                .reset_index(drop=True))


@dataclass(frozen=True)
class Kazanim:
    kod: str
    ad: str
    program: str
    kokler: tuple


@dataclass(frozen=True)
class Gorev:
    kimlik: str
    soc: str
    meslek: str
    tanim: str


@dataclass(frozen=True)
class Eslestirme:
    """Bir kazanım ile ona en benzer hedef görevin bağı."""
    kazanim: Kazanim
    gorev: Gorev
    benzerlik: float
    esik: float

    @property
    def eslesti(self):
        return self.benzerlik > self.esik


@dataclass
class AnalizSonucu:
    program: str
    eslestirmeler: list = field(default_factory=list)
    istihdam_orani: float = float("nan")
    is_bulma_ay: float = float("nan")
    kazanc_grubu: float = float("nan")

    def skor_hesapla(self):
        """Eşleşen kazanımların toplam kazanımlara oranı (%)."""
        if not self.eslestirmeler:
            raise ValueError(f"{self.program}: eşleştirme yok")
        return 100.0 * sum(e.eslesti for e in self.eslestirmeler) / len(self.eslestirmeler)

    @property
    def duzey(self):
        return duzey_belirle(self.skor_hesapla())


def duzey_belirle(skor):
    if not 0 <= skor <= 100:
        raise ValueError("Skor 0-100 aralığında olmalıdır")
    return "Yüksek" if skor >= YUKSEK_ESIGI else "Düşük"
