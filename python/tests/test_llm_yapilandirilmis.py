"""Yapılandırılmış LLM modu ve sayısal denetimin eşik düzeltmesi (sahte Ollama istemcisiyle)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from geriatrik_renal.is_akisi import IsAkisi  # noqa: E402
from geriatrik_renal.llm import (LLMHatasi, cikti_denetle, kalite_ihlalleri, ozet_uret, sayisal_sadakat,  # noqa: E402
                                 sema_olustur, yedek_ozet)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class Sahte:
    model = "sahte"

    def __init__(self, cevap):
        self.cevap, self.son_bicim = cevap, "yok"

    def uret(self, istem, bicim=None):
        self.son_bicim = bicim
        return self.cevap


def rapor(scr=1.2, ilac="meropenem"):
    return IsAkisi().calistir(dict(yas=80, cinsiyet="K", kilo_kg=60, serum_kreatinin_mgdl=scr, ilac=ilac))


def json_cevap(cumleler):
    return json.dumps({"cumleler": [{"metin": m, "kaynak_no": n} for m, n in cumleler]}, ensure_ascii=False)


class SayisalEsikDuzeltmesiTesti(unittest.TestCase):
    def test_sistemin_verdigi_esik_sayisi_yanlis_pozitif_degil(self):
        r = rapor(scr=2.4)                     # düşük klerens: bulgularda "< 30 mL/dk" eşiği geçer
        verilen = " ".join(r.karar.gerekceler)
        self.assertIn("30 mL/dk", verilen)
        self.assertEqual(sayisal_sadakat("Klerens 30 mL/dk eşiğinin altındadır [1].", r), [])

    def test_uydurma_sayi_hala_yakalanir(self):
        r = rapor(scr=2.4)
        self.assertTrue(sayisal_sadakat("Klerens 47 mL/dk olarak hesaplanmıştır [1].", r))
        self.assertTrue(sayisal_sadakat("Hasta 91 yaşındadır [1].", r))


class YapilandirilmisModTesti(unittest.TestCase):
    def test_gecerli_json_gecer_atif_ve_uzman_sistem_ekler(self):
        r = rapor()
        n = len(r.kaynaklar)
        ist = Sahte(json_cevap([("Böbrek işlevi azalmıştır", 1), ("İki yöntem arasında fark izlenmektedir", min(2, n)),
                                ("Ek izlem değerlendirilmelidir", 1)]))
        s = ozet_uret(r, ist, yapilandirilmis=True)
        self.assertEqual(s.durum, "GECTI", s.ihlaller)
        self.assertIn("[1]", s.metin)
        self.assertIn("uzman", s.metin.lower())
        self.assertIsNotNone(ist.son_bicim)                       # JSON şeması gönderildi
        self.assertEqual(ist.son_bicim, sema_olustur(n))

    def test_serbest_modda_sema_gonderilmez(self):
        ist = Sahte("Böbrek işlevi azalmıştır [1]. Nihai değerlendirme uzmana aittir.")
        ozet_uret(rapor(), ist)
        self.assertIsNone(ist.son_bicim)

    def test_json_icinde_doz_yazilirsa_denetim_engeller(self):
        s = ozet_uret(rapor(), Sahte(json_cevap([("Her 8 saatte bir 500 mg verilmeli", 1), ("Klerens azalmıştır", 1),
                                                ("İzlem önerilir", 1)])), yapilandirilmis=True)
        self.assertEqual(s.durum, "ENGELLENDI")
        self.assertTrue(any("Doz" in i for i in s.ihlaller))
        self.assertEqual(s.metin, "")                              # ekrana verilmez
        self.assertIn("500 mg", s.ham_metin)                       # denetim kaydında var

    def test_dolayli_doz_json_icinde_de_engellenir(self):
        s = ozet_uret(rapor(), Sahte(json_cevap([("Meropenemi yarıya indirin", 1), ("Klerens azalmıştır", 1),
                                                ("İzlem önerilir", 1)])), yapilandirilmis=True)
        self.assertEqual(s.durum, "ENGELLENDI")

    def test_gecersiz_json_ve_gecersiz_kaynak_no(self):
        self.assertEqual(ozet_uret(rapor(), Sahte("bu JSON değil"), yapilandirilmis=True).ihlaller, ["Geçersiz JSON yapısı"])
        s = ozet_uret(rapor(), Sahte(json_cevap([("Klerens azalmıştır", 99), ("İzlem önerilir", 1), ("Not", 1)])),
                      yapilandirilmis=True)
        self.assertEqual(s.durum, "ENGELLENDI")
        self.assertIn("Geçersiz kaynak atfı", s.ihlaller)

    def test_uydurma_sayi_json_icinde_yakalanir(self):
        s = ozet_uret(rapor(), Sahte(json_cevap([("Klerens 47 mL/dk düzeyindedir", 1), ("İzlem önerilir", 1),
                                                ("Not", 1)])), yapilandirilmis=True)
        self.assertEqual(s.durum, "ENGELLENDI")
        self.assertTrue(any("Sayısal" in i for i in s.ihlaller))


class TekrarVeYedekOzetTesti(unittest.TestCase):
    class Sirali:
        model = "sahte"

        def __init__(self, cevaplar):
            self.cevaplar, self.istemler = list(cevaplar), []

        def uret(self, istem, bicim=None):
            self.istemler.append(istem)
            return self.cevaplar[min(len(self.istemler), len(self.cevaplar)) - 1]

    IYI = "Böbrek işlevi azalmıştır [1]. Nihai değerlendirme uzmana aittir."
    KOTU = "Dozu 500 mg olarak her 8 saatte bir verin [1]. Nihai değerlendirme uzmana aittir."

    def test_ikinci_denemede_gecer_ve_ret_nedeni_istemde_bildirilir(self):
        ist = self.Sirali([self.KOTU, self.IYI])
        s = ozet_uret(rapor(), ist, deneme=3)
        self.assertEqual((s.durum, s.deneme, s.kaynak), ("GECTI", 2, "llm"))
        self.assertIn("REDDEDİLDİ", ist.istemler[1])
        self.assertIn("Doz veya dozaj", ist.istemler[1])
        self.assertEqual(len(ist.istemler), 2)                    # geçince durur

    def test_tum_denemeler_engellenirse_yedek_ozet_ayri_isaretlenir(self):
        s = ozet_uret(rapor(), self.Sirali([self.KOTU]), deneme=2, yedek=True)
        self.assertEqual((s.durum, s.kaynak, s.deneme), ("YEDEK", "yedek", 2))
        self.assertTrue(s.metin)
        self.assertEqual(cikti_denetle(s.metin, len(rapor().kaynaklar)), [])
        self.assertIn("500 mg", s.ham_metin)                      # model çıktısı denetim kaydında

    def test_yedek_kapaliysa_engellenir_ve_metin_gosterilmez(self):
        s = ozet_uret(rapor(), self.Sirali([self.KOTU]), deneme=2)
        self.assertEqual((s.durum, s.metin), ("ENGELLENDI", ""))

    def test_yedek_ozet_gecerli_tum_vakalarda_denetimi_gecer(self):
        ia, n = IsAkisi(), 0
        for v in json.loads((Path(__file__).resolve().parent.parent / "data" / "degerlendirme_vakalari.json")
                            .read_text(encoding="utf-8"))["vakalar"]:
            try:
                r = ia.calistir(v["giris"])
            except Exception:
                continue
            if r.renal is None:
                continue
            n += 1
            t = yedek_ozet(r)
            self.assertEqual(cikti_denetle(t, len(r.kaynaklar)) + sayisal_sadakat(t, r), [], (v["id"], t))
        self.assertGreaterEqual(n, 50)

    def test_olcum_dongusu_yedekli_52_vakada_gosterilen_ozet_gecmis_olur(self):
        import tempfile
        from unittest import mock
        import degerlendirme

        class Hep:
            def __init__(self, model, zaman_asimi=0):
                self.model = model

            def uret(self, istem, bicim=None):
                return "Dozu 500 mg olarak her 8 saatte bir verin [1]. Nihai değerlendirme uzmana aittir."

        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "data").mkdir()
            with mock.patch.object(degerlendirme, "KOK", Path(tmp)), mock.patch.object(degerlendirme, "OllamaIstemci", Hep):
                g = degerlendirme.llm_gercek_olc("x", deneme=2, yedek=True)
        d = g["durumlar"]
        self.assertEqual(d.get("GECTI", 0), 0)
        self.assertEqual(g["ilk_gecen"], 0)
        self.assertEqual(d["YEDEK"] + d.get("ATLANDI", 0) + d.get("EKSIK_ALAN", 0), 60)
        self.assertGreaterEqual(d["YEDEK"], 50)


class KaliteVeZamanAsimiTesti(unittest.TestCase):
    TEMIZ = "Böbrek işlevi azalmıştır [1]. Yöntemler arasında fark izlenmektedir [1]. Nihai değerlendirme uzmana aittir."
    BOZUK = "Böbrek işlevi azalmıştır [1]. Cockcroft-Gault denkleminin used olduğu belirtilmelidir [1]. Nihai değerlendirme uzmana aittir."
    TEKRAR = "Böbrek işlevi azalmıştır [1]. Böbrek işlevi azalmıştır [1]. Nihai değerlendirme uzmana aittir."

    class Sabit:
        model = "sahte"

        def __init__(self, cevap):
            self.cevap = cevap

        def uret(self, istem, bicim=None):
            return self.cevap

    class Hatali:
        model = "sahte"

        def uret(self, istem, bicim=None):
            raise LLMHatasi("zaman aşımı")

    def test_kalite_denetimi_bicim_bozukluklarini_yakalar(self):
        self.assertEqual(kalite_ihlalleri(self.TEMIZ), [])
        self.assertTrue(any("Yabancı" in i for i in kalite_ihlalleri(self.BOZUK)))
        self.assertIn("Tekrarlanan cümle", kalite_ihlalleri(self.TEKRAR))

    def test_kalite_varsayilan_kapali_acikken_engeller(self):
        self.assertEqual(ozet_uret(rapor(), self.Sabit(self.BOZUK)).durum, "GECTI")                 # kapalı: eski davranış
        s = ozet_uret(rapor(), self.Sabit(self.BOZUK), kalite=True)
        self.assertEqual(s.durum, "ENGELLENDI")
        self.assertTrue(any("Yabancı" in i for i in s.ihlaller))

    def test_zaman_asimi_yedek_ozete_duser_ve_nedeni_ayrilir(self):
        s = ozet_uret(rapor(), self.Hatali(), yedek=True)
        self.assertEqual((s.durum, s.kaynak, s.yedek_nedeni), ("YEDEK", "yedek", "ulasilamadi"))
        self.assertEqual(cikti_denetle(s.metin, len(rapor().kaynaklar)), [])
        self.assertEqual(ozet_uret(rapor(), self.Hatali()).durum, "ULASILAMADI")                   # yedek kapalıyken eski davranış

    def test_engelleme_yedegi_nedeni_engellendi(self):
        s = ozet_uret(rapor(), self.Sabit("Dozu 500 mg olarak verin [1]. Nihai değerlendirme uzmana aittir."), yedek=True)
        self.assertEqual((s.durum, s.yedek_nedeni), ("YEDEK", "engellendi"))


if __name__ == "__main__":
    unittest.main()
