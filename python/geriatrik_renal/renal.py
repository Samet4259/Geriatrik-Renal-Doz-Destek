"""Katman 4a - Böbrek işlevi hesapları (LLM'den bağımsız, deterministik)."""
from __future__ import annotations

import math

from .models import Hasta, RenalSonuc


def bsa_mosteller(boy_cm: float, kilo_kg: float) -> float:
    return math.sqrt(boy_cm * kilo_kg / 3600)


def cockcroft_gault(yas: int, kilo_kg: float, scr_mgdl: float, kadin: bool) -> float:
    """Kreatinin klerensi, mL/dk."""
    deger = (140 - yas) * kilo_kg / (72 * scr_mgdl)
    return deger * 0.85 if kadin else deger


def ckdepi_2021_kreatinin(yas: int, scr_mgdl: float, kadin: bool) -> float:
    """CKD-EPI 2021 (ırk katsayısız), mL/dk/1,73 m²."""
    kappa, alfa = (0.7, -0.241) if kadin else (0.9, -0.302)
    oran = scr_mgdl / kappa
    sonuc = 142 * min(oran, 1) ** alfa * max(oran, 1) ** -1.200 * 0.9938 ** yas
    return sonuc * 1.012 if kadin else sonuc


def ckdepi_2012_sistatin(yas: int, scys_mgl: float, kadin: bool) -> float:
    """CKD-EPI 2012 sistatin C, mL/dk/1,73 m²."""
    oran = scys_mgl / 0.8
    sonuc = 133 * min(oran, 1) ** -0.499 * max(oran, 1) ** -1.328 * 0.996 ** yas
    return sonuc * 0.932 if kadin else sonuc


def ckdepi_2021_kreatinin_sistatin(yas: int, scr_mgdl: float, scys_mgl: float, kadin: bool) -> float:
    """CKD-EPI 2021 (kreatinin + sistatin C), mL/dk/1,73 m²."""
    kappa, alfa = (0.7, -0.219) if kadin else (0.9, -0.144)
    rc, rs = scr_mgdl / kappa, scys_mgl / 0.8
    sonuc = (135 * min(rc, 1) ** alfa * max(rc, 1) ** -0.544 * min(rs, 1) ** -0.323 * max(rs, 1) ** -0.778
             * 0.9961 ** yas)
    return sonuc * 0.963 if kadin else sonuc


def mdrd(yas: int, scr_mgdl: float, kadin: bool) -> float:
    """MDRD (IDMS), mL/dk/1,73 m²."""
    sonuc = 175 * scr_mgdl ** -1.154 * yas ** -0.203
    return sonuc * 0.742 if kadin else sonuc


def ideal_kilo(boy_cm: float, kadin: bool) -> float:
    """Devine ideal kilo (kg)."""
    return (45.5 if kadin else 50.0) + 2.3 * max(boy_cm / 2.54 - 60, 0)


def duzeltilmis_kilo(kilo_kg: float, boy_cm: float, kadin: bool, oran: float = 1.20):
    """Kilo ideal kilonun `oran` katını aşıyorsa düzeltilmiş kilo (IBW + 0,4 x fazla), değilse None."""
    ibw = ideal_kilo(boy_cm, kadin)
    return ibw + 0.4 * (kilo_kg - ibw) if kilo_kg > oran * ibw else None


def mlmin_cevir(egfr_173: float, bsa_m2: float) -> float:
    """Normalize eGFR'yi bireysel BSA ile mL/dk'ya çevirir."""
    return egfr_173 * bsa_m2 / 1.73


def evre(mlmin: float) -> str:
    if mlmin >= 60:
        return "Normal / hafif azalma (>=60 mL/dk)"
    if mlmin >= 30:
        return "Orta düzey azalma (30-59 mL/dk)"
    if mlmin >= 15:
        return "Ciddi azalma (15-29 mL/dk)"
    return "Çok ciddi azalma / yetmezlik (<15 mL/dk)"


def degerlendir(h: Hasta) -> RenalSonuc:
    cg = cockcroft_gault(h.yas, h.kilo_kg, h.serum_kreatinin_mgdl, h.kadin_mi)
    ck = ckdepi_2021_kreatinin(h.yas, h.serum_kreatinin_mgdl, h.kadin_mi)
    cs = ckdepi_2012_sistatin(h.yas, h.sistatin_c_mgl, h.kadin_mi) if h.sistatin_c_mgl else None
    bsa = bsa_mosteller(h.boy_cm, h.kilo_kg) if h.boy_cm else None

    notlar = ["Referans değer: Cockcroft-Gault (Dowling vd., 2013); hangi denklemin kullanıldığı her zaman belirtilmelidir."]

    # Boy yoksa BSA bilinmez: normalize eGFR (1,73 m²) doğrudan mL/dk gibi kullanılır (yaklaşık).
    efektif_bsa = bsa if bsa else 1.73
    if not bsa:
        notlar.append("Boy girilmedi: eGFR değerleri BSA=1,73 m² varsayımıyla mL/dk'ya çevrildi (yaklaşık).")
    mdrd173 = mdrd(h.yas, h.serum_kreatinin_mgdl, h.kadin_mi)
    kr_sist173 = (ckdepi_2021_kreatinin_sistatin(h.yas, h.serum_kreatinin_mgdl, h.sistatin_c_mgl, h.kadin_mi)
                  if h.sistatin_c_mgl else None)
    ck_ml = mlmin_cevir(ck, efektif_bsa)
    cs_ml = mlmin_cevir(cs, efektif_bsa) if cs else None

    karsilastir = [x for x in (ck_ml, cs_ml) if x is not None]
    denklem_uyumsuz = False
    for ad, deger in (("CKD-EPI kreatinin", ck_ml), ("CKD-EPI sistatin C", cs_ml)):
        if deger and cg > 0 and abs(deger - cg) / cg > 0.30:
            denklem_uyumsuz = True
            notlar.append(f"{ad} ile Cockcroft-Gault arasında >%30 fark var ({deger:.0f} vs {cg:.0f} mL/dk).")
    dusuk_kas = cs_ml is not None and cs_ml < ck_ml * 0.8
    if dusuk_kas:
        notlar.append("Sistatin C tabanlı değer kreatinin tabanlıdan belirgin düşük: kas kütlesi azlığı olasılığı (Yuan vd., 2024; Erstad & Nix, 2023).")

    # Evreleme muhafazakâr: eldeki değerlerin en düşüğüne göre
    en_dusuk = min([cg] + karsilastir)
    return RenalSonuc(cg, ck_ml, cs_ml, ck, cs, bsa, evre(en_dusuk), notlar,
                      denklem_uyumsuzlugu=denklem_uyumsuz, dusuk_kas_olasiligi=dusuk_kas,
                      mdrd_ml173=mdrd173, ckdepi_kr_sist_ml173=kr_sist173)
