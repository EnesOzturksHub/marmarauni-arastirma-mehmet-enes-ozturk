# Okullarda Öğrenilen Teorik Bilgilerin İş Hayatında Kullanılma Düzeyi

Araştırma Yöntem ve Teknikleri dersi vize projesi.

Bu proje, eğitim kazanımlarının iş hayatındaki görevlerle ne ölçüde örtüştüğünü **yalnızca açık erişimli veriler, resmî istatistikler ve bilimsel yayınlar** üzerinden inceler. Katılımcılardan anket, yüz yüze veya çevrim içi görüşme gibi yöntemlerle doğrudan veri toplanmaz (ikincil veri analizi).

> **Durum:** Proje henüz tamamlanmamıştır. Bu depo, vize aşamasına kadar yapılan çalışmaları içerir.

## 1. Araştırma Sorusu

**Ana soru:** Eğitim programlarının kazanım içerikleri ile ilgili mesleklerin görev tanımları ne ölçüde örtüşmektedir ve bu örtüşme düzeyi mezunların resmî istihdam göstergeleriyle ilişkili midir?

**Alt sorular:**
1. Hangi bölümlerde kazanım-görev örtüşmesi yüksek, hangilerinde düşüktür?
2. Örtüşme skoru ile istihdam göstergeleri arasında anlamlı bir ilişki var mıdır?

## 2. Veri Kaynakları

| Veri | Kaynak | Kullanım amacı |
|------|--------|----------------|
| Eğitim kazanımları | MEB öğretim programları; üniversite ders içerikleri (açık ders bilgi paketleri) | Okulda öğretilen içerik |
| Meslek görev ve beceri tanımları | O*NET veri tabanı; ESCO sınıflaması | İş hayatındaki görevler |
| İstihdam göstergeleri | TÜİK yükseköğretim istihdam göstergeleri; YÖK Atlas | Mezun istihdamı ile karşılaştırma |
| Bilimsel yayınlar | Makaleler, OECD raporları | Kuramsal çerçeve |

**Erişim ve kullanım koşulları:** Her veri setinin kaynağı, lisansı ve indirme tarihi kayıt altına alınır. Yalnızca herkese açık veriler kullanılır. Kişisel veri içeren veri seti kullanılmaz.

## 3. Yöntem

- Veri temizleme ve betimsel istatistik
- Metin eşleştirme: TF-IDF ve kosinüs benzerliği
- Spearman sıra korelasyonu
- Sistem modellemesi: UML (Use Case, Activity, Class)
- Teknolojiler: Python (pandas, scikit-learn), Google Colab, GitHub, PlantUML

**Sınırlılıklar:** O*NET ve ESCO tanımları ağırlıklı olarak İngilizcedir, kazanım metinleri Türkçedir; eşleştirme için çeviri veya çok dilli bir yöntem gerekebilir. Metin benzerliği bilginin gerçekte kullanıldığını değil, içerik örtüşmesini ölçer. Sonuçlar bu nedenle bir "gösterge" olarak yorumlanır.

## 4. UML Diyagramları

### 4.1 Use Case Diagram (Kullanım Durumu Diyagramı)

![Use Case Diagram](docs/diagrams/01-use-case-diagram.png)

Araştırmacı açık veri setlerini içe aktarır, kazanım ve görevleri eşleştirir, kullanım düzeyini hesaplar, istihdam göstergeleriyle karşılaştırır ve rapor oluşturur. Danışman grafikleri görüntüler. Açık veri kaynakları (TÜİK, YÖK, MEB, ESCO, O*NET) dış aktör olarak gösterilmiştir.

### 4.2 Activity Diagram (Aktivite Diyagramı)

![Activity Diagram](docs/diagrams/02-activity-diagram.png)

Süreç: açık veriyi indirme, içe aktarma, kontrol, temizleme, kazanım-görev eşleştirme, skor hesaplama, istihdam göstergeleriyle karşılaştırma, grafik ve rapor. Veri hatalıysa içe aktarma adımına geri dönülür. Skor 50 ve üzerindeyse düzey "Yüksek", değilse "Düşük" olur (başlangıç varsayımı).

### 4.3 Class Diagram (Sınıf Diyagramı)

![Class Diagram](docs/diagrams/03-class-diagram.png)

Ana sınıflar: `Kullanici`, `VeriSeti` (kaynak ve lisans bilgisi tutar), `Kazanim`, `Gorev`, `Eslestirme`, `AnalizSonucu` ve `Rapor`.

## 5. Google Colab Çalışması

Not defteri: [`notebooks/ODEV4.ipynb`](notebooks/ODEV4.ipynb)

Colab bağlantısı: [BURAYA COLAB LİNKİNİ YAZIN]

[BURAYA NOT DEFTERİNDE GERÇEKTEN YAPTIĞINIZ İŞLEMİ 1-2 CÜMLEYLE YAZIN. Örnek: Açık bir veri seti pandas ile okunmuş, veri yapısı incelenmiş ve eksik değerler sayılmıştır.]

## 6. Vize Raporu

[`Vize_Proje_Raporu.docx`](Vize_Proje_Raporu.docx) dosyası; proje konusunu, amacı, yöntemleri, literatür taramasını, UML diyagramlarını ve bugüne kadar yapılan çalışmaları içerir.

## 7. Sonraki Adımlar

- [ ] Açık veri setlerinin indirilmesi ve lisanslarının kaydedilmesi
- [ ] Veri temizleme kodunun yazılması
- [ ] Kazanım-görev eşleştirmesinin kodlanması
- [ ] Kullanım düzeyi skorunun hesaplanması
- [ ] İstihdam göstergeleriyle korelasyon analizi
- [ ] Grafik ve raporlama

## Dosya Yapısı

```
.
├── README.md
├── Vize_Proje_Raporu.docx
├── notebooks/
│   └── ODEV4.ipynb
└── docs/
    └── diagrams/
        ├── 01-use-case-diagram.png
        ├── 02-activity-diagram.png
        └── 03-class-diagram.png
```
