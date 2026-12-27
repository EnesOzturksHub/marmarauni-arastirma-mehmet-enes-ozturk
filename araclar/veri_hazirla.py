"""Ham kaynaklardan data/ klasöründeki dört CSV dosyasını üretir.

Bu betik yalnızca veriyi yenilemek isteyenler içindir; analiz için gerekli değildir.
Kullanım: python araclar/veri_hazirla.py HAM_KLASOR
HAM_KLASOR içeriği: metu/c<kod>.html, metu/p<program>.html (ODTÜ katalog sayfaları),
onet/task.csv (O*NET 31.1 task_statements.csv), cip/x.xlsx (NCES CIP-SOC),
web/hb.html (TÜİK bölüm tablosunun yeniden yayımı).

ODTÜ ders metinlerinin hakları saklı olduğundan metnin kendisi değil, alfabetik
sıralanmış kök listesi ve kaynak bağlantısı kaydedilir.
"""
import html
import re
import sys
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))
from kazanim_gorev.metin import koklere_ayir  # noqa: E402

# ODTÜ program kodu -> (TÜİK bölüm adı, CIP 2020 kodları)
PROGRAMLAR = {
    120: ("Mimarlık", ["04.0201"]),
    121: ("Şehir ve bölge planlama", ["04.0301"]),
    125: ("Endüstriyel tasarım", ["50.0404"]),
    230: ("Fizik", ["40.0801"]),
    232: ("Sosyoloji", ["45.1101"]),
    233: ("Psikoloji", ["42.0101"]),
    234: ("Kimya", ["40.0501"]),
    236: ("Matematik", ["27.0101"]),
    238: ("Biyoloji", ["26.0101"]),
    240: ("Tarih", ["54.0101"]),
    241: ("Felsefe", ["38.0101"]),
    246: ("İstatistik", ["27.0501"]),
    310: ("Siyaset bilimi ve kamu yönetimi", ["45.1001", "44.0401"]),
    311: ("İktisat", ["45.0601"]),
    312: ("İşletme", ["52.0201"]),
    314: ("Uluslararası ilişkiler", ["45.0901"]),
    411: ("Okul öncesi öğretmenliği", ["13.1210"]),
    430: ("Bilgisayar ve öğretim teknolojileri öğretmenliği", ["13.0501", "13.1321"]),
    450: ("İngilizce öğretmenliği", ["13.1401"]),
    453: ("Beden eğitimi ve spor öğretmenliği", ["13.1314"]),
    560: ("Çevre mühendisliği", ["14.1401"]),
    562: ("İnşaat mühendisliği", ["14.0801"]),
    563: ("Kimya mühendisliği", ["14.0701"]),
    564: ("Jeoloji mühendisliği", ["14.3901"]),
    565: ("Maden mühendisliği", ["14.2101"]),
    566: ("Petrol ve doğalgaz mühendisliği", ["14.2501"]),
    567: ("Elektrik-elektronik mühendisliği", ["14.1001"]),
    568: ("Endüstri mühendisliği", ["14.3501"]),
    569: ("Makine mühendisliği", ["14.1901"]),
    570: ("Metalurji ve malzeme mühendisliği", ["14.2001", "14.1801"]),
    571: ("Bilgisayar mühendisliği", ["14.0901"]),
    572: ("Havacılık ve uzay mühendisliği", ["14.0201"]),
    573: ("Gıda mühendisliği", ["01.1001", "01.1002"]),
}
YONETIM_AILELERI = ("44.", "52.")  # yönetici meslekleri yalnızca bu alanlarda hedeftir


def meslek_uygun(soc, ad, cipler):
    if soc.startswith("25-1") or "All Other" in ad:  # öğretim üyeliği ve artık sınıflar
        return False
    if soc.startswith("11-"):
        return any(c.startswith(YONETIM_AILELERI) for c in cipler)
    return True


def dersler(ham):
    satirlar = []
    for yol in sorted((ham / "metu").glob("c*.html")):
        t = yol.read_text("utf-8")
        t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
        x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
        m = re.search(r"Courses ([A-Z]+\s?\d+[A-Z]?) (.*?) Course Code: (\d+)", x)
        if not m:
            print("ayrıştırılamadı:", yol.name)
            continue
        i = re.search(r"Course Content (.*?)(?:Course Learning Outcomes|Program Outcomes|"
                      r"Design: CC-IG|$)", x)
        prog = int(m[3][:3])
        satirlar.append({
            "ders_kodu": m[1], "ders_adi": m[2].strip(), "program_kodu": prog,
            "program": PROGRAMLAR[prog][0],
            "kokler": " ".join(sorted(koklere_ayir(m[2] + " " + (i[1] if i else "")))),
            "kaynak": f"https://catalog.metu.edu.tr/course.php?prog={prog}&course_code={m[3]}",
        })
    return pd.DataFrame(satirlar)


def main(ham):
    ham, veri = Path(ham), KOK / "data"
    kazanim = dersler(ham)
    kazanim.to_csv(veri / "kazanimlar.csv", index=False, encoding="utf-8")

    onet = pd.read_csv(ham / "onet/task.csv", dtype=str)
    gorev = pd.DataFrame({"gorev_id": onet["Task ID"], "soc": onet["O*NET-SOC Code"].str[:7],
                          "meslek": onet["Title"], "tanim": onet["Task"]})
    gorev.to_csv(veri / "gorevler.csv", index=False, encoding="utf-8")

    cs = pd.read_excel(ham / "cip/x.xlsx", sheet_name="CIP-SOC", dtype=str)
    cs.columns = ["cip", "cip_ad", "soc", "soc_ad"]
    cs["cip"] = cs["cip"].str.extract(r"(\d\d\.\d{4})")[0]
    var = set(gorev["soc"])
    harita = [{"program": ad, "cip": r.cip, "soc": r.soc, "soc_adi": r.soc_ad}
              for ad, cipler in PROGRAMLAR.values()
              for r in cs[cs["cip"].isin(cipler)].itertuples()
              if meslek_uygun(r.soc, r.soc_ad, cipler) and r.soc in var]
    (pd.DataFrame(harita).drop_duplicates(["program", "soc"])
     .to_csv(veri / "program_meslek.csv", index=False, encoding="utf-8"))

    t, satir = (ham / "web/hb.html").read_text("utf-8"), []
    for m in re.finditer(r'(?s)<tr data-ara="([^"]+)">(.*?)</tr>', t):
        v = re.findall(r'data-v="([^"]*)"', m[2])
        yil = re.search(r"\((20\d\d)\)", m[2])
        satir.append({"program": html.unescape(m[1]), "istihdam_orani": float(v[0]),
                      "is_bulma_ay": float(v[1]), "kazanc_grubu": int(float(v[2])) + 1,
                      "yil": int(yil[1]) if yil else 2025})
    ist = pd.DataFrame(satir)
    ist = ist[ist["program"].isin([p[0] for p in PROGRAMLAR.values()])]
    ist.to_csv(veri / "istihdam.csv", index=False, encoding="utf-8")
    print(len(kazanim), "ders;", len(gorev), "görev;", len(ist), "bölüm")


if __name__ == "__main__":
    main(sys.argv[1])
