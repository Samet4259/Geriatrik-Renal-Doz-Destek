"""Katman 5 - Deterministik iş akışı.

Adımlar sabit sırayla çağrılan fonksiyonlardır: karar veren ya da araç seçen bir bileşen (LLM/ajan) YOKTUR.
Bu, doz güvenliği için bilinçli bir tercihtir: LLM hiçbir karar adımında yer almaz; yalnızca isteğe bağlı,
denetlenen bir özet katmanı vardır (llm.py). Mimari şemadaki "ajan" kutuları bu adımlara karşılık gelir.
"""
from __future__ import annotations

from pathlib import Path

from . import doz, dogrulama, giris, kurallar, renal
from .kaynak import KaynakHavuzu
from .models import Hasta, Rapor

VERI_DIZINI = Path(__file__).resolve().parent.parent / "data"


class VeriAdimi:
    def calistir(self, ham: dict) -> tuple[Hasta, list]:
        hasta = giris.hasta_olustur(ham)
        return hasta, dogrulama.dogrula(hasta)


class KaynakAdimi:
    """İlaca özgü etiket pasajları (varsa) ve arka plan literatür; ikisi raporda ayrı gösterilir."""

    def __init__(self, havuz: KaynakHavuzu, ilaclar: dict):
        self.havuz, self.ilaclar = havuz, ilaclar

    def calistir(self, h: Hasta, renal_notlari: list[str]):
        ilac = self.ilaclar.get(h.ilac, {})
        zorunlu = list(ilac.get("kaynaklar", []))
        anahtar = ilac.get("doz_anahtari")
        if anahtar:
            zorunlu = [f"etiket-{anahtar}-bantlar", f"etiket-{anahtar}-uyarilar"] + zorunlu
        sorgu = f"{h.ilac} yaşlı böbrek kreatinin klerens doz " + " ".join(renal_notlari)
        sonuc = self.havuz.ara(sorgu, k=max(4, len(zorunlu)), zorunlu_idler=zorunlu or None)
        # Etiket pasajları önce, arka plan literatür sonra
        return sorted(sonuc, key=lambda q: 0 if q.tur == "etiket" else 1)


class HesapAdimi:
    def calistir(self, h: Hasta):
        return renal.degerlendir(h)


class DozAdimi:
    """Etiket bandını seçer (doz.py). Reçete üretmez."""

    def __init__(self, tablolar: dict):
        self.tablolar = tablolar

    def calistir(self, h: Hasta, renal_sonuc, karar):
        return doz.doz_referansi(h, renal_sonuc, self.tablolar, kritik=karar.kritik if karar else False)


class GuvenlikAdimi:
    def __init__(self, ilaclar: dict):
        self.ilaclar = ilaclar

    def calistir(self, h, renal_sonuc, uyarilar):
        return kurallar.kural_kontrolu(h, renal_sonuc, uyarilar, self.ilaclar)


class IsAkisi:
    """Adımları sırayla çalıştırır; veri hatasında hesap yapmadan durur."""

    def __init__(self, veri_dizini: Path = VERI_DIZINI):
        self.ilaclar = kurallar.ilac_bilgisi_yukle(veri_dizini / "ilaclar.json")
        havuz = KaynakHavuzu(veri_dizini / "kaynaklar.json")
        self.veri = VeriAdimi()
        self.kaynak = KaynakAdimi(havuz, self.ilaclar)
        self.hesap = HesapAdimi()
        self.guvenlik = GuvenlikAdimi(self.ilaclar)
        self.doz = DozAdimi(doz.tablolari_yukle(veri_dizini / "doz_tablolari.json"))

    def calistir(self, ham: dict) -> Rapor:
        hasta, uyarilar = self.veri.calistir(ham)
        if dogrulama.hata_var_mi(uyarilar):
            return Rapor(hasta, uyarilar, None, [], None)
        renal_sonuc = self.hesap.calistir(hasta)
        kaynaklar = self.kaynak.calistir(hasta, renal_sonuc.notlar)
        karar = self.guvenlik.calistir(hasta, renal_sonuc, uyarilar)
        referans = self.doz.calistir(hasta, renal_sonuc, karar)
        if referans.get("uzman_karari"):
            karar.kritik = True
            karar.gerekceler.append(
                "Kilo ideal kilonun %120'sini aşıyor ve gerçek/düzeltilmiş kiloyla seçilen etiket bandı farklı: "
                "bant seçimi uzman kararıdır.")
        return Rapor(hasta, uyarilar, renal_sonuc, kaynaklar, karar, doz_referansi=referans)


Koordinator = IsAkisi   # eski ad (geriye uyumluluk)
