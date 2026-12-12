"""Ortak veri modelleri."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Hasta:
    """Kimliksiz (anonim) hasta kaydı."""
    kayit_kodu: str
    yas: int
    cinsiyet: str                      # "E" veya "K"
    kilo_kg: float
    boy_cm: Optional[float]
    serum_kreatinin_mgdl: float
    ilac: str
    sistatin_c_mgl: Optional[float] = None
    kreatinin_olcum_zamani: Optional[datetime] = None

    @property
    def kadin_mi(self) -> bool:
        return self.cinsiyet == "K"

    @property
    def bmi(self) -> Optional[float]:
        if not self.boy_cm:
            return None
        return self.kilo_kg / (self.boy_cm / 100) ** 2


@dataclass
class Uyari:
    seviye: str    # "HATA" | "UYARI" | "BILGI"
    mesaj: str


@dataclass
class RenalSonuc:
    cg_mlmin: float
    ckdepi_kreatinin_mlmin: Optional[float]
    ckdepi_sistatin_mlmin: Optional[float]
    ckdepi_kreatinin_ml173: float
    ckdepi_sistatin_ml173: Optional[float]
    bsa_m2: Optional[float]
    evre: str
    notlar: list[str] = field(default_factory=list)
    denklem_uyumsuzlugu: bool = False      # eGFR ile Cockcroft-Gault arasında büyük fark
    dusuk_kas_olasiligi: bool = False      # sistatin C tabanlı değer kreatinin tabanlıdan belirgin düşük
    mdrd_ml173: Optional[float] = None
    ckdepi_kr_sist_ml173: Optional[float] = None


@dataclass
class Kaynak:
    id: str
    baslik: str
    atif: str
    metin: str
    skor: float = 0.0                  # ham benzerlik (0-1), ilaç eşleşmesi bonusu hariç
    ilac_eslesmesi: bool = False       # ilaç için elle tanımlı kaynak mı (benzerlikten bağımsız)
    tur: str = "literatur"             # "etiket" (ilaç etiketi pasajı) | "literatur" (arka plan makale özeti)


@dataclass
class KararDestek:
    kritik: bool
    gerekceler: list[str]
    doz_ayari_gerekli_mi: str          # metin: "Evet/Olası/Belirsiz ..."
    ilac_notu: str
    # Sistem hiçbir zaman doz (mg) önermez ve reçete oluşturmaz.
    doz_onerisi: Optional[str] = None


@dataclass
class Rapor:
    hasta: Hasta
    uyarilar: list[Uyari]
    renal: Optional[RenalSonuc]
    kaynaklar: list[Kaynak]
    karar: Optional[KararDestek]
    doz_referansi: Optional[dict] = None   # etiket bandı (doz.py); mg değeri içermez
    uretim_zamani: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
