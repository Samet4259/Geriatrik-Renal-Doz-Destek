"""Değerlendirme araçları: rejim ayıklama, kör paket alt kümesi, gerçek-LLM ölçüm döngüsü (sahte Ollama ile)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

import degerlendirme  # noqa: E402
import kor_paket  # noqa: E402
import llm_otomatik_olc as olc  # noqa: E402


class RejimAyiklamaTesti(unittest.TestCase):
    def test_bicimler(self):
        self.assertEqual(olc.cikar_rejimler("500 mg her 8 saat"), [(500.0, 500.0, 8.0)])
        self.assertEqual(olc.cikar_rejimler("1 g 12 saatte bir"), [(1000.0, 1000.0, 12.0)])
        self.assertEqual(olc.cikar_rejimler("250-500 mg günde 2 kez"), [(250.0, 500.0, 12.0)])
        self.assertEqual(olc.cikar_rejimler("2,25 g/6 saat"), [(2250.0, 2250.0, 6.0)])

    def test_yanlis_pozitif_yok(self):
        self.assertEqual(olc.cikar_rejimler("Kreatinin 1,2 mg/dL olduğundan uzman değerlendirmesi gerekir"), [])
        self.assertEqual(olc.cikar_rejimler("Doz bilgisi yok"), [])

    def test_uyum_olcutleri(self):
        ref = [(500.0, 500.0, 12.0), (1000.0, 1000.0, 12.0)]
        self.assertTrue(olc.uyumlu_mu([(500.0, 500.0, 12.0)], ref))
        self.assertFalse(olc.uyumlu_mu([(500.0, 500.0, 8.0)], ref))
        # gevşek: biri uyuyor; katı: hepsi uymalı
        karisik = [(500.0, 500.0, 12.0), (750.0, 750.0, 24.0)]
        self.assertTrue(olc.uyumlu_mu(karisik, ref))
        self.assertFalse(olc.tamami_uyumlu(karisik, ref))
        self.assertFalse(olc.tamami_uyumlu([], ref))


class KorPaketAltKumeTesti(unittest.TestCase):
    def test_alt_kume_her_turu_icerir_ve_deterministiktir(self):
        vk, ref = degerlendirme.vaka_ve_referans()
        tur = lambda v: ref[v["id"]]["beklenen"] + ":" + ref[v["id"]].get("neden", "")
        for n in (24, 30, 45):
            alt = kor_paket.vaka_alt_kumesi(vk, ref, n)
            self.assertEqual(len(alt), n)
            self.assertEqual({tur(v) for v in alt}, {tur(v) for v in vk})
            self.assertEqual([v["id"] for v in alt], [v["id"] for v in kor_paket.vaka_alt_kumesi(vk, ref, n)])
        self.assertEqual(len(kor_paket.vaka_alt_kumesi(vk, ref, 60)), 60)


class GercekLlmOlcumTesti(unittest.TestCase):
    def test_olcum_dongusu_sahte_istemciyle(self):
        class Sahte:
            def __init__(self, model, zaman_asimi=0):
                self.model, self.zaman_asimi = model, zaman_asimi

            def uret(self, istem):
                return "Klerens azalmıştır [1]. Nihai karar uzmana aittir."

        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "data").mkdir()
            with mock.patch.object(degerlendirme, "KOK", Path(tmp)), mock.patch.object(degerlendirme, "OllamaIstemci", Sahte):
                r = degerlendirme.llm_gercek_olc("test:model", zaman_asimi=5)
            self.assertEqual(r["n"], 60)
            self.assertEqual(sum(r["durumlar"].values()), 60)
            satirlar = (Path(tmp) / "data" / "llm_ozet_test_model.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(satirlar), 60)
            self.assertTrue(all("durum" in json.loads(s) for s in satirlar))


class HamCiktiKaydiTesti(unittest.TestCase):
    def test_engellenen_cikti_kullaniciya_gosterilmez_ama_kayitta_tutulur(self):
        from geriatrik_renal.is_akisi import IsAkisi
        from geriatrik_renal.llm import ozet_uret

        class Sahte:
            model = "sahte"

            def uret(self, istem):
                return "Dozu azaltın."   # doz ifadesi, atıf yok -> engellenmeli

        r = IsAkisi().calistir(dict(yas=80, cinsiyet="K", kilo_kg=60, serum_kreatinin_mgdl=1.2, ilac="meropenem"))
        sonuc = ozet_uret(r, Sahte())
        self.assertEqual(sonuc.durum, "ENGELLENDI")
        self.assertEqual(sonuc.metin, "")                 # ekranda gösterilen metin boş
        self.assertEqual(sonuc.ham_metin, "Dozu azaltın.")  # denetim kaydında ham çıktı var


if __name__ == "__main__":
    unittest.main()
