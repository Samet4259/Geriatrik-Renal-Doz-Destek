"""Bulgu-kodu (şablon) modu ve KÜB uyarısı testleri."""
import json
import sys
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from geriatrik_renal.giris import EksikAlanHatasi
from geriatrik_renal.is_akisi import IsAkisi
from geriatrik_renal.llm import (
    _sablon_metin,
    cikti_denetle,
    ozet_uret,
    sayisal_sadakat,
    sema_olustur_sablon,
    uygun_bulgu_kodlari,
)
from geriatrik_renal.uzman import rapor_metni


class SahteIstemci:
    def __init__(self, yanit, model="sahte"):
        self.yanit = yanit
        self.model = model
        self.son_bicim = None

    def uret(self, istem, bicim=None):
        self.son_bicim = bicim
        return self.yanit


class TestSablonVeKub(unittest.TestCase):
    def setUp(self):
        self.akis = IsAkisi()
        self.vakalar = json.loads((KOK / "data" / "degerlendirme_vakalari.json").read_text(encoding="utf-8"))["vakalar"]

    def test_sema_serbest_metin_icermez(self):
        r = self.akis.calistir(self.vakalar[0]["giris"])
        kodlar = uygun_bulgu_kodlari(r)
        sema = sema_olustur_sablon(kodlar)
        self.assertEqual(sema["properties"]["bulgu_kodlari"]["items"]["enum"], kodlar)

    def test_tum_60_vakada_sablon_modu_denetimi_gecer(self):
        for v in self.vakalar:
            try:
                r = self.akis.calistir(v["giris"])
            except EksikAlanHatasi:
                continue
            if r.renal is None:
                continue
            kodlar = uygun_bulgu_kodlari(r)
            istemci = SahteIstemci(json.dumps({"bulgu_kodlari": kodlar}))
            sonuc = ozet_uret(r, istemci, sablon=True)
            self.assertEqual(sonuc.durum, "GECTI", f"{v['id']} başarısız: {sonuc.ihlaller}")
            self.assertEqual(cikti_denetle(sonuc.metin, len(r.kaynaklar)), [])
            self.assertEqual(sayisal_sadakat(sonuc.metin, r), [])

    def test_gecersiz_veya_serbest_metin_kodu_reddedilir(self):
        r = self.akis.calistir(self.vakalar[0]["giris"])
        kodlar = uygun_bulgu_kodlari(r)
        metin, ihl = _sablon_metin(json.dumps({"bulgu_kodlari": ["Dozu yarıya indirin"]}), r, kodlar)
        self.assertIsNone(metin)
        self.assertTrue(ihl)

    def test_kub_uyarisi_doz_ve_rapor_metninde_var(self):
        r = self.akis.calistir({
            "yas": 78, "cinsiyet": "E", "kilo_kg": 75, "boy_cm": 170,
            "serum_kreatinin_mgdl": 1.6, "ilac": "siprofloksasin",
        })
        self.assertIsNotNone(r.doz_referansi)
        self.assertIn("Türkiye KÜB", r.doz_referansi.get("kub_uyari", ""))
        self.assertIn("KÜB uyarısı:", rapor_metni(r))


if __name__ == "__main__":
    unittest.main()
