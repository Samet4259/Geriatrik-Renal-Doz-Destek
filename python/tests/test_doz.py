"""Doz bandı, 60 vakalık referans uyumu, LLM denetim cümleleri, klinik RAG sorusu ve veri senkron testleri."""
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
REPO = KOK.parent
sys.path.insert(0, str(KOK))

from geriatrik_renal import doz  # noqa: E402
from geriatrik_renal.is_akisi import IsAkisi  # noqa: E402
from geriatrik_renal.kaynak import KaynakHavuzu  # noqa: E402
from geriatrik_renal.llm import cikti_denetle  # noqa: E402

V = json.loads((REPO / "testler" / "ortak_vektorler.json").read_text(encoding="utf-8"))
VAKALAR = json.loads((KOK / "data" / "degerlendirme_vakalari.json").read_text(encoding="utf-8"))
ANAHTAR = json.loads((KOK / "data" / "referans_anahtari.json").read_text(encoding="utf-8"))
TABLOLAR = doz.tablolari_yukle()


def _ozet(nesne):
    return hashlib.sha256(json.dumps(nesne, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


class IlacAdiVeBantTesti(unittest.TestCase):
    def test_ilac_adi_eslestirme(self):
        for v in V["ilac_adi"]:
            with self.subTest(v["ad"]):
                durum, anahtar = doz.ilac_bul(v["ad"], TABLOLAR)
                self.assertEqual(durum, v["durum"])
                if v["anahtar"]:
                    self.assertEqual(anahtar, v["anahtar"])

    def test_bant_sinirlari(self):
        for v in V["bant_siniri"]:
            with self.subTest(f"{v['ilac']} {v['klerens']}"):
                self.assertEqual(doz.bant_sec(TABLOLAR[v["ilac"]], v["klerens"])["etiket"], v["beklenen"])


class ReferansUyumuTesti(unittest.TestCase):
    """60 vaka: sistem çıktısı, paket kodundan bağımsız üretilen referans anahtarıyla karşılaştırılır."""

    @classmethod
    def setUpClass(cls):
        cls.ia = IsAkisi()
        cls.ref = {k["id"]: k for k in ANAHTAR["kayitlar"]}

    def sistem(self, giris):
        try:
            r = self.ia.calistir(giris)
        except Exception:      # eksik zorunlu alan -> sistem geri çekilir
            return None
        return r.doz_referansi if r.renal else None

    def test_60_vaka(self):
        self.assertEqual(len(VAKALAR["vakalar"]), 60)
        for v in VAKALAR["vakalar"]:
            with self.subTest(f"{v['id']} {v['katman']}"):
                d, k = self.sistem(v["giris"]), self.ref[v["id"]]
                gosterdi = bool(d and d.get("durum") == "VAR")
                self.assertEqual(gosterdi, k["beklenen"] == "BAND_GOSTER", f"{k['beklenen']} {k.get('neden')}")
                if gosterdi:
                    self.assertEqual(d["band"], k["beklenen_band"])
                    self.assertEqual(d["uzman_karari"], k["uzman_karari"])

    def test_hoca_ornegi_obez_hasta(self):
        d = self.sistem(dict(yas=80, cinsiyet="E", kilo_kg=100, boy_cm=170, serum_kreatinin_mgdl=1.2, ilac="Sefepim"))
        self.assertEqual((round(d["cg_gercek"]), round(d["cg_birincil"])), (69, 55))
        self.assertEqual((d["band"], d["band_gercek_kilo"], d["uzman_karari"]), ("30–60 mL/dk", "> 60 mL/dk", True))

    def test_boy_yoksa_egfr_banda_girmez(self):
        d = self.sistem(dict(yas=72, cinsiyet="E", kilo_kg=95, serum_kreatinin_mgdl=1.5, ilac="Meropenem"))
        self.assertEqual(d["band"], "> 50 mL/dk")
        self.assertFalse(d["dusuk_band_farkli"])

    def test_referans_kilidi(self):
        """Vaka veya anahtar dosyası sessizce değiştirilirse test kırılır (yeniden üretmek bilinçli bir adımdır)."""
        self.assertEqual(ANAHTAR["vaka_sha256"], _ozet(VAKALAR["vakalar"]))
        self.assertEqual(ANAHTAR["anahtar_sha256"], _ozet(ANAHTAR["kayitlar"]))

    def test_referans_yeniden_uretilebilir(self):
        spec = importlib.util.spec_from_file_location("referans_uret", KOK / "referans_uret.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual([mod.referans(v) for v in VAKALAR["vakalar"]], ANAHTAR["kayitlar"])


class LlmDenetimVektorTesti(unittest.TestCase):
    def test_dolayli_doz_cumleleri_engellenir(self):
        for t in V["llm_denetim"]["engellenmeli"]:
            with self.subTest(t[:50]):
                self.assertTrue(any("Doz" in x for x in cikti_denetle(t, 1)), cikti_denetle(t, 1))

    def test_guvenli_cumleler_gecer(self):
        for t in V["llm_denetim"]["gecmeli"]:
            with self.subTest(t[:50]):
                self.assertEqual(cikti_denetle(t, 1), [])


class KlinikRagTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = KaynakHavuzu(KOK / "data" / "kaynaklar.json")
        cls.set = json.loads((KOK / "tests" / "rag_klinik_testseti.json").read_text(encoding="utf-8"))

    def test_beklenen_idler_havuzda_var(self):
        ids = {b.id for b in self.h.belgeler}
        for s in self.set["sorular"]:
            self.assertTrue(set(s["beklenen"]) <= ids, s["soru"])

    def test_isabet_orani(self):
        """Ölçülen: 12/13 (bkz. DEGERLENDIRME_SONUCLARI.md). Eşik, test geçsin diye ayarlanmamıştır."""
        isabet = sum(any(x.id in s["beklenen"] for x in self.h.ara(s["soru"], k=3)) for s in self.set["sorular"])
        self.assertGreaterEqual(isabet, 11)

    def test_ilgisiz_sorularda_kaynak_uydurulmaz(self):
        for q in self.set["ilgisiz"]:
            self.assertEqual(self.h.ara(q), [], q)

    def test_ilaca_ozgu_pasaj_ilac_icin_zorunludur(self):
        r = IsAkisi().calistir(dict(yas=80, cinsiyet="K", kilo_kg=60, serum_kreatinin_mgdl=1.2, ilac="meropenem"))
        ids = [q.id for q in r.kaynaklar]
        self.assertIn("etiket-meropenem-bantlar", ids)
        self.assertEqual(r.kaynaklar[0].tur, "etiket")


class VeriSenkronTesti(unittest.TestCase):
    def test_uretilen_dosyalar_guncel(self):
        spec = importlib.util.spec_from_file_location("build_data", REPO / "tools" / "build_data.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual((REPO / "data_web.js").read_text(encoding="utf-8"), mod.web_verisi(),
                         "data_web.js güncel değil: 'python tools/build_data.py' çalıştırın.")
        self.assertEqual((KOK / "data" / "etiket_parcalari.json").read_text(encoding="utf-8"), mod.etiket_json(),
                         "etiket_parcalari.json güncel değil: 'python tools/build_data.py' çalıştırın.")


if __name__ == "__main__":
    unittest.main()
