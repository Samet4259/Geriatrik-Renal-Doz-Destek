"""Geriatrik renal antibiyotik doz karar destek prototipi - komut satırı.

Kullanım:
  python main.py --demo                 # örnek hastalarla çalıştır
  python main.py --dosya hasta.json     # kimliksiz hasta JSON dosyası
  python main.py --demo --uzman         # uzman onayı istemeyle (etkileşimli)
"""
import argparse
import json
from pathlib import Path

from geriatrik_renal.is_akisi import IsAkisi
from geriatrik_renal.llm import OllamaIstemci, ozet_uret
from geriatrik_renal.uzman import kaydet, rapor_metni, uzman_onayi_al

DEMO = [
    {"yas": 82, "cinsiyet": "K", "kilo_kg": 48, "boy_cm": 158, "serum_kreatinin_mgdl": 0.8,
     "sistatin_c_mgl": 1.6, "ilac": "sefepim"},
    {"yas": 74, "cinsiyet": "E", "kilo_kg": 78, "boy_cm": 172, "serum_kreatinin_mgdl": 1.4,
     "ilac": "vankomisin"},
    {"yas": 70, "cinsiyet": "E", "kilo_kg": 80, "boy_cm": 175, "serum_kreatinin_mgdl": 0.9,
     "ilac": "siprofloksasin"},
    {"yas": 77, "cinsiyet": "K", "kilo_kg": 60, "boy_cm": 160, "serum_kreatinin_mgdl": 1.1,
     "ilac": "bilinmeyen-ilac"},
]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--dosya", type=Path)
    ap.add_argument("--uzman", action="store_true", help="Uzman onayı iste ve kaydet")
    ap.add_argument("--llm", action="store_true", help="Yerel Ollama ile isteğe bağlı özet (doz yazamaz, çıktı denetlenir)")
    ap.add_argument("--yapilandirilmis", action="store_true", help="--llm ile: modelden JSON şemalı çıktı iste (atıf/uzman cümlesini sistem ekler)")
    ap.add_argument("--deneme", type=int, default=1, help="--llm ile: denetimi geçemezse en fazla kaç kez yeniden sorulsun")
    ap.add_argument("--kalite-denetimi", action="store_true", help="--llm ile: yabancı dil sözcüğü ve tekrarlanan cümleyi de ret nedeni say")
    ap.add_argument("--yedek-ozet", action="store_true", help="--llm ile: tüm denemeler engellenirse deterministik sistem özetini göster")
    ap.add_argument("--model", default="llama3.2", help="Ollama model adı")
    ap.add_argument("--ollama-url", default="http://localhost:11434")
    a = ap.parse_args()

    if a.dosya:
        veri = json.loads(a.dosya.read_text(encoding="utf-8"))
        hastalar = veri if isinstance(veri, list) else [veri]
    elif a.demo:
        hastalar = DEMO
    else:
        ap.error("--demo veya --dosya gerekli")

    koordinator = IsAkisi()
    for ham in hastalar:
        rapor = koordinator.calistir(ham)
        print(rapor_metni(rapor))
        if a.llm:
            sonuc = ozet_uret(rapor, OllamaIstemci(a.model, a.ollama_url), yapilandirilmis=a.yapilandirilmis,
                              deneme=a.deneme, yedek=a.yedek_ozet, kalite=a.kalite_denetimi)
            print(f"[Yapay zekâ özeti | model: {sonuc.model} | durum: {sonuc.durum}]")
            print(sonuc.metin if sonuc.durum in ("GECTI", "YEDEK") else "  " + sonuc.mesaj + (" İhlaller: " + "; ".join(sonuc.ihlaller) if sonuc.ihlaller else ""))
            if sonuc.durum == "GECTI":
                print("  (Yapay zekâ tarafından üretilmiştir; uzman doğrulaması gerekir.)")
            elif sonuc.durum == "YEDEK":
                print("  (LLM çıktısı denetimi geçemedi; bu metni sistem üretmiştir, yapay zekâ değildir.)")
            print()
        if a.uzman:
            uzman_onayi_al(rapor)
        else:
            kaydet(rapor, "UZMAN_INCELEMESI_BEKLIYOR")


if __name__ == "__main__":
    main()
