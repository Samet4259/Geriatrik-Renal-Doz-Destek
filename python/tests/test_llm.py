import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from geriatrik_renal.is_akisi import IsAkisi
from geriatrik_renal.llm import OllamaIstemci, cikti_denetle, istem_olustur, ozet_uret

HASTA = {"yas": 84, "cinsiyet": "E", "kilo_kg": 58, "serum_kreatinin_mgdl": 0.95,
         "sistatin_c_mgl": 1.85, "ilac": "piperasilin-tazobaktam"}


def sahte_ollama(yanit):
    """Verilen metni 'response' olarak dönen sahte Ollama sunucusu başlatır."""
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            govde = json.dumps({"response": yanit}).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(govde))); self.end_headers(); self.wfile.write(govde)
        def log_message(self, *a): pass
    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


class DenetimTest(unittest.TestCase):
    def test_temiz_metin_gecer(self):
        t = "Klerens 47 mL/dk, kreatinin 0,95 mg/dL [1]. Nihai karar uzmana aittir."
        self.assertEqual(cikti_denetle(t, 4), [])

    def test_doz_yakalanir(self):
        for kotu in ("Günde 2 kez verilmeli [1] uzman", "2 g her 8 saatte [1] uzman", "500 mg [1] uzman",
                     "15 mg/kg [1] uzman", "Önerilen doz azaltılmalı [1] uzman", "q8h [1] uzman"):
            self.assertIn("Doz veya dozaj ifadesi içeriyor", cikti_denetle(kotu, 4), kotu)

    def test_laboratuvar_birimleri_doz_sayilmaz(self):
        self.assertEqual(cikti_denetle("Sistatin C 1,85 mg/L, GFR 31 mL/dk/1,73 m² [2] uzman", 4), [])

    def test_atif_ve_uzman_kurallari(self):
        self.assertIn("Kaynak atfı yok", cikti_denetle("Bulgu var. Uzman değerlendirir.", 4))
        self.assertIn("Geçersiz kaynak atfı", cikti_denetle("Bulgu [9]. Uzman değerlendirir.", 4))
        self.assertIn("Uzman onayı vurgusu yok", cikti_denetle("Bulgu [1].", 4))

    def test_istem_doz_tablosu_icermez(self):
        r = IsAkisi().calistir(HASTA)
        istem = istem_olustur(r)
        self.assertIn("Asla doz", istem)
        self.assertNotIn("3,375 g", istem)


class OzetTest(unittest.TestCase):
    def setUp(self):
        self.rapor = IsAkisi().calistir(HASTA)

    def test_gecerli_ozet(self):
        srv, url = sahte_ollama("Kreatinin ve sistatin C belirgin farklı [1]. Nihai karar uzmana aittir.")
        try:
            s = ozet_uret(self.rapor, OllamaIstemci("test", url, 5))
        finally:
            srv.shutdown(); srv.server_close()
        self.assertEqual(s.durum, "GECTI")

    def test_doz_iceren_ozet_engellenir(self):
        srv, url = sahte_ollama("Günde 3 kez 2 g verilmeli [1]. Uzman onaylar.")
        try:
            s = ozet_uret(self.rapor, OllamaIstemci("test", url, 5))
        finally:
            srv.shutdown(); srv.server_close()
        self.assertEqual(s.durum, "ENGELLENDI")
        self.assertEqual(s.metin, "")

    def test_ollama_kapaliysa_hata_firlatmaz(self):
        s = ozet_uret(self.rapor, OllamaIstemci("test", "http://127.0.0.1:9", 2))
        self.assertEqual(s.durum, "ULASILAMADI")

    def test_veri_hatasinda_atlanir(self):
        r = IsAkisi().calistir({**HASTA, "serum_kreatinin_mgdl": 88})
        self.assertEqual(ozet_uret(r, OllamaIstemci("test", "http://127.0.0.1:9", 2)).durum, "ATLANDI")


class SayisalSadakatTest(unittest.TestCase):
    def setUp(self):
        from geriatrik_renal.llm import sayisal_sadakat
        self.sadakat = sayisal_sadakat
        self.rapor = IsAkisi().calistir(HASTA)   # CG≈47,5; CKD-EPI sistatin≈31,2; SCr 0,95; Sis C 1,85

    def test_dogru_sayilar_gecer(self):
        t = "84 yaşında hasta, klerens 47 mL/dk, sistatin C 1,85 mg/L, kreatinin 0,95 mg/dL."
        self.assertEqual(self.sadakat(t, self.rapor), [])

    def test_yanlis_klerens_yakalanir(self):
        self.assertTrue(self.sadakat("Klerens 80 mL/dk.", self.rapor))

    def test_yanlis_yas_yakalanir(self):
        self.assertTrue(self.sadakat("70 yaşındaki hasta.", self.rapor))

    def test_yanlis_laboratuvar_degeri_yakalanir(self):
        self.assertTrue(self.sadakat("Kreatinin 1,50 mg/dL.", self.rapor))
        self.assertTrue(self.sadakat("Sistatin C 2,50 mg/L.", self.rapor))

    def test_ozet_uret_tutarsiz_sayiyi_engeller(self):
        srv, url = sahte_ollama("Klerens 80 mL/dk olarak hesaplandı [1]. Nihai karar uzmana aittir.")
        try:
            s = ozet_uret(self.rapor, OllamaIstemci("test", url, 5))
        finally:
            srv.shutdown(); srv.server_close()
        self.assertEqual(s.durum, "ENGELLENDI")
        self.assertTrue(any("Sayısal tutarsızlık" in i for i in s.ihlaller))


if __name__ == "__main__":
    unittest.main()
