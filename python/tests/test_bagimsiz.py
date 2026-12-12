"""Bağımsız doğrulama testleri.

Beklenen değerler paket kodundan ÜRETİLMEDİ: yayımlanmış formüllerden (Cockcroft-Gault; CKD-EPI 2021
kreatinin; CKD-EPI 2012 sistatin C; Mosteller BSA) ayrı bir hesapla elle bulundu ve sabit sayı olarak
yazıldı. Ek güvence için değerlerin çevrimiçi bir hesaplayıcıyla da kontrol edilmesi önerilir.
"""
import re
import unittest
from datetime import datetime, timedelta

from geriatrik_renal import dogrulama, giris, renal
from geriatrik_renal.is_akisi import IsAkisi
from geriatrik_renal.giris import YASAKLI_ALANLAR, KimlikBilgisiHatasi
from geriatrik_renal.llm import _DOZ_DESENLERI
from geriatrik_renal.uzman import rapor_metni


def ham(**kw):
    d = {"yas": 80, "cinsiyet": "E", "kilo_kg": 70, "boy_cm": 170,
         "serum_kreatinin_mgdl": 1.0, "ilac": "vankomisin"}
    d.update(kw)
    return d


def uyarilar(**kw):
    return dogrulama.dogrula(giris.hasta_olustur(ham(**kw)))


def var(uy, seviye, parca):
    return any(u.seviye == seviye and parca in u.mesaj for u in uy)


class FormulDegerleri(unittest.TestCase):
    # CG = (140 - yaş) x kilo / (72 x SCr); kadında x 0,85
    def test_cg_erkek_sinir_yas(self):
        self.assertAlmostEqual(renal.cockcroft_gault(65, 70, 1.0, False), 72.92, delta=0.05)

    def test_cg_kadin_yuksek_kreatinin(self):
        self.assertAlmostEqual(renal.cockcroft_gault(90, 50, 2.5, True), 11.81, delta=0.05)

    def test_cg_kadin(self):
        self.assertAlmostEqual(renal.cockcroft_gault(78, 64, 1.45, True), 32.31, delta=0.05)

    def test_cg_erkek(self):
        self.assertAlmostEqual(renal.cockcroft_gault(84, 58, 0.95, False), 47.49, delta=0.05)

    # CKD-EPI 2021 kreatinin (ırk katsayısız)
    def test_ckdepi_cr_erkek_80(self):
        self.assertAlmostEqual(renal.ckdepi_2021_kreatinin(80, 1.0, False), 76.08, delta=0.1)

    def test_ckdepi_cr_kadin_78(self):
        self.assertAlmostEqual(renal.ckdepi_2021_kreatinin(78, 1.45, True), 36.92, delta=0.1)

    def test_ckdepi_cr_erkek_84(self):
        self.assertAlmostEqual(renal.ckdepi_2021_kreatinin(84, 0.95, False), 78.93, delta=0.1)

    def test_ckdepi_cr_kadin_kappa_alti(self):
        self.assertAlmostEqual(renal.ckdepi_2021_kreatinin(65, 0.5, True), 104.02, delta=0.1)

    def test_ckdepi_cr_kadin_yuksek_kreatinin(self):
        self.assertAlmostEqual(renal.ckdepi_2021_kreatinin(90, 2.5, True), 17.82, delta=0.1)

    # CKD-EPI 2012 sistatin C
    def test_ckdepi_cys_erkek(self):
        self.assertAlmostEqual(renal.ckdepi_2012_sistatin(84, 1.85, False), 31.20, delta=0.1)

    def test_ckdepi_cys_kadin(self):
        self.assertAlmostEqual(renal.ckdepi_2012_sistatin(78, 1.62, True), 35.53, delta=0.1)

    def test_ckdepi_cys_dusuk_deger(self):
        self.assertAlmostEqual(renal.ckdepi_2012_sistatin(70, 0.6, False), 115.97, delta=0.1)

    # Mosteller BSA = sqrt(boy x kilo / 3600); mL/dk = eGFR x BSA / 1,73
    def test_bsa(self):
        self.assertAlmostEqual(renal.bsa_mosteller(170, 70), 1.818, places=3)
        self.assertAlmostEqual(renal.bsa_mosteller(158, 48), 1.451, places=3)

    def test_mlmin_cevirimi(self):
        self.assertAlmostEqual(renal.mlmin_cevir(76.09, 1.818), 79.97, delta=0.1)

    def test_evre_sinirlari(self):
        self.assertIn("Normal", renal.evre(60.0))
        self.assertIn("Orta", renal.evre(59.9))
        self.assertIn("Orta", renal.evre(30.0))
        self.assertIn("Ciddi azalma", renal.evre(29.9))
        self.assertIn("Ciddi azalma", renal.evre(15.0))
        self.assertIn("Çok ciddi", renal.evre(14.9))


class DogrulamaSinirlari(unittest.TestCase):
    def test_yas(self):
        self.assertTrue(var(uyarilar(yas=64), "UYARI", "65 yaş altında"))
        self.assertFalse(var(uyarilar(yas=65), "UYARI", "65 yaş altında"))
        self.assertTrue(var(uyarilar(yas=0), "HATA", "Yaş"))
        self.assertTrue(var(uyarilar(yas=120), "HATA", "Yaş"))
        self.assertFalse(var(uyarilar(yas=119), "HATA", "Yaş"))

    def test_kilo(self):
        self.assertTrue(var(uyarilar(kilo_kg=24.9), "HATA", "Kilo"))
        self.assertFalse(var(uyarilar(kilo_kg=25), "HATA", "Kilo"))
        self.assertFalse(var(uyarilar(kilo_kg=250, boy_cm=200), "HATA", "Kilo"))
        self.assertTrue(var(uyarilar(kilo_kg=250.1, boy_cm=200), "HATA", "Kilo"))

    def test_kreatinin(self):
        self.assertFalse(var(uyarilar(serum_kreatinin_mgdl=20), "HATA", "Kreatinin"))
        self.assertTrue(var(uyarilar(serum_kreatinin_mgdl=20.01), "HATA", "Kreatinin"))
        self.assertTrue(var(uyarilar(serum_kreatinin_mgdl=0), "HATA", "pozitif"))
        self.assertTrue(var(uyarilar(serum_kreatinin_mgdl=-1), "HATA", "pozitif"))
        self.assertTrue(var(uyarilar(serum_kreatinin_mgdl=0.29), "UYARI", "çok düşük"))
        self.assertFalse(var(uyarilar(serum_kreatinin_mgdl=0.3), "UYARI", "çok düşük"))

    def test_sistatin(self):
        self.assertTrue(var(uyarilar(sistatin_c_mgl=0.29), "HATA", "Sistatin"))
        self.assertFalse(var(uyarilar(sistatin_c_mgl=0.3), "HATA", "Sistatin"))
        self.assertFalse(var(uyarilar(sistatin_c_mgl=10), "HATA", "Sistatin"))
        self.assertTrue(var(uyarilar(sistatin_c_mgl=10.1), "HATA", "Sistatin"))

    def test_boy(self):
        self.assertTrue(var(uyarilar(boy_cm=119), "HATA", "Boy"))
        self.assertFalse(var(uyarilar(boy_cm=120), "HATA", "Boy"))
        self.assertFalse(var(uyarilar(boy_cm=220), "HATA", "Boy"))
        self.assertTrue(var(uyarilar(boy_cm=221), "HATA", "Boy"))

    def test_bmi(self):
        self.assertTrue(var(uyarilar(kilo_kg=53.2), "UYARI", "BMI"))    # 53,2 / 1,70² = 18,4
        self.assertTrue(var(uyarilar(kilo_kg=86.7), "UYARI", "BMI"))    # 86,7 / 1,70² = 30,0
        self.assertFalse(var(uyarilar(kilo_kg=70), "UYARI", "BMI"))

    def test_gelecek_olcum_zamani(self):
        z = (datetime.now() + timedelta(hours=5)).isoformat()
        self.assertTrue(var(uyarilar(kreatinin_olcum_zamani=z), "HATA", "gelecekte"))

    def test_gecersiz_cinsiyet(self):
        h = giris.hasta_olustur(ham(cinsiyet="X"))
        self.assertTrue(var(dogrulama.dogrula(h), "HATA", "Cinsiyet"))

    def test_ingilizce_cinsiyet_kodu_cevrilir(self):
        self.assertEqual(giris.hasta_olustur(ham(cinsiyet="F")).cinsiyet, "K")
        self.assertEqual(giris.hasta_olustur(ham(cinsiyet="M")).cinsiyet, "E")


class KimlikVeKapsam(unittest.TestCase):
    def test_her_yasakli_alan_reddedilir(self):
        for alan in YASAKLI_ALANLAR:
            for yazim in (alan, alan.upper()):
                with self.assertRaises(KimlikBilgisiHatasi, msg=yazim):
                    giris.hasta_olustur(ham(**{yazim: "x"}))


class UcDegerVeSistemDavranisi(unittest.TestCase):
    def setUp(self):
        self.k = IsAkisi()

    def test_en_uc_degerler_cokmez_ve_ciddi_evre_verir(self):
        r = self.k.calistir(ham(yas=119, kilo_kg=25, boy_cm=120, serum_kreatinin_mgdl=20))
        self.assertIn("Çok ciddi", r.renal.evre)
        self.assertTrue(r.karar.kritik)

    def test_cok_dusuk_kreatinin_yuksek_klerens(self):
        r = self.k.calistir(ham(yas=65, kilo_kg=100, boy_cm=180, serum_kreatinin_mgdl=0.3))
        self.assertIn("Normal", r.renal.evre)

    def test_denklem_uyumsuzlugu_esigi(self):
        # CG ≈ 47,5 ; CKD-EPI Cr (BSA=1,73 varsayımı) ≈ 78,9 -> fark %66 > %30
        r = self.k.calistir({"yas": 84, "cinsiyet": "E", "kilo_kg": 58, "serum_kreatinin_mgdl": 0.95,
                             "ilac": "vankomisin"})
        self.assertTrue(r.renal.denklem_uyumsuzlugu)

    def test_tutarli_denklemler_isaretlenmez(self):
        # CG ≈ 58,3 ; CKD-EPI Cr ≈ 76,1 (fark %30'un üstünde) yerine tutarlı bir vaka: 70 yaş E 80 kg 1,2
        # CG = 70x80/(72x1,2) = 64,8 ; CKD-EPI Cr ≈ 61,6 -> fark %5
        r = self.k.calistir({"yas": 70, "cinsiyet": "E", "kilo_kg": 80, "serum_kreatinin_mgdl": 1.2,
                             "ilac": "vankomisin"})
        self.assertFalse(r.renal.denklem_uyumsuzlugu)

    def test_hicbir_raporda_doz_yok(self):
        vakalar = [ham(yas=a, cinsiyet=c, kilo_kg=w, serum_kreatinin_mgdl=s, ilac=i)
                   for a, c, w, s, i in [(66, "K", 45, 0.6, "vankomisin"), (79, "E", 90, 1.8, "sefepim"),
                                         (91, "K", 52, 2.2, "meropenem"), (72, "E", 68, 1.0, "gentamisin"),
                                         (85, "K", 60, 1.3, "nitrofurantoin"), (70, "E", 75, 0.9, "bilinmeyen")]]
        for v in vakalar:
            r = self.k.calistir(v)
            self.assertIsNone(r.karar.doz_onerisi)
            metin = rapor_metni(r)
            for desen in _DOZ_DESENLERI:
                self.assertIsNone(desen.search(metin), f"Raporda doz ifadesi: {desen.pattern}")


if __name__ == "__main__":
    unittest.main()
