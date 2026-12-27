"""Komut satırı: python -m kazanim_gorev --veri data --cikti sonuc"""
import argparse
import sys

from .analiz import analiz_et, egitilmis_eslestirici, verileri_oku
from .modeller import VeriHatasi
from .rapor import Rapor


def main(argv=None):
    a = argparse.ArgumentParser(prog="kazanim_gorev", description="Kazanım-görev örtüşme analizi")
    a.add_argument("--veri", default="data", help="CSV dosyalarının bulunduğu klasör")
    a.add_argument("--cikti", default="sonuc", help="Çıktı klasörü")
    a.add_argument("--guven", type=float, default=0.95, help="Eşleşme güven düzeyi (0-1)")
    s = a.parse_args(argv)
    try:
        veriler = verileri_oku(s.veri)
        rapor = Rapor("Kullanım düzeyi", analiz_et(veriler, egitilmis_eslestirici(veriler, s.guven)))
        dosyalar = rapor.olustur(s.cikti)
    except (VeriHatasi, ValueError) as hata:
        print(f"HATA: {hata}", file=sys.stderr)
        return 2
    print(rapor.tablo[["program", "kazanim", "eslesen", "skor", "duzey"]].to_string(index=False))
    print("\nSpearman korelasyonları:")
    print(rapor.korelasyon.round(3).to_string(index=False))
    print("\nOluşan dosyalar:", ", ".join(d.name for d in dosyalar))
    return 0


if __name__ == "__main__":
    sys.exit(main())
