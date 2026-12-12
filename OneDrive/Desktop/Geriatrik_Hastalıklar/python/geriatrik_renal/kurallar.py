"""Katman 4b - Kural Kontrolü. Sistem mg cinsinden doz önermez."""
from __future__ import annotations

import json
from pathlib import Path

from .models import Hasta, KararDestek, RenalSonuc, Uyari


def ilac_bilgisi_yukle(yol: str | Path) -> dict:
    veri = json.loads(Path(yol).read_text(encoding="utf-8"))
    veri.pop("_uyari", None)
    return veri


def kural_kontrolu(h: Hasta, renal: RenalSonuc, uyarilar: list[Uyari], ilaclar: dict) -> KararDestek:
    gerekce: list[str] = []
    kritik = False
    ilac = ilaclar.get(h.ilac)

    if ilac is None:
        kritik = True
        gerekce.append(f"'{h.ilac}' bilgi tabanında yok; otomatik değerlendirme yapılamaz.")
        ilac_notu = "Bilgi tabanında kayıt yok."
        gerekli = "Belirsiz"
    else:
        ilac_notu = ilac["not"]
        gerekli = "Evet (ilaç renal doz ayarı gerektirir)" if ilac["renal_doz_ayari"] == "gerekli" else "İlaca özgü; kılavuza bakınız"

    # Muhafazakâr: eldeki en düşük klerens
    degerler = [renal.cg_mlmin] + [x for x in (renal.ckdepi_kreatinin_mlmin, renal.ckdepi_sistatin_mlmin) if x]
    en_dusuk = min(degerler)
    if en_dusuk < 30:
        kritik = True
        gerekce.append(f"Klerens < 30 mL/dk (en düşük tahmin: {en_dusuk:.1f}).")
    elif en_dusuk < 60:
        gerekce.append(f"Klerens 30-60 mL/dk aralığında (en düşük tahmin: {en_dusuk:.1f}); doz ayarı değerlendirilmelidir.")

    if renal.denklem_uyumsuzlugu or renal.dusuk_kas_olasiligi:
        kritik = True
        gerekce.append("Denklemler arasında belirgin fark / düşük kas kütlesi şüphesi: tek bir değere güvenilemez.")
    if any(u.seviye == "HATA" for u in uyarilar):
        kritik = True
        gerekce.append("Veri doğrulamada hata var.")
    if h.yas >= 80:
        gerekce.append("Yaş >= 80: kırılganlık ve kas kütlesi kaybı olasılığı artar.")

    if kritik:
        gerekce.append("KRİTİK DURUM: otomatik kesin karar verilmez, uzman incelemesi zorunludur.")
    return KararDestek(kritik, gerekce, gerekli, ilac_notu, doz_onerisi=None)
