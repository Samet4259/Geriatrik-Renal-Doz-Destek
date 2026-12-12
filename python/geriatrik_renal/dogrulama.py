"""Katman 2 - Veri Doğrulama ve Denetim."""
from __future__ import annotations

from datetime import datetime

from .models import Hasta, Uyari


def dogrula(h: Hasta, simdi: datetime | None = None) -> list[Uyari]:
    simdi = simdi or datetime.now()
    u: list[Uyari] = []

    if h.cinsiyet not in ("E", "K"):
        u.append(Uyari("HATA", "Cinsiyet 'E' veya 'K' olmalıdır."))
    if not (0 < h.yas < 120):
        u.append(Uyari("HATA", f"Yaş mantıksız: {h.yas}"))
    elif h.yas < 65:
        u.append(Uyari("UYARI", "Hasta 65 yaş altında; sistem geriatrik grup için tasarlanmıştır."))
    if not (25 <= h.kilo_kg <= 250):
        u.append(Uyari("HATA", f"Kilo aralık dışı: {h.kilo_kg} kg"))

    scr = h.serum_kreatinin_mgdl
    if scr <= 0:
        u.append(Uyari("HATA", "Serum kreatinin pozitif olmalıdır."))
    elif scr > 20:
        u.append(Uyari("HATA", "Kreatinin > 20: birim µmol/L olabilir. Sistem mg/dL bekler."))
    elif scr < 0.3:
        u.append(Uyari("UYARI", "Kreatinin çok düşük; kas kütlesi azalmış olabilir veya ölçüm hatalıdır."))

    if h.sistatin_c_mgl is None:
        u.append(Uyari("BILGI", "Sistatin C yok; yalnız kreatinin tabanlı hesap yapılabilir."))
    elif not (0.3 <= h.sistatin_c_mgl <= 10):
        u.append(Uyari("HATA", f"Sistatin C aralık dışı: {h.sistatin_c_mgl} mg/L"))

    if h.boy_cm is None:
        u.append(Uyari("UYARI", "Boy yok; BSA ve BMI hesaplanamaz, mL/dk çevirimi yapılamaz."))
    elif not (120 <= h.boy_cm <= 220):
        u.append(Uyari("HATA", f"Boy aralık dışı: {h.boy_cm} cm"))

    if h.kreatinin_olcum_zamani is None:
        u.append(Uyari("UYARI", "Kreatinin ölçüm zamanı yok; güncellik doğrulanamıyor."))
    else:
        saat = (simdi - h.kreatinin_olcum_zamani).total_seconds() / 3600
        if saat < 0:
            u.append(Uyari("HATA", "Ölçüm zamanı gelecekte görünüyor."))
        elif saat > 72:
            u.append(Uyari("UYARI", f"Kreatinin ölçümü {saat:.0f} saat önce; böbrek işlevi değişmiş olabilir."))

    bmi = h.bmi
    if bmi is not None:
        if bmi < 18.5:
            u.append(Uyari("UYARI", f"BMI {bmi:.1f}: düşük kas kütlesi olasılığı, kreatinin böbrek işlevini olduğundan iyi gösterebilir."))
        elif bmi >= 30:
            u.append(Uyari("UYARI", f"BMI {bmi:.1f}: gerçek kiloyla Cockcroft-Gault klerensi olduğundan yüksek verebilir."))
    return u


def hata_var_mi(uyarilar: list[Uyari]) -> bool:
    return any(x.seviye == "HATA" for x in uyarilar)
