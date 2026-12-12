"""Katman 1 - Kimliksiz Veri Girişi."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime

from .models import Hasta

YASAKLI_ALANLAR = {
    "ad", "soyad", "ad_soyad", "isim", "tc", "tc_kimlik", "tckn",
    "telefon", "eposta", "e-posta", "adres", "protokol_no", "dosya_no",
}
ZORUNLU_ALANLAR = {"yas", "cinsiyet", "kilo_kg", "serum_kreatinin_mgdl", "ilac"}


class KimlikBilgisiHatasi(ValueError):
    """Girdide kimlik belirleyici alan varsa fırlatılır."""


class EksikAlanHatasi(ValueError):
    pass


def hasta_olustur(ham: dict) -> Hasta:
    """Ham sözlükten Hasta üretir; kimlik belirleyici alanları reddeder."""
    bulunan = YASAKLI_ALANLAR & {k.lower() for k in ham}
    if bulunan:
        raise KimlikBilgisiHatasi(
            f"Kimlik belirleyici alan(lar) reddedildi: {sorted(bulunan)}. "
            "Yalnızca kimliksiz/simüle veri girilebilir."
        )
    eksik = ZORUNLU_ALANLAR - set(ham)
    if eksik:
        raise EksikAlanHatasi(f"Zorunlu alan(lar) eksik: {sorted(eksik)}")

    zaman = ham.get("kreatinin_olcum_zamani")
    if isinstance(zaman, str):
        zaman = datetime.fromisoformat(zaman)

    kod = "H-" + hashlib.sha256(json.dumps(ham, sort_keys=True, default=str).encode()).hexdigest()[:8]
    return Hasta(
        kayit_kodu=kod,
        yas=int(ham["yas"]),
        cinsiyet=str(ham["cinsiyet"]).upper()[:1].replace("F", "K").replace("M", "E"),
        kilo_kg=float(ham["kilo_kg"]),
        boy_cm=float(ham["boy_cm"]) if ham.get("boy_cm") else None,
        serum_kreatinin_mgdl=float(ham["serum_kreatinin_mgdl"]),
        sistatin_c_mgl=float(ham["sistatin_c_mgl"]) if ham.get("sistatin_c_mgl") else None,
        ilac=str(ham["ilac"]).strip().lower(),
        kreatinin_olcum_zamani=zaman,
    )
