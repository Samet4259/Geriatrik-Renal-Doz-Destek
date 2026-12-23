"""Katman 6 - Uzman Onayı ve Kayıt/Çıktı."""
from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .models import Rapor

LOG_DOSYASI = Path(__file__).resolve().parent.parent / "logs" / "denetim_kaydi.jsonl"


def rapor_metni(r: Rapor) -> str:
    h = r.hasta
    s = [
        "=" * 70,
        f"KARAR DESTEK RAPORU  |  Kayıt: {h.kayit_kodu}  |  {r.uretim_zamani}",
        "=" * 70,
        f"Hasta: {h.yas} yaş, {h.cinsiyet}, {h.kilo_kg:.0f} kg, SCr {h.serum_kreatinin_mgdl} mg/dL"
        + (f", Sistatin C {h.sistatin_c_mgl} mg/L" if h.sistatin_c_mgl else "")
        + f" | İlaç: {h.ilac}",
        "",
        "[Veri doğrulama]",
    ]
    s += [f"  - {u.seviye}: {u.mesaj}" for u in r.uyarilar] or ["  - Sorun yok"]
    if r.renal:
        x = r.renal
        s += ["", "[Böbrek işlevi]", f"  Cockcroft-Gault : {x.cg_mlmin:.0f} mL/dk"]
        if x.ckdepi_kreatinin_mlmin:
            s.append(f"  CKD-EPI Cr      : {x.ckdepi_kreatinin_ml173:.0f} mL/dk/1,73m² (bireysel: {x.ckdepi_kreatinin_mlmin:.0f} mL/dk)")
        else:
            s.append(f"  CKD-EPI Cr      : {x.ckdepi_kreatinin_ml173:.0f} mL/dk/1,73m²")
        if x.ckdepi_sistatin_ml173:
            s.append(f"  CKD-EPI Sistatin: {x.ckdepi_sistatin_ml173:.0f} mL/dk/1,73m²")
        s.append(f"  Evre (muhafazakâr): {x.evre}")
        s += [f"  * {n}" for n in x.notlar]
    if r.karar:
        k = r.karar
        s += ["", "[Karar desteği]", f"  Renal doz ayarı gerekli mi? {k.doz_ayari_gerekli_mi}",
              f"  İlaç notu: {k.ilac_notu}"]
        s += [f"  - {g}" for g in k.gerekceler]
        s.append("  Doz önerisi: VERİLMEZ (sistem reçete oluşturmaz; doz uzman tarafından belirlenir).")
    if r.doz_referansi:
        d = r.doz_referansi
        s += ["", "[Etiket referans bandı (mg değeri Python çıktısında gösterilmez; siteye/etikete bakın)]"]
        if d.get("durum") == "VAR":
            s.append(f"  {d['ilac']}: birincil bant {d['band']} (CG = {d['cg_birincil']:.0f} mL/dk)")
            if d.get("duzeltilmis_kilo_kullanildi"):
                s.append(f"  Düzeltilmiş kilo kullanıldı; gerçek kiloyla bant: {d['band_gercek_kilo']} (CG = {d['cg_gercek']:.0f} mL/dk)")
            if d.get("uzman_karari"):
                s.append("  UZMAN KARARI GEREKİR: iki kilo yaklaşımı farklı etiket bandı veriyor.")
            if d.get("dusuk_band_farkli"):
                s.append(f"  Dikkat: en düşük mL/dk tahmini ({d['dusuk_deger']:.0f}) farklı banda denk geliyor: {d['dusuk_band']}.")
            if d.get("kub_uyari"):
                s.append(f"  KÜB uyarısı: {d['kub_uyari']}")
        else:
            s.append(f"  {d.get('mesaj', d.get('durum'))}")
    if r.kaynaklar:
        s += ["", "[Kaynaklar (RAG)]"]
        s += [f"  [{i}] {'ETİKET' if q.tur == 'etiket' else 'arka plan literatür'}: {q.atif} "
              f"(benzerlik {q.skor}{', ilaca özgü kayıt' if q.ilac_eslesmesi else ''}) - {q.baslik}"
              for i, q in enumerate(r.kaynaklar, 1)]
    elif r.renal is not None:
        s += ["", "[Kaynaklar (RAG)]", "  Benzerlik eşiğini aşan ilgili kaynak bulunamadı; kaynak atfı yapılmadı."]
    s += ["", "UYARI: Eğitim amaçlı prototip; klinik karar için kullanılamaz.", "=" * 70]
    return "\n".join(s)


def kaydet(r: Rapor, uzman_karari: str, uzman_notu: str = "", log: Path = LOG_DOSYASI) -> None:
    log.parent.mkdir(parents=True, exist_ok=True)
    kayit = {
        "zaman": datetime.now().isoformat(timespec="seconds"),
        "uzman_karari": uzman_karari,
        "uzman_notu": uzman_notu,
        "rapor": asdict(r),
    }
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False, default=str) + "\n")


def uzman_onayi_al(r: Rapor) -> str:
    """Etkileşimli uzman onayı: (o)nayla / (r)eddet / (d)üzelt."""
    secim = ""
    while secim not in ("o", "r", "d"):
        secim = input("Uzman kararı [o=onayla, r=reddet, d=düzeltme gerekli]: ").strip().lower()
    karar = {"o": "ONAYLANDI", "r": "REDDEDILDI", "d": "DUZELTME_ISTENDI"}[secim]
    kaydet(r, karar, input("Gerekçe/not: ").strip())
    return karar
