import unittest
from datetime import datetime, timedelta

from geriatrik_renal import dogrulama, giris, renal
from geriatrik_renal.is_akisi import IsAkisi


def ham(**kw):
    d = {"yas": 80, "cinsiyet": "E", "kilo_kg": 70, "boy_cm": 170,
         "serum_kreatinin_mgdl": 1.0, "ilac": "vankomisin"}
    d.update(kw)
    return d


class RenalTest(unittest.TestCase):
    def test_cockcroft_gault_erkek(self):
        self.assertAlmostEqual(renal.cockcroft_gault(80, 70, 1.0, False), 58.33, places=1)

    def test_cockcroft_gault_kadin(self):
        self.assertAlmostEqual(renal.cockcroft_gault(80, 70, 1.0, True), 49.58, places=1)

    def test_ckdepi_2021(self):
        self.assertAlmostEqual(renal.ckdepi_2021_kreatinin(80, 1.0, False), 76.1, delta=1.0)


class GirisTest(unittest.TestCase):
    def test_kimlik_reddedilir(self):
        with self.assertRaises(giris.KimlikBilgisiHatasi):
            giris.hasta_olustur(ham(ad_soyad="X Y"))

    def test_eksik_alan(self):
        d = ham(); d.pop("kilo_kg")
        with self.assertRaises(giris.EksikAlanHatasi):
            giris.hasta_olustur(d)


class DogrulamaTest(unittest.TestCase):
    def test_birim_uyarisi(self):
        h = giris.hasta_olustur(ham(serum_kreatinin_mgdl=88))
        self.assertTrue(dogrulama.hata_var_mi(dogrulama.dogrula(h)))

    def test_eski_olcum(self):
        z = (datetime.now() - timedelta(hours=100)).isoformat()
        h = giris.hasta_olustur(ham(kreatinin_olcum_zamani=z))
        self.assertTrue(any("saat önce" in u.mesaj for u in dogrulama.dogrula(h)))


class IsAkisiTest(unittest.TestCase):
    def setUp(self):
        self.k = IsAkisi()

    def test_bilinmeyen_ilac_kritik(self):
        r = self.k.calistir(ham(ilac="x-ilac"))
        self.assertTrue(r.karar.kritik)

    def test_doz_onerisi_asla_yok(self):
        r = self.k.calistir(ham())
        self.assertIsNone(r.karar.doz_onerisi)

    def test_veri_hatasinda_hesap_yok(self):
        r = self.k.calistir(ham(serum_kreatinin_mgdl=88))
        self.assertIsNone(r.renal)

    def test_boysuz_kas_kutlesi_uyarisi(self):
        """Site örnek vaka 2: düşük kreatinin + yüksek sistatin C -> boy olmasa da kritik."""
        r = self.k.calistir({"yas": 84, "cinsiyet": "E", "kilo_kg": 58,
                             "serum_kreatinin_mgdl": 0.95, "sistatin_c_mgl": 1.85,
                             "ilac": "piperasilin-tazobaktam"})
        self.assertTrue(r.renal.dusuk_kas_olasiligi)
        self.assertTrue(r.renal.denklem_uyumsuzlugu)
        self.assertTrue(r.karar.kritik)

    def test_site_ornek_vaka1_kritik_degil(self):
        r = self.k.calistir({"yas": 78, "cinsiyet": "K", "kilo_kg": 64,
                             "serum_kreatinin_mgdl": 1.45, "sistatin_c_mgl": 1.62, "ilac": "vankomisin"})
        self.assertFalse(r.renal.dusuk_kas_olasiligi)
        self.assertFalse(r.karar.kritik)

    def test_kaynak_havuzu_14_makale(self):
        belgeler = self.k.kaynak.havuz.belgeler
        self.assertEqual(sum(b.tur == "literatur" for b in belgeler), 14)
        self.assertEqual(sum(b.tur == "etiket" for b in belgeler), 8)   # 4 ilaç x (bantlar + uyarılar)

    def test_kaynak_getirir(self):
        r = self.k.calistir(ham())
        self.assertTrue(any(q.id == "rybak2020" for q in r.kaynaklar))


if __name__ == "__main__":
    unittest.main()
