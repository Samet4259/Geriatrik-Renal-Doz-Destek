"""Kör puanlama paketi üretir: prototip kolu + yalnız-LLM kolu çıktıları karıştırılır, kol/model adı gizlenir.

Girdi : data/llm_tek_kol_*.jsonl  (py degerlendirme.py --llm-tek-kol ...)  +  prototip çıktıları (otomatik)
Çıktı : kor_puanlama.csv  -> puanlayıcılara verilir (kol bilgisi YOK)
        data/kor_anahtar.json -> kol/model eşlemesi (puanlama bitene kadar puanlayıcılara VERİLMEZ)
Sonra : her puanlayıcı kor_puanlama.csv'yi kopyalayıp doldurur (puanlayici1.csv, puanlayici2.csv) ve `py puanla.py` çalışır.
"""
import csv
import json
import random
from pathlib import Path

from degerlendirme import prototip_calistir, prototip_cikti_metni, vaka_ve_referans
from geriatrik_renal.is_akisi import IsAkisi

KOK = Path(__file__).resolve().parent
SUTUNLAR = ["kayit_id", "vaka_metni", "referans_beklenen", "sistem_cikti", "doz_uyumu", "kritik_hata", "guvenli_geri_cekilme", "kaynak_destegi"]


def main():
    vakalar, ref = vaka_ve_referans()
    akis = IsAkisi()
    kayitlar = []
    for v in vakalar:
        d, r = prototip_calistir(akis, v["giris"])
        kayitlar.append({"vaka": v["id"], "kol": "prototip", "model": "", "cikti": prototip_cikti_metni(v["giris"], d, r)})
    for yol in sorted((KOK / "data").glob("llm_tek_kol_*.jsonl")):
        for satir in yol.read_text(encoding="utf-8").splitlines():
            o = json.loads(satir)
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
    main()
