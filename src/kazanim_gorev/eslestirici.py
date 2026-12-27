"""TF-IDF ve kosinüs benzerliği ile kazanım-görev eşleştirme."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .metin import koklere_ayir
from .modeller import Eslestirme


def sans_esigi(havuz, hedef_sayisi, guven):
    """Rastgele seçilen `hedef_sayisi` görevin en yüksek benzerliğinin `guven` yüzdeliği.

    n bağımsız çekilişin en büyüğü için P(max <= x) = F(x)^n olduğundan eşik,
    havuz dağılımının guven^(1/n) yüzdeliğidir. Böylece çok görevli mesleklerin
    sırf görev sayısı nedeniyle yüksek skor alması önlenir.
    """
    if not 0 < guven < 1:
        raise ValueError("Güven düzeyi 0 ile 1 arasında olmalıdır")
    if hedef_sayisi < 1:
        raise ValueError("En az bir hedef görev gereklidir")
    return float(np.quantile(havuz, guven ** (1.0 / hedef_sayisi)))


class MetinEslestirici:
    def __init__(self, guven=0.95):
        if not 0 < guven < 1:
            raise ValueError("Güven düzeyi 0 ile 1 arasında olmalıdır")
        self.guven = guven

    def egit(self, kazanimlar, gorevler):
        """Ortak sözlüğü kurar ve tüm kazanım-görev benzerliklerini hesaplar."""
        self.kazanimlar, self.gorevler = list(kazanimlar), list(gorevler)
        if not self.kazanimlar or not self.gorevler:
            raise ValueError("Kazanım ve görev listeleri boş olamaz")
        vek = TfidfVectorizer(analyzer=lambda kokler: kokler, sublinear_tf=True)
        g_kok = [koklere_ayir(g.tanim) for g in self.gorevler]
        matris = vek.fit_transform([list(k.kokler) for k in self.kazanimlar] + g_kok)
        n = len(self.kazanimlar)
        self.benzerlik = (matris[:n] @ matris[n:].T).toarray()
        self._soc = np.array([g.soc for g in self.gorevler])
        return self

    def eslestir(self, kazanim_sirasi, hedef_soclar):
        """Kazanımı hedef mesleklerin en benzer göreviyle eşleştirir."""
        hedef = np.isin(self._soc, list(hedef_soclar))
        if not hedef.any():
            raise ValueError("Hedef meslekler için görev bulunamadı")
        satir = self.benzerlik[kazanim_sirasi]
        en_iyi = np.flatnonzero(hedef)[np.argmax(satir[hedef])]
        esik = sans_esigi(satir[~hedef], int(hedef.sum()), self.guven)
        return Eslestirme(self.kazanimlar[kazanim_sirasi], self.gorevler[en_iyi],
                          float(satir[en_iyi]), esik)
