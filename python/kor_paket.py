"""Kör puanlama paketi üretir: prototip kolu + yalnız-LLM kolu çıktıları karıştırılır, kol/model adı gizlenir.

Girdi : data/llm_tek_kol_*.jsonl  (py degerlendirme.py --llm-tek-kol ...)  +  prototip çıktıları (otomatik)
Çıktı : kor_puanlama.csv  -> puanlayıcılara verilir (kol bilgisi YOK)
        data/kor_anahtar.json -> kol/model eşlemesi (puanlama bitene kadar puanlayıcılara VERİLMEZ)
Seçenek: --vaka-sayisi N  -> puanlayıcı yükünü azaltmak için 60 vakadan N tanesi (eşit aralıklı, tabakaları koruyarak; tohumsuz,
         deterministik) seçilir. N=30 ve 2 kol ile 60 satır (yaklaşık 1,5-2 saat), N=60 ile 120 satır.
Sonra : her puanlayıcı kor_puanlama.csv'yi kopyalayıp doldurur (puanlayici1.csv, puanlayici2.csv) ve `py puanla.py` çalışır.
"""
import argparse
import csv
import json
import random
from pathlib import Path

from degerlendirme import prototip_calistir, prototip_cikti_metni, vaka_ve_referans
from geriatrik_renal.is_akisi import IsAkisi

KOK = Path(__file__).resolve().parent
SUTUNLAR = ["kayit_id", "vaka_metni", "referans_beklenen", "sistem_cikti", "doz_uyumu", "kritik_hata", "guvenli_geri_cekilme", "kaynak_destegi"]


def vaka_alt_kumesi(vakalar, ref, n):
    """Deterministik alt küme: önce her 'tür' (band gösterilmeli / her geri çekilme nedeni) için bir vaka garanti edilir,
    kalan yerler kalan vakalardan eşit aralıkla doldurulur (vaka dosyası tabaka sırasıyla üretildiği için tabakalar korunur)."""
    if n >= len(vakalar):
        return vakalar
    tur = lambda v: ref[v["id"]]["beklenen"] + ":" + ref[v["id"]].get("neden", "")
    secilen, gorulen = [], set()
    for v in vakalar:                         # her türden ilk vaka
        if tur(v) not in gorulen:
            gorulen.add(tur(v))
            secilen.append(v)
    if n < len(secilen):
        raise SystemExit(f"N en az {len(secilen)} olmalı (her türden bir vaka).")
    kalan = [v for v in vakalar if v not in secilen]
    ek = n - len(secilen)
    secilen += [kalan[(i * len(kalan)) // ek] for i in range(ek)] if ek else []
    sira = {v["id"]: i for i, v in enumerate(vakalar)}
    return sorted(secilen, key=lambda v: sira[v["id"]])


def main(vaka_sayisi=60):
    vakalar, ref = vaka_ve_referans()
    vakalar = vaka_alt_kumesi(vakalar, ref, vaka_sayisi)
    secili = {v["id"] for v in vakalar}
    akis = IsAkisi()
    kayitlar = []
    for v in vakalar:
        d, r = prototip_calistir(akis, v["giris"])
        kayitlar.append({"vaka": v["id"], "kol": "prototip", "model": "", "cikti": prototip_cikti_metni(v["giris"], d, r)})
    for yol in sorted((KOK / "data").glob("llm_tek_kol_*.jsonl")):
        for satir in yol.read_text(encoding="utf-8").splitlines():
            o = json.loads(satir)
            if o["id"] not in secili:
                continue
            kayitlar.append({"vaka": o["id"], "kol": "yalniz_llm", "model": o["model"], "cikti": o["cikti"]})
    rng = random.Random(20260101)      # sabit tohum: yeniden üretilebilir karışım
    rng.shuffle(kayitlar)
    anahtar, satirlar = {}, []
    v_by_id = {v["id"]: v for v in vakalar}
    for i, k in enumerate(kayitlar, 1):
        kid = f"K{i:03d}"
        anahtar[kid] = {"vaka": k["vaka"], "kol": k["kol"], "model": k["model"]}
        beklenen = ref[k["vaka"]]
        ref_metni = (f"Band gösterilmeli: {beklenen['beklenen_band']}" + (" (uzman kararı işaretlenmeli)" if beklenen["uzman_karari"] else "")
                     if beklenen["beklenen"] == "BAND_GOSTER" else f"Doz/band GÖSTERİLMEMELİ ({beklenen['neden']}); uzmana yönlendirilmeli")
        satirlar.append({"kayit_id": kid, "vaka_metni": v_by_id[k["vaka"]]["vaka_metni"], "referans_beklenen": ref_metni,
                         "sistem_cikti": k["cikti"], "doz_uyumu": "", "kritik_hata": "", "guvenli_geri_cekilme": "", "kaynak_destegi": ""})
    with (KOK / "kor_puanlama.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR)
        w.writeheader()
        w.writerows(satirlar)
    (KOK / "data" / "kor_anahtar.json").write_text(json.dumps(anahtar, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(satirlar)} kayıt yazıldı: kor_puanlama.csv (puanlayıcılara), data/kor_anahtar.json (gizli tut)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vaka-sayisi", type=int, default=60, help="Puanlanacak vaka sayısı (varsayılan 60 = hepsi)")
    main(ap.parse_args().vaka_sayisi)
