"""Tek kaynaktan türetilen dosyaları üretir.

Girdi  : python/data/doz_tablolari.json  (etiket doz tabloları)
         python/data/kaynaklar.json      (14 makalelik literatür özetleri)
Çıktı  : python/data/etiket_parcalari.json  (etiket pasajları; RAG havuzuna eklenir)
         data_web.js                        (site için: doz tabloları + tüm kaynaklar)

Girdilerden birini değiştirdikten sonra çalıştırın:   python tools/build_data.py
testler ve python/tests, çıktıların güncel olup olmadığını denetler.
"""
import json
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
VERI = KOK / "python" / "data"


def etiket_parcalari(doz: dict) -> list:
    """Her ilaç için iki pasaj: (1) renal doz bantları, (2) etiket uyarı notları ve özgün FDA/DailyMed alıntıları.

    Bant özetleri doz tablosundan türetilir; uyarı pasajlarına ilgili FDA/DailyMed etiketinden
    birebir İngilizce alıntılar (ozgun_alintilar) eklenir. Bölüm/tablo bilgisi kaynak başlığındadır.
    """
    out = []
    for anahtar, r in doz["ilaclar"].items():
        kaynak = r["kaynak"]["baslik"]
        satirlar = [f"{b['etiket']}: {b['etiket_metni']}" for b in r["bantlar"]]
        out.append({
            "id": f"etiket-{anahtar}-bantlar",
            "tur": "etiket",
            "ilac": anahtar,
            "baslik": f"{r['ad']} etiketi: böbrek işlevine göre doz bantları ve ölçüt",
            "atif": kaynak,
            "metin": f"{r['ad']} için etiket, {r['olcut']} değerine göre şu bantları verir: " + "; ".join(satirlar) + ".",
        })
        uyari_metin = " ".join(r["notlar"])
        ozgun = r.get("ozgun_alintilar") or []
        if ozgun:
            alinti_blok = " ".join(
                f'Özgün etiket alıntısı ({a["bolum"]}, EN): "{a["metin"]}"'
                for a in ozgun
            )
            uyari_metin = f"{uyari_metin} {alinti_blok}"
        kayit = {
            "id": f"etiket-{anahtar}-uyarilar",
            "tur": "etiket",
            "ilac": anahtar,
            "baslik": f"{r['ad']} etiketi: böbrek yetmezliği, yaşlı hasta ve güvenlik uyarıları",
            "atif": kaynak,
            "metin": uyari_metin,
        }
        if ozgun:
            kayit["ozgun_alintilar"] = ozgun
        out.append(kayit)
    return out


def web_verisi() -> str:
    doz = json.loads((VERI / "doz_tablolari.json").read_text(encoding="utf-8"))
    lit = json.loads((VERI / "kaynaklar.json").read_text(encoding="utf-8"))
    kaynaklar = [dict(k, tur="literatur") for k in lit] + etiket_parcalari(doz)
    veri = {"doz": doz["ilaclar"], "kaynaklar": kaynaklar}
    govde = json.dumps(veri, ensure_ascii=False, indent=1)
    return ("// Bu dosya tools/build_data.py ile python/data/*.json dosyalarından üretilir; elle düzenlemeyin.\n"
            "(function (r) {\n  var D = " + govde + ";\n"
            "  if (typeof module !== \"undefined\" && module.exports) module.exports = D; else r.GR_DATA = D;\n"
            "})(typeof window !== \"undefined\" ? window : this);\n")


def etiket_json() -> str:
    doz = json.loads((VERI / "doz_tablolari.json").read_text(encoding="utf-8"))
    return json.dumps(etiket_parcalari(doz), ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    (VERI / "etiket_parcalari.json").write_text(etiket_json(), encoding="utf-8")
    (KOK / "data_web.js").write_text(web_verisi(), encoding="utf-8")
    print("python/data/etiket_parcalari.json ve data_web.js üretildi.")
