# Okullarda Öğrenilen Teorik Bilgilerin İş Hayatında Kullanılma Düzeyi

**Ders:** Yazılım Mühendisliği Temelleri — 2026 Güz
**Öğrenci** Mehmet Enes ÖZTÜRK

## Proje özeti
Bu projede okullarda öğrenilen teorik bilgilerin iş hayatında ne kadar kullanıldığı, **yüz yüze görüşme yapmadan sadece hazır veri setleriyle** incelenir. Kullanılacak veriler: anket verileri, üniversite akademik takvimleri, MEB kazanım listesi, görev ve sorumluluk analizleri, İK KPI setleri ve çalışanların üniversite bilgileri (anonimleştirilmiş)

## Hafta 6: Veri analizi örneği (temsili veri)
Etkinlik diyagramındaki **veri kontrolü → skor hesaplama → düzey belirleme** adımlarının küçük bir örneği `Hafta6_Ogrenci_Proje_Veri_Analizi_Dolu.ipynb` içindedir.

### Veri
- **Dosya:** `proje_verisi_temsili.csv` / `.json`
- **Kaynak:** Ekibin proje yapısını göstermek için hazırladığı **temsili** veri. Gerçek bir ölçüm veya araştırma sonucu değildir.
- **Lisans:** Eğitim amaçlı, serbestçe kullanılabilir.
- **İçerik:** 10 görev, 5 meslek alanı. `eslesen_kazanim` ve `toplam_kazanim` (adet), türetilen `kullanim_skoru` (%).
- **Düzey kuralı:** Skor %50 ve üzeri ise "Yüksek", altındaysa "Düşük".
- **Kişisel veri:** Yoktur.

### Sonuç özeti
- Toplam eşleşen kazanım: **56 adet**, ortalama kullanım skoru: **%53,67**
- 10 görevin **6'sı Yüksek, 4'ü Düşük** düzeydedir.
- En yüksek alan: Yazılım (%72,5), en düşük alan: İnsan Kaynakları (%35)
- Sınıf etkinliği: Sosyal medya yönetimi görevinin eşleşen kazanımı 2 → 6 yapıldığında toplam 60 adet, ortalama %57,67 oldu.
- Sınırlılık: 10 satırlık temsili veri, genelleme yapılamaz. Grafik neden-sonuç kanıtı değildir.

### Dosyalar
- `Hafta6_Ogrenci_Proje_Veri_Analizi_Dolu.ipynb` — çalışan analiz defteri
- `proje_verisi_temsili.csv`, `proje_verisi_temsili.json` — veri
- `sonuc/` — grafikler (`.png`) ve çıktı tabloları (`.csv`)
- `docs/diagrams/` — UML diyagramları (**kendi PNG ve `.puml` dosyalarınızı buraya koyun**)

### Çalıştırma
Notebook'u Google Colab'da açın, `proje_verisi_temsili.csv` ve `.json` dosyalarını Dosyalar panelinden yükleyin, hücreleri sırayla çalıştırın.
