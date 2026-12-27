"""Metin temizleme: küçük harf, durak sözcük ayıklama ve Porter kök bulma."""
import re
from functools import lru_cache

from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

# Ders tanıtımlarında geçen, konu bilgisi taşımayan sözcükler.
DERS_SOZCUKLERI = frozenset(
    "course courses introduction introductory topic topics student students semester "
    "lecture lectures prerequisite consent department content basic concepts fundamentals "
    "principles ii iii iv etc selected emphasis covered include includes including".split()
)
_KOK_BULUCU = PorterStemmer()


@lru_cache(maxsize=None)
def _kok(sozcuk):
    return _KOK_BULUCU.stem(sozcuk)


def koklere_ayir(metin):
    """Metni anlamlı İngilizce sözcük köklerinin listesine dönüştürür."""
    if not isinstance(metin, str):
        return []
    sozcukler = re.findall(r"[a-z]{2,}", metin.lower())
    return [_kok(s) for s in sozcukler
            if s not in ENGLISH_STOP_WORDS and s not in DERS_SOZCUKLERI]
