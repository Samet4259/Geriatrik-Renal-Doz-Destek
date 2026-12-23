"""Etiket referans doz bandı seçimi (Python tarafı).

Doz tabloları `data/doz_tablolari.json` dosyasındadır; web sitesi (core.js) AYNI dosyadan üretilen
`data_web.js` içeriğini kullanır. Bant seçim kuralları iki tarafta aynıdır ve ortak vektörlerle sınanır.
Bu modül reçete üretmez; yalnızca etiket satırını seçer.

Kurallar:
- Bant, Cockcroft-Gault klerensine (mL/dk) göre seçilir. Aralar muhafazakâr olarak ALT banda gider.
- Kilo ideal kilonun %120'sini aşıyorsa (boy gerekir) birincil bant DÜZELTİLMİŞ kiloyla seçilir; gerçek kiloyla
  seçilen bant farklıysa sonuç "uzman kararı gerekir" olarak işaretlenir ve iki bant da gösterilir.
- Düşük bant karşılaştırması yalnızca mL/dk cinsinden değerlerle yapılır: CG (gerçek/düzeltilmiş) ve — yalnızca
  boy biliniyorsa, BSA ile çevrilmiş — eGFR değerleri. Boy yoksa eGFR (mL/dk/1,73 m²) bant karşılaştırmasına girmez.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from . import renal
from .models import Hasta

VERI_DIZINI = Path(__file__).resolve().parent.parent / "data"
_TR = str.maketrans({"İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g",
                     "Ü": "u", "ü": "u", "Ö": "o", "ö": "o", "Ç": "c", "ç": "c"})


def ad_normalle(s: str) -> str:
    return (s or "").translate(_TR).lower().strip()


def tablolari_yukle(yol: Optional[Path] = None) -> dict:
    veri = json.loads(Path(yol or VERI_DIZINI / "doz_tablolari.json").read_text(encoding="utf-8"))
    return veri["ilaclar"]


def bant_sec(ref: dict, klerens: float) -> dict:
    """Etiket bandını seçer: ilk eşleşen bant (tablo büyükten küçüğe sıralıdır)."""
    for b in ref["bantlar"]:
        alt = b["alt"]
        if alt is None or (klerens >= alt if b["alt_dahil"] else klerens > alt):
            return b
    return ref["bantlar"][-1]


def ilac_bul(ilac_adi: str, tablolar: dict):
    """(durum, anahtar) döner. durum: TABLO | FORM_DISI | BELIRSIZ | YOK"""
    n = ad_normalle(ilac_adi)
    eslesen = [k for k, r in tablolar.items() if any(a in n for a in r["takma_adlar"])]
    if len(eslesen) > 1:
        return "BELIRSIZ", eslesen
    if not eslesen:
        return "YOK", None
    ref = tablolar[eslesen[0]]
    kelimeler = set(re.findall(r"[a-z0-9]+", n))
    if any((a in kelimeler) or (a in n if "." in a else False) for a in ref.get("form_disi_anahtarlar", [])):
        return "FORM_DISI", eslesen[0]
    return "TABLO", eslesen[0]


def doz_referansi(h: Hasta, r: renal.RenalSonuc, tablolar: dict, kritik: bool) -> dict:
    """Rapora eklenecek etiket referansı. `kritik`: renal bulgulardan gelen kritik durum."""
    n = ad_normalle(h.ilac)
    if "vankomisin" in n or "vancomycin" in n:
        return {"durum": "AUC", "mesaj": "Vankomisin için sabit doz tablosu yoktur; doz AUC temelli izlemle belirlenir."}
    durum, anahtar = ilac_bul(h.ilac, tablolar)
    if durum == "BELIRSIZ":
        return {"durum": "BELIRSIZ", "mesaj": "İlaç adı birden fazla tabloyla eşleşti; tek ilaç girin. Band seçilmedi."}
    if durum == "YOK":
        return {"durum": "TABLO_YOK", "mesaj": "Bu ilaç için etiket referans tablosu yok."}
    ref = tablolar[anahtar]
    if durum == "FORM_DISI":
        return {"durum": "FORM_DISI", "ilac": ref["ad"], "mesaj": ref.get("form_notu", "Farklı form için tablo yok.")}

    kadin = h.kadin_mi
    cg_gercek = r.cg_mlmin
    adj_kilo = renal.duzeltilmis_kilo(h.kilo_kg, h.boy_cm, kadin) if h.boy_cm else None
    cg_adj = renal.cockcroft_gault(h.yas, adj_kilo, h.serum_kreatinin_mgdl, kadin) if adj_kilo else None

    band_gercek = bant_sec(ref, cg_gercek)
    band_adj = bant_sec(ref, cg_adj) if cg_adj is not None else None
    birincil = band_adj if band_adj is not None else band_gercek
    cg_birincil = cg_adj if cg_adj is not None else cg_gercek
    uzman_karari = band_adj is not None and band_adj["etiket"] != band_gercek["etiket"]

    # Düşük band: yalnızca mL/dk cinsinden değerler
    degerler = [cg_gercek] + ([cg_adj] if cg_adj is not None else [])
    if r.bsa_m2:
        for v173 in (r.ckdepi_kreatinin_ml173, r.ckdepi_sistatin_ml173, r.mdrd_ml173, r.ckdepi_kr_sist_ml173):
            if v173 is not None:
                degerler.append(renal.mlmin_cevir(v173, r.bsa_m2))
    en_dusuk = min(degerler)
    band_dusuk = bant_sec(ref, en_dusuk)

    return {
        "durum": "VAR", "anahtar": anahtar, "ilac": ref["ad"],
        "band": birincil["etiket"], "cg_birincil": cg_birincil,
        "band_gercek_kilo": band_gercek["etiket"], "cg_gercek": cg_gercek,
        "duzeltilmis_kilo_kullanildi": adj_kilo is not None,
        "uzman_karari": uzman_karari,
        "dusuk_deger": en_dusuk, "dusuk_band": band_dusuk["etiket"],
        "dusuk_band_farkli": band_dusuk["etiket"] != birincil["etiket"],
        "kritik": bool(kritik or uzman_karari),
        "kaynak": ref["kaynak"],
        "kub_durum": ref.get("kub_durum", "bilinmiyor"),
        "kub_uyari": ref.get("kub_uyari", ""),
    }
