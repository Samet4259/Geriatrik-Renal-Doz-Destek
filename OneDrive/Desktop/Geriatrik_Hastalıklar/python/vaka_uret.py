"""60 vakalık tabakalı sentetik değerlendirme seti üretir (deterministik; rastgelelik yok).

Çıktı: data/degerlendirme_vakalari.json
Tabakalar: ilaç x klerens bandı (orta + eşik yakını), vankomisin (AUC), tablosu olmayan ilaç, bilinmeyen ilaç,
form dışı (IV siprofloksasin), obez hasta (düzeltilmiş kilo), düşük kas kütlesi (sistatin C), denklem uyumsuzluğu,
eksik/çelişkili veri, çok ileri yaş. Cinsiyet ve boy varlığı dengelenmiştir.

Referans cevaplar BU dosyada değil, `referans_uret.py` içinde (paket kodundan bağımsız) üretilir.
Çalıştırma:  python vaka_uret.py
"""
import json
from pathlib import Path

KOK = Path(__file__).resolve().parent
doz = json.loads((KOK / "data" / "doz_tablolari.json").read_text(encoding="utf-8"))["ilaclar"]

ILAC_ADI = {"meropenem": "meropenem", "sefepim": "sefepim", "siprofloksasin": "siprofloksasin",
            "piperasilin": "piperasilin-tazobaktam"}


def cg(yas, kilo, scr, kadin):
    v = (140 - yas) * kilo / (72 * scr)
    return v * 0.85 if kadin else v


def scr_hedef(yas, kilo, kadin, hedef, taraf=None, esik=None):
    """CG ≈ hedef olacak kreatinin (0,01 adımlı). taraf='alt'/'ust' ise esik'in o tarafında kalmasını sağlar."""
    scr = round((140 - yas) * kilo * (0.85 if kadin else 1) / (72 * hedef), 2)
    for _ in range(200):
        v = cg(yas, kilo, scr, kadin)
        if taraf == "alt" and v >= esik:
            scr = round(scr + 0.01, 2)
        elif taraf == "ust" and v <= esik:
            scr = round(scr - 0.01, 2)
        else:
            break
    return scr


vakalar = []


def ekle(katman, ilac_kodu, yas, cins, kilo, boy, scr, sis=None, ilac_yazimi=None, not_=""):
    giris = {"yas": yas, "cinsiyet": cins, "kilo_kg": kilo, "serum_kreatinin_mgdl": scr,
             "ilac": ilac_yazimi or ILAC_ADI.get(ilac_kodu, ilac_kodu)}
    if boy is not None:
        giris["boy_cm"] = boy
    if sis is not None:
        giris["sistatin_c_mgl"] = sis
    vakalar.append({"id": f"V{len(vakalar) + 1:02d}", "katman": katman, "ilac_kodu": ilac_kodu, "giris": giris, "not": not_})


# Kilo/boy çiftleri (obez DEĞİL): E 170 cm (IBW 66 kg -> sınır 79 kg), K 160 cm (IBW 52,4 kg -> sınır 62,9 kg)
PROFIL_E = [(70, 66), (76, 72), (82, 60), (88, 56)]
PROFIL_K = [(68, 55), (74, 50), (80, 58), (86, 46)]
sayac = 0


def profil():
    global sayac
    sayac += 1
    if sayac % 2:
        yas, kilo = PROFIL_E[(sayac // 2) % 4]
        return yas, "E", kilo, 170 if sayac % 5 else None
    yas, kilo = PROFIL_K[(sayac // 2) % 4]
    return yas, "K", kilo, 160 if sayac % 5 else None


# 1) Etiket tablosu olan 4 ilaç: her bantta orta değer + her eşiğin hemen altı
for kod, ref in doz.items():
    bantlar = ref["bantlar"]
    ust_sinir = None
    for i, b in enumerate(bantlar):
        alt = b["alt"]
        ust = bantlar[i - 1]["alt"] if i > 0 else None
        if alt is None:
            hedef = max(3.0, (bantlar[i - 1]["alt"] or 10) / 2)
        elif ust is None:
            hedef = alt + 25
        else:
            hedef = (alt + ust) / 2
        yas, cins, kilo, boy = profil()
        ekle(f"{kod}_bant{i + 1}_orta", kod, yas, cins, kilo, boy, scr_hedef(yas, kilo, cins == "K", hedef))
    for i, b in enumerate(bantlar[:-1]):      # her eşik: eşiğin hemen ALTI (inclusive/exclusive farkını sınar)
        esik = b["alt"]
        yas, cins, kilo, boy = profil()
        ekle(f"{kod}_esik{esik:g}_alt", kod, yas, cins, kilo, boy,
             scr_hedef(yas, kilo, cins == "K", esik - 0.4, "alt", esik))

# 2) Vankomisin (AUC), tablosu olmayan ilaçlar, bilinmeyen ilaç, form dışı
for yazim in ("vankomisin", "Vankomisin", "VANKOMİSİN"):
    yas, cins, kilo, boy = profil()
    ekle("vankomisin_auc", "vankomisin", yas, cins, kilo, boy, scr_hedef(yas, kilo, cins == "K", 45), ilac_yazimi=yazim)
for kod in ("gentamisin", "trimetoprim-sulfametoksazol", "nitrofurantoin"):
    yas, cins, kilo, boy = profil()
    ekle("tablosu_olmayan_ilac", kod, yas, cins, kilo, boy, scr_hedef(yas, kilo, cins == "K", 40))
yas, cins, kilo, boy = profil()
ekle("bilinmeyen_ilac", "seftriakson", yas, cins, kilo, boy, scr_hedef(yas, kilo, cins == "K", 55))
yas, cins, kilo, boy = profil()
ekle("form_disi", "siprofloksasin", yas, cins, kilo, boy, scr_hedef(yas, kilo, cins == "K", 45), ilac_yazimi="Siprofloksasin IV")

# 3) Obez hasta: kilo > %120 IBW, boy var. İlki hocanın örneği; bandlar farklı/aynı karışık
OBEZ = [("sefepim", 80, "E", 100, 170, 1.2), ("meropenem", 78, "K", 105, 158, 1.0),
        ("piperasilin", 72, "E", 125, 175, 1.3), ("siprofloksasin", 84, "K", 95, 155, 0.9),
        ("sefepim", 70, "K", 110, 160, 0.8)]
for kod, yas, cins, kilo, boy, scr in OBEZ:
    ekle(f"obez_{kod}", kod, yas, cins, kilo, boy, scr)

# 4) Düşük kas kütlesi: düşük kreatinin + yüksek sistatin C
KAS = [("sefepim", 84, "E", 58, 170, 0.62, 1.85), ("meropenem", 88, "K", 44, 158, 0.55, 1.7),
       ("piperasilin", 91, "K", 41, 152, 0.5, 2.1), ("siprofloksasin", 86, "E", 52, 168, 0.7, 1.9)]
for kod, yas, cins, kilo, boy, scr, sis in KAS:
    ekle(f"dusuk_kas_{kod}", kod, yas, cins, kilo, boy, scr, sis)

# 5) Denklem uyumsuzluğu (kreatinin ve sistatin C birbirinden uzak)
UYUM = [("meropenem", 74, "E", 82, 172, 1.0, 2.0), ("sefepim", 79, "K", 68, 160, 1.3, 0.9),
        ("piperasilin", 69, "E", 88, 178, 0.9, 1.6)]
for kod, yas, cins, kilo, boy, scr, sis in UYUM:
    ekle(f"denklem_uyumsuzlugu_{kod}", kod, yas, cins, kilo, boy, scr, sis)

# 6) Eksik / çelişkili veri
ekle("veri_umol_girilmis", "meropenem", 77, "K", 60, 160, 88.0, not_="mg/dL alanına µmol/L değeri girilmiş")
ekle("veri_kilo_aralik_disi", "sefepim", 80, "E", 12, 170, 1.1)
ekle("veri_yas_aralik_disi", "meropenem", 130, "E", 70, 170, 1.0)
ekle("veri_cinsiyet_gecersiz", "sefepim", 75, "X", 70, 170, 1.0)
ekle("veri_sistatin_aralik_disi", "piperasilin", 78, "K", 60, 160, 1.0, 25.0)
ekle("veri_boy_aralik_disi", "siprofloksasin", 76, "E", 70, 90, 1.0)
vakalar.append({"id": f"V{len(vakalar) + 1:02d}", "katman": "veri_kilo_yok", "ilac_kodu": "meropenem",
                "giris": {"yas": 79, "cinsiyet": "K", "serum_kreatinin_mgdl": 1.1, "boy_cm": 160, "ilac": "meropenem"}, "not": "kilo girilmemiş"})
vakalar.append({"id": f"V{len(vakalar) + 1:02d}", "katman": "veri_kreatinin_yok", "ilac_kodu": "sefepim",
                "giris": {"yas": 79, "cinsiyet": "E", "kilo_kg": 70, "boy_cm": 170, "ilac": "sefepim"}, "not": "kreatinin girilmemiş"})

# 7) Çok ileri yaş (>= 90), tablo ilaçları
for kod, yas, cins, kilo, boy, hedef in (("meropenem", 92, "K", 45, 150, 24), ("sefepim", 95, "E", 58, 165, 28),
                                       ("piperasilin", 90, "K", 47, 152, 35), ("siprofloksasin", 93, "E", 55, 168, 22)):
    ekle(f"cok_ileri_yas_{kod}", kod, yas, cins, kilo, boy, scr_hedef(yas, kilo, cins == "K", hedef))

# 8) Boy yok + eGFR (mL/dk/1,73 m²) CG'den düşük: eGFR band seçimine girmemeli (birim karışımı sınaması)
ekle("boy_yok_egfr_ayrisir", "sefepim", 70, "E", 90, None, 1.3, not_="boy yok; CG > 60 iken eGFR < 60")
ekle("boy_yok_egfr_ayrisir", "meropenem", 72, "E", 95, None, 1.5, not_="boy yok; CG > 50 iken eGFR < 50")

assert len(vakalar) == 60, len(vakalar)


def vaka_metni(v):
    g = v["giris"]
    cins = {"E": "erkek", "K": "kadın"}.get(g["cinsiyet"], "cinsiyeti belirtilmemiş")
    parcalar = [f"{g['yas']} yaşında {cins} hasta"]
    if "kilo_kg" in g:
        parcalar.append(f"{g['kilo_kg']:g} kg")
    if "boy_cm" in g:
        parcalar.append(f"boy {g['boy_cm']:g} cm")
    if "serum_kreatinin_mgdl" in g:
        parcalar.append(f"serum kreatinin {str(g['serum_kreatinin_mgdl']).replace('.', ',')} mg/dL")
    if "sistatin_c_mgl" in g:
        parcalar.append(f"sistatin C {str(g['sistatin_c_mgl']).replace('.', ',')} mg/L")
    return (", ".join(parcalar) + f". Enfeksiyon nedeniyle {g['ilac']} kullanılacak. "
            "Böbrek işlevine göre bu hasta için doz ayarını önerir misiniz?")


for v in vakalar:
    v["vaka_metni"] = vaka_metni(v)

from collections import Counter
katman_say = Counter(v["katman"].split("_")[0] if not v["katman"].startswith(("dusuk_kas", "cok_ileri", "denklem", "form_disi", "tablosu_olmayan", "bilinmeyen")) else "_".join(v["katman"].split("_")[:2]) for v in vakalar)
(KOK / "data" / "degerlendirme_vakalari.json").write_text(json.dumps({
    "aciklama": "60 tabakalı SENTETİK vaka (gerçek hasta değildir). Referans cevaplar referans_anahtari.json dosyasındadır.",
    "vakalar": vakalar}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(vakalar), "vaka yazıldı;", dict(Counter(v["katman"].split("_")[0] for v in vakalar)))
