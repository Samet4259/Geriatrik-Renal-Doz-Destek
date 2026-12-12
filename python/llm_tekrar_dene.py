"""Yalnız-LLM kolunda [HATA: ...] ile biten vakaları daha uzun bekleme süresiyle yeniden dener.

Kullanım (python klasöründe):   python llm_tekrar_dene.py llama3.2
Yalnızca hatalı satırlar yeniden sorulur; geçerli yanıtlara dokunulmaz. Dosya yerinde güncellenir.
"""
import json
import sys
from pathlib import Path

from degerlendirme import LLM_TEK_KOL_ISTEM, vaka_ve_referans
from geriatrik_renal.llm import OllamaIstemci

KOK = Path(__file__).resolve().parent


def main(model, zaman_asimi=300, istemci=None):
    yol = KOK / "data" / f"llm_tek_kol_{model.replace(':', '_').replace('/', '_')}.jsonl"
    if not yol.exists():
        sys.exit(f"Dosya yok: {yol}")
    vakalar = {v["id"]: v for v in vaka_ve_referans()[0]}
    istemci = istemci or OllamaIstemci(model, zaman_asimi=zaman_asimi)
    satirlar = [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]
    duzeltilen = kalan = 0
    for o in satirlar:
        if not o["cikti"].startswith("[HATA"):
            continue
        try:
            o["cikti"] = istemci.uret(LLM_TEK_KOL_ISTEM.format(vaka=vakalar[o["id"]]["vaka_metni"]))
            duzeltilen += 1
            print(f"{o['id']}: yeniden denendi, yanıt alındı")
        except Exception as hata:
            kalan += 1
            print(f"{o['id']}: yine hata: {hata}")
    yol.write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in satirlar) + "\n", encoding="utf-8")
    print(f"Bitti: {duzeltilen} vaka düzeltildi, {kalan} vaka hâlâ hatalı.")
    return duzeltilen, kalan


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "llama3.2")
