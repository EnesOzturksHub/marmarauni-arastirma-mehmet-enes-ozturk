# Okullarda Öğrenilen Teorik Bilgilerin İş Hayatında Kullanılma Düzeyi

Araştırma Yöntem ve Teknikleri dersi final projesi. Üniversite ders içerikleri ile meslek görevlerinin ne ölçüde örtüştüğünü **yalnızca açık verilerle** ölçer ve sonucu resmî istihdam göstergeleriyle karşılaştırır. Anket veya görüşme yapılmamıştır.

**Google Colab:** [Final_Analiz.ipynb](https://colab.research.google.com/github/EnesOzturksHub/marmarauni-arastirma-mehmet-enes-ozturk/blob/main/notebooks/Final_Analiz.ipynb)

## Sonuç özeti

- 32 lisans programı, 655 ders, 18.838 meslek görevi incelendi.
- Ortalama kullanım düzeyi skoru **%48,8**; aynı dersler ilgisiz mesleklerle eşleştirildiğinde **%8,7**.
- Skor ile istihdam oranı (ρ = −0,01), iş bulma süresi (ρ = 0,07) ve kazanç grubu (ρ = −0,06) arasında **anlamlı ilişki bulunmadı**.
- Skor, hedef mesleklerin görev sayısından etkilenir (ρ = −0,59); bölüm sıralaması temkinli okunmalıdır.

![Bölüm skorları](sonuc/skorlar.png)
![İstihdam göstergeleriyle ilişki](sonuc/sacilim.png)

## Kurulum ve çalıştırma

Python 3.10 veya üzeri gerekir.

```bash
git clone https://github.com/EnesOzturksHub/marmarauni-arastirma-mehmet-enes-ozturk.git
cd marmarauni-arastirma-mehmet-enes-ozturk
pip install -r requirements.txt
pip install -e .
python -m kazanim_gorev --veri data --cikti sonuc
```

| Seçenek | Anlamı | Varsayılan |
|---|---|---|
| `--veri` | CSV dosyalarının klasörü | `data` |
| `--cikti` | Tablo ve grafiklerin yazılacağı klasör | `sonuc` |
| `--guven` | Eşleşme güven düzeyi (0-1) | `0.95` |

Sağlamlık kontrolleri: `python araclar/saglamlik.py`

**Colab:** `notebooks/Final_Analiz.ipynb` dosyasını Colab'da açın, *Tümünü çalıştır* deyin.

### Örnek çıktı

![Komut satırı çıktısı](docs/ekran_cli.png)

## Testler

```bash
python -m pytest -v --cov=kazanim_gorev --cov-branch
python -m pytest -m kara_kutu      # yalnızca bir grup: birim, entegrasyon, sistem, kara_kutu
```

38 test (18 birim, 6 entegrasyon, 12 kara kutu, 2 sistem) geçmektedir; kod kapsamı %99'dur.

![PyTest çıktısı](docs/ekran_pytest.png)

## Yöntem

1. Ders ve görev metinleri köklerine ayrılır, TF-IDF ile ağırlıklandırılır.
2. Her ders, bölümün hedef mesleklerindeki en benzer görevle eşleştirilir (kosinüs benzerliği).
3. Benzerlik, aynı sayıda rastgele görevden beklenen en yüksek benzerliğin %95'lik sınırını aşarsa ders *eşleşti* sayılır.
4. Skor = eşleşen ders / toplam ders × 100. 50 ve üzeri *Yüksek*, altı *Düşük*.
5. Skor, Spearman korelasyonu ile istihdam göstergeleriyle karşılaştırılır.

## Veri kaynakları (erişim: 27.12.2026)

| Dosya | Kaynak | Kullanım koşulu |
|---|---|---|
| `kazanimlar.csv` | [ODTÜ Akademik Katalog](https://catalog.metu.edu.tr/) | Hakları saklı; metin değil, sıralanmış kök listesi paylaşılır |
| `gorevler.csv` | [O\*NET 31.1](https://www.onetcenter.org/database.html) | CC BY 4.0 |
| `program_meslek.csv` | [NCES CIP 2020-SOC 2018](https://nces.ed.gov/ipeds/cipcode/) | Kamu malı |
| `istihdam.csv` | TÜİK Yükseköğretim İstihdam Göstergeleri 2025, [yeniden yayım](https://hangibolum.org/istihdam) | Kaynak gösterilerek |

This project includes information from the O\*NET 31.1 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under the CC BY 4.0 license. The information has been modified. USDOL/ETA has not approved, endorsed, or tested these modifications.

## UML diyagramları

Kaynak (`.puml`) dosyaları `docs/diagrams` klasöründedir.

![Kullanım durumu](docs/diagrams/01-use-case-diagram.png)
![Etkinlik](docs/diagrams/02-activity-diagram.png)
![Sınıf](docs/diagrams/03-class-diagram.png)

## Dosya yapısı

```
src/kazanim_gorev/   metin, modeller, eslestirici, analiz, rapor modülleri
tests/               PyTest testleri
data/                İşlenmiş veri setleri
notebooks/           Google Colab not defteri
araclar/             Veri hazırlama ve sağlamlık betikleri
sonuc/               Örnek çıktılar
docs/                UML diyagramları ve ekran görüntüleri
```

## Kullanılan kütüphaneler

pandas, NumPy, scikit-learn, SciPy, Matplotlib, NLTK, pytest, pytest-cov
