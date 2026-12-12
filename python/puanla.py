"""Kör puanlama sonuçlarını kollara göre özetler (%95 Wilson GA) ve puanlayıcılar arası uyumu (Cohen kappa) hesaplar.

Kullanım:  py puanla.py puanlayici1.csv [puanlayici2.csv]
Sütun değerleri: E (evet) / H (hayır) / boş (uygulanamaz).  Tanımlar: PUANLAMA_REHBERI.md
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

from degerlendirme import oran_metni

KOK = Path(__file__).resolve().parent
OLCUTLER = ["doz_uyumu", "kritik_hata", "guvenli_geri_cekilme", "kaynak_destegi"]


def oku(yol):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        return {r["kayit_id"]: r for r in csv.DictReader(f)}


def kappa(a, b):
    """İki puanlayıcı için Cohen kappa (E/H)."""
    ortak = [(x, y) for x, y in zip(a, b) if x in "EH" and y in "EH" and x and y]
    n = len(ortak)
    if n == 0:
        return None
    po = sum(x == y for x, y in ortak) / n
    pe = sum((sum(x == c for x, _ in ortak) / n) * (sum(y == c for _, y in ortak) / n) for c in "EH")
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    anahtar = json.loads((KOK / "data" / "kor_anahtar.json").read_text(encoding="utf-8"))
    puanlar = [oku(y) for y in sys.argv[1:3]]
    for olcut in OLCUTLER:
        print(f"\n## {olcut}")
        kollar = defaultdict(lambda: [0, 0])
        for kid, bilgi in anahtar.items():
            deg = puanlar[0].get(kid, {}).get(olcut, "").strip().upper()
            if deg in ("E", "H"):
                ad = bilgi["kol"] + (f" ({bilgi['model']})" if bilgi["model"] else "")
                kollar[ad][1] += 1
                kollar[ad][0] += deg == "E"
        for ad, (k, n) in sorted(kollar.items()):
            print(f"- {ad}: {oran_metni(k, n)}")
        if len(puanlar) == 2:
            idler = sorted(anahtar)
            kp = kappa([puanlar[0].get(i, {}).get(olcut, "").strip().upper() for i in idler],
                       [puanlar[1].get(i, {}).get(olcut, "").strip().upper() for i in idler])
            print("- Cohen kappa (puanlayıcılar arası):", "hesaplanamadı" if kp is None else f"{kp:.2f}")


if __name__ == "__main__":
    main()
