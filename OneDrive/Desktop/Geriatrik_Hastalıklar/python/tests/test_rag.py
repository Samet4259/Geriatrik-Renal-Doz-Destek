import json
import unittest
from pathlib import Path

from geriatrik_renal.kaynak import ESIK, KaynakHavuzu

VERI = Path(__file__).resolve().parent.parent / "data" / "kaynaklar.json"
SET = json.loads((Path(__file__).resolve().parent / "rag_testseti.json").read_text(encoding="utf-8"))


class RagTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = KaynakHavuzu(VERI)

    def test_alakasiz_sorgular_bos_doner(self):
        for soru in SET["alakasiz"]:
            self.assertEqual(self.h.ara(soru, k=4), [], soru)

    def test_alakali_sorgularda_beklenen_kaynak_ilk_4te(self):
        for kayit in SET["alakali"]:
            idler = [x.id for x in self.h.ara(kayit["soru"], k=4)]
            self.assertTrue(set(idler) & set(kayit["beklenen"]), kayit["soru"])

    def test_esik_alti_parca_getirilmez(self):
        for kayit in SET["alakali"]:
            for x in self.h.ara(kayit["soru"], k=14):
                self.assertGreaterEqual(x.skor, ESIK)

    def test_k_siniri(self):
        self.assertLessEqual(len(self.h.ara("sağlıkta RAG derleme", k=2)), 2)

    def test_ilaca_ozgu_kaynak_benzerlikten_bagimsiz_gelir(self):
        r = self.h.ara("pizza tarifi", k=4, zorunlu_idler=["rybak2020"])
        self.assertEqual([x.id for x in r], ["rybak2020"])
        self.assertTrue(r[0].ilac_eslesmesi)

    def test_skor_ham_benzerliktir_bonus_icermez(self):
        r = self.h.ara("pizza tarifi", k=4, zorunlu_idler=["rybak2020"])
        self.assertLess(r[0].skor, 0.5)


if __name__ == "__main__":
    unittest.main()
