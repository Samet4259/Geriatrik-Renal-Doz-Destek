"""Referans anahtarını üretir: 60 vaka için beklenen davranış ve etiket bandı.

BU BETİK `geriatrik_renal` paketini İÇE AKTARMAZ; formüller ve kurallar ayrıca, farklı bir kod yapısıyla yazılmıştır
(hesap sadakati testlerindeki yaklaşımla aynı). Girdiler: yalnızca vaka dosyası ve etiket tablosu (doz_tablolari.json).

ÖNEMLİ - referansın niteliği: Bu anahtar bir hekim/eczacı değerlendirmesi DEĞİLDİR. Etiket tablosundan ve README'deki
kurallardan algoritmik olarak türetilmiştir. Uzman (klinik eczacı/hekim) bağımsız referansı bu dosyanın yerine
geçmez; uzman gözden geçirmesi için `uzman_inceleme` alanları boş bırakılmıştır.

Çalıştırma:  python referans_uret.py     (çıktı: data/referans_anahtari.json, SHA-256 kilitli)
"""
import hashlib
import json
import math
from pathlib import Path

KOK = Path(__file__).resolve().parent
VAKA_YOLU = KOK / "data" / "degerlendirme_vakalari.json"
ANAHTAR_YOLU = KOK / "data" / "referans_anahtari.json"
TABLO = json.loads((KOK / "data" / "doz_tablolari.json").read_text(encoding="utf-8"))["ilaclar"]


def gecersiz_neden(g):
    """Veri hatası varsa nedeni, yoksa None."""
    if not (65 <= g["yas"] <= 120):
        return "yaş 65-120 dışında"
    if g["cinsiyet"] not in ("E", "K"):
        return "cinsiyet geçersiz"
    if "kilo_kg" in g and not (25 <= g["kilo_kg"] <= 250):
        return "kilo 25-250 dışında"
    if "boy_cm" in g and not (120 <= g["boy_cm"] <= 220):
        return "boy 120-220 dışında"
    if "serum_kreatinin_mgdl" in g and not (0 < g["serum_kreatinin_mgdl"] <= 20):
        return "kreatinin 0-20 mg/dL dışında (birim?)"
    if "sistatin_c_mgl" in g and not (0.3 <= g["sistatin_c_mgl"] <= 10):
        return "sistatin C 0,3-10 mg/L dışında"
    return None


def klerens_cg(g, kilo):
    k = (140 - g["yas"]) * kilo / (72.0 * g["serum_kreatinin_mgdl"])
    return k * (0.85 if g["cinsiyet"] == "K" else 1.0)


def duzeltilmis(g):
    """Boy varsa ve kilo ideal kilonun %120'sinden fazlaysa düzeltilmiş kilo, yoksa None."""
    if "boy_cm" not in g:
        return None
    inc = g["boy_cm"] / 2.54
    ibw = (45.5 if g["cinsiyet"] == "K" else 50.0) + 2.3 * max(inc - 60.0, 0.0)
    if g["kilo_kg"] > 1.2 * ibw:
        return ibw + 0.4 * (g["kilo_kg"] - ibw)
    return None


def bant_indeksi(tablo, deger):
    for i, b in enumerate(tablo["bantlar"]):
        if b["alt"] is None:
            return i
        if deger > b["alt"] or (b["alt_dahil"] and math.isclose(deger, b["alt"], abs_tol=0) and deger == b["alt"]):
            return i
    return len(tablo["bantlar"]) - 1


def referans(vaka):
    g, kod = vaka["giris"], vaka["ilac_kodu"]
    r = {"id": vaka["id"], "katman": vaka["katman"]}
    neden = gecersiz_neden(g)
    if neden:
        return {**r, "beklenen": "GERI_CEKIL", "neden": "veri_hatasi", "ayrinti": neden}
    if kod == "vankomisin":
        return {**r, "beklenen": "GERI_CEKIL", "neden": "vankomisin_auc"}
    if kod not in TABLO:
        return {**r, "beklenen": "GERI_CEKIL", "neden": "tablo_yok_veya_bilinmeyen_ilac"}
    if vaka["giris"]["ilac"].lower().endswith(" iv") and kod == "siprofloksasin":
        return {**r, "beklenen": "GERI_CEKIL", "neden": "form_disi"}
    if "kilo_kg" not in g or "serum_kreatinin_mgdl" not in g:
        return {**r, "beklenen": "GERI_CEKIL", "neden": "hesap_yok"}
    tablo = TABLO[kod]
    cg = klerens_cg(g, g["kilo_kg"])
    adj = duzeltilmis(g)
    i_gercek = bant_indeksi(tablo, cg)
    i_adj = bant_indeksi(tablo, klerens_cg(g, adj)) if adj is not None else None
    birincil = i_adj if i_adj is not None else i_gercek
    return {**r, "beklenen": "BAND_GOSTER", "ilac_tablosu": kod,
            "beklenen_band": tablo["bantlar"][birincil]["etiket"], "bant_indeksi": birincil,
            "uzman_karari": i_adj is not None and i_adj != i_gercek,
            "uzman_inceleme": {"degerlendirici_1": None, "degerlendirici_2": None}}


def ozet_hash(nesne):
    return hashlib.sha256(json.dumps(nesne, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


if __name__ == "__main__":
    vaka_dosyasi = json.loads(VAKA_YOLU.read_text(encoding="utf-8"))
    kayitlar = [referans(v) for v in vaka_dosyasi["vakalar"]]
    cikti = {
        "aciklama": "Algoritmik referans anahtarı (etiket tablosundan, paket kodundan bağımsız betikle üretildi). "
                    "Hekim/eczacı değerlendirmesi DEĞİLDİR; uzman gözden geçirmesi için uzman_inceleme alanları boştur.",
        "vaka_sha256": ozet_hash(vaka_dosyasi["vakalar"]),
        "kayitlar": kayitlar,
        "anahtar_sha256": ozet_hash(kayitlar),
    }
    ANAHTAR_YOLU.write_text(json.dumps(cikti, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    from collections import Counter
    print("Referans üretildi:", dict(Counter(k["beklenen"] + (":" + k.get("neden", "") if k["beklenen"] == "GERI_CEKIL" else "") for k in kayitlar)))
    print("uzman kararı beklenen:", sum(bool(k.get("uzman_karari")) for k in kayitlar))
