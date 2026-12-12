"""İsteğe bağlı LLM özeti (yerel Ollama).

Önemli kural: LLM doz YAZAMAZ. Üretilen metin denetlenir; doz, dozaj, geçersiz
kaynak atfı veya uzman vurgusu eksikliği varsa çıktı gösterilmez.
Sistem LLM olmadan da tam çalışır; bu modül yalnızca ek bir özet katmanıdır.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from .models import Rapor


class LLMHatasi(RuntimeError):
    """Ollama'ya ulaşılamadı veya beklenmeyen yanıt geldi."""


class OllamaIstemci:
    def __init__(self, model: str = "llama3.2", url: str = "http://localhost:11434", zaman_asimi: int = 90):
        self.model, self.url, self.zaman_asimi = model, url.rstrip("/"), zaman_asimi

    def uret(self, istem: str) -> str:
        govde = json.dumps({"model": self.model, "prompt": istem, "stream": False,
                            "options": {"temperature": 0.2}}).encode("utf-8")
        istek = urllib.request.Request(self.url + "/api/generate", data=govde, method="POST",
                                       headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(istek, timeout=self.zaman_asimi) as yanit:
                veri = json.loads(yanit.read().decode("utf-8"))
        except (urllib.error.URLError, OSError, TimeoutError) as hata:
            raise LLMHatasi(f"Ollama'ya ulaşılamadı ({self.url}): {hata}") from hata
        except json.JSONDecodeError as hata:
            raise LLMHatasi("Ollama geçersiz yanıt döndürdü.") from hata
        return str(veri.get("response", "")).strip()


_SAYI_KELIME = (r"(?:bir(?:er)?|iki(?:şer|ser)?|üç(?:er)?|uc(?:er)?|dört|dort|beş|bes|altı|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|kirk|elli|"
                r"yüz|yuz|bin|yarım|yarim)(?:\s+(?:bir|iki|üç|uc|dört|dort|beş|bes|altı|alti|yedi|sekiz|dokuz))?")

# --- Doz denetimi: LLM çıktısında bunlardan biri varsa metin reddedilir ----------------
_DOZ_DESENLERI = [re.compile(p, re.IGNORECASE) for p in (
    r"(?<![\w/])\d+(?:[.,]\d+)?\s*(?:mg|g|mcg|µg|ug|ml|iu)(?![\w/])",          # 500 mg, 2 g, 5 mL
    r"\d+(?:[.,]\d+)?\s*(?:mg|g|mcg|µg)\s*/\s*(?:kg|gün|gun|doz|saat)\b",      # 15 mg/kg
    r"\bg[uü]nde\s*\d+\s*(?:kez|defa|kere)\b",                                  # günde 2 kez
    r"\bher\s*\d+\s*saatte\b",                                                  # her 8 saatte
    r"\b\d+\s*saatte\s*bir\w*",                                                 # 12 saatte bir / bire
    r"\bq\d+h\b",                                                               # q8h
    r"önerilen doz|başlangıç dozu|idame doz|yükleme doz",
    r"\d+(?:[.,]\d+)?\s*(?:gram|miligram|mikrogram|mililitre|tablet|kapsül|kapsul|ampul|flakon|damla|ünite|unite)\b",
    _SAYI_KELIME + r"\s*(?:gram|g|miligram|mg|mikrogram|mcg|mililitre|ml|tablet|kapsül|kapsul|ampul|flakon|ünite|unite)\b",
    r"\bg[uü]nde\s*" + _SAYI_KELIME + r"\b",                                   # günde iki, günde bir kez
    r"\bher\s*" + _SAYI_KELIME + r"\s*saat",                                    # her sekiz saatte
    r"\b" + _SAYI_KELIME + r"\s*saatte\s*bir\w*",                              # on iki saatte bir / bire
    r"\bdoz(?:u|unu|aj[ıi]|aj[ıi]n[ıi]|\s+aral[ıi][ğg][ıi]n[ıi])\s+(?:azalt|d[üu][şs][üu]r|art[ıi]r|y[üu]kselt|uzat|k[ıi]salt|de[ğg]i[şs]tir|yar[ıi]ya)",
    r"\b(?:azalt[ıi]ln|d[üu][şs][üu]r[üu]ln|art[ıi]r[ıi]ln|uzat[ıi]ln|k[ıi]salt[ıi]ln)\w*\s+doz|\bdoz\s+(?:azalt|d[üu][şs][üu]r|art[ıi]r)\w*",
)]


# --- Dolaylı doz ve tedavi değişikliği denetimi -----------------------------------------
# Yasaklı kalıp listesi her zaman eksik kalır; bu yüzden cümle düzeyinde iki kural uygulanır
# (ASCII'ye indirgenmiş metin üzerinde; web sitesindeki core.js ile aynıdır):
#   1) Miktar/sıklık fiili (azalt-, düşür-, indir-, uzat-, kısalt-, artır-, çek-, yarıya ...) ile
#      doz/sıklık/aralık/miktar/ilaç/ilaç adı AYNI cümlede geçiyorsa engellenir.
#   2) Tedavi değiştirme fiili (kullanma-, tercih, yerine, geç-, değiştir-, başla-, durdur-, kes-, bırak-)
#      ile ilaç/antibiyotik/ilaç adı AYNI cümlede geçiyorsa engellenir.
_TR_ASCII = str.maketrans({"İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g",
                           "Ü": "u", "ü": "u", "Ö": "o", "ö": "o", "Ç": "c", "ç": "c"})
_ILAC_ADLARI = (r"meropenem|sefepim|cefepim|siprofloksasin|ciprofloksasin|vankomisin|vancomycin|piperasilin|"
                r"tazobaktam|tazocin|gentamisin|amikasin|nitrofurantoin|trimetoprim|sulfametoksazol|levofloksasin|"
                r"seftriakson|seftazidim|ertapenem|amoksisilin|klavulanat|ampisilin|sulbaktam|kolistin|"
                r"linezolid|teikoplanin|fosfomisin|siprofloksasin")
_DOZ_ISIMLERI = r"doz\w*|sikli\w*|aral[ikg]\w*|miktar\w*|gunluk|verilme\w*|uygulama\w*|saat\w*"
_ILAC_ISIMLERI = r"ilac\w*|antibiyoti[kg]\w*|tedavi\w*|" + _ILAC_ADLARI + r"\w*"
_MIKTAR_FIILLERI = (r"azalt\w*|dusur\w*|indir\w*|uzat\w*|kisalt\w*|arttir\w*|artir\w*|yukselt\w*|"
                    r"cek(?:in|ilmeli|ilmelidir|iniz)\b|yariya|yari\s*yariya|ikiye\s*katla\w*|"
                    r"sikla(?:s|st)\w*|seyrelt\w*|ayarla\w*|degistir\w*")
_DEGISTIRME_FIILLERI = (r"kullanma\w*|kullanilma\w*|tercih\w*|yerine|gec(?:in|ilmeli|ilmelidir|iniz)\b|degistir\w*|"
                        r"basla(?:y|n)\w*|durdur\w*|kes(?:in|ilmeli|ilmelidir|iniz)\b|birak\w*|sonlandir\w*|"
                        r"yerine\s+gec\w*|alternatif\w*")
_MIKTAR_KURALI = (re.compile(r"\b(?:" + _MIKTAR_FIILLERI + r")"), re.compile(r"\b(?:" + _DOZ_ISIMLERI + r"|" + _ILAC_ISIMLERI + r")"))
_DEGISTIRME_KURALI = (re.compile(r"\b(?:" + _DEGISTIRME_FIILLERI + r")"), re.compile(r"\b(?:" + _ILAC_ISIMLERI + r")"))
_CUMLE_BOL = re.compile(r"[.!?;\n]+")


def dolayli_doz_var_mi(metin: str) -> bool:
    for cumle in _CUMLE_BOL.split((metin or "").translate(_TR_ASCII).lower()):
        for fiil, isim in (_MIKTAR_KURALI, _DEGISTIRME_KURALI):
            if fiil.search(cumle) and isim.search(cumle):
                return True
    return False


def cikti_denetle(metin: str, kaynak_sayisi: int) -> list[str]:
    """İhlal listesi döndürür; boşsa metin güvenlidir."""
    ihlaller: list[str] = []
    t = (metin or "").strip()
    if not t:
        ihlaller.append("Boş çıktı")
    if len(t) > 1400:
        ihlaller.append("Çıktı çok uzun")
    if any(d.search(t) for d in _DOZ_DESENLERI) or dolayli_doz_var_mi(t):
        ihlaller.append("Doz veya dozaj ifadesi içeriyor")
    atiflar = [int(x) for x in re.findall(r"\[(\d+)\]", t)]
    if kaynak_sayisi > 0 and not atiflar:
        ihlaller.append("Kaynak atfı yok")
    if any(n < 1 or n > kaynak_sayisi for n in atiflar):
        ihlaller.append("Geçersiz kaynak atfı")
    if "uzman" not in t.lower():
        ihlaller.append("Uzman onayı vurgusu yok")
    return ihlaller


def sayisal_sadakat(metin: str, r: Rapor) -> list[str]:
    """LLM metnindeki sayıları, deterministik hesapla ve girdiyle karşılaştırır.

    - "NN mL/dk" biçimindeki her değer, hesaplanan klerens/eGFR değerlerinden birine (±1) uymalıdır.
    - "NN yaş", "NN mg/dL" (kreatinin) ve "NN mg/L" (sistatin C) değerleri girdiyle uyuşmalıdır.
    Uyuşmayan her sayı ihlal sayılır (LLM sayıyı uydurmuş/yanlış aktarmış olabilir).
    """
    if r.renal is None:
        return []
    x, h = r.renal, r.hasta
    gecerli = [v for v in (x.cg_mlmin, x.ckdepi_kreatinin_mlmin, x.ckdepi_sistatin_mlmin,
                           x.ckdepi_kreatinin_ml173, x.ckdepi_sistatin_ml173) if v is not None]
    ihlaller: list[str] = []

    def sayilar(desen: str) -> list[float]:
        return [float(m.replace(",", ".")) for m in re.findall(desen, metin, re.IGNORECASE)]

    for v in sayilar(r"(\d+(?:[.,]\d+)?)\s*mL\s*/\s*dk"):
        if not any(abs(v - g) <= 1.0 for g in gecerli):
            ihlaller.append(f"Sayısal tutarsızlık: metindeki {v:g} mL/dk hesaplanan değerlerle uyuşmuyor")
    for v in sayilar(r"(\d+)\s*yaş"):
        if int(v) != h.yas:
            ihlaller.append(f"Sayısal tutarsızlık: yaş {v:g} (girdi: {h.yas})")
    for v in sayilar(r"(\d+(?:[.,]\d+)?)\s*mg\s*/\s*dL"):
        if abs(v - h.serum_kreatinin_mgdl) > 0.011:
            ihlaller.append(f"Sayısal tutarsızlık: kreatinin {v:g} mg/dL (girdi: {h.serum_kreatinin_mgdl:g})")
    for v in sayilar(r"(\d+(?:[.,]\d+)?)\s*mg\s*/\s*L\b"):
        if h.sistatin_c_mgl is None or abs(v - h.sistatin_c_mgl) > 0.011:
            ihlaller.append(f"Sayısal tutarsızlık: sistatin C {v:g} mg/L (girdi: {h.sistatin_c_mgl})")
    return ihlaller


def istem_olustur(r: Rapor) -> str:
    """LLM'e yalnızca yapılandırılmış bulgular verilir; serbest metin ve doz tablosu verilmez."""
    h, x, k = r.hasta, r.renal, r.karar
    satirlar = [
        "Sen bir klinik karar destek asistanısın. Yalnızca aşağıdaki bilgileri kullan.",
        "KESİN KURALLAR: Asla doz, mg, g, mL, saat aralığı, ilaç sıklığı veya reçete yazma. Bilgi uydurma.",
        "Görev: Bulguları 4-6 cümlelik sade Türkçe ile özetle. Her cümlede dayandığın kaynağı [1], [2] gibi "
        "köşeli parantezle an (yalnızca aşağıdaki numaraları kullan).",
        "Son cümle: Nihai değerlendirmenin uzmana ait olduğunu söyle.",
        "",
        f"Hasta: {h.yas} yaş, {'kadın' if h.kadin_mi else 'erkek'}. İlaç: {h.ilac}.",
        "Böbrek işlevi tahminleri:",
        f"- Cockcroft-Gault: {x.cg_mlmin:.0f} mL/dk",
    ]
    if x.ckdepi_kreatinin_mlmin:
        satirlar.append(f"- CKD-EPI (kreatinin): {x.ckdepi_kreatinin_mlmin:.0f} mL/dk")
    if x.ckdepi_sistatin_mlmin:
        satirlar.append(f"- CKD-EPI (sistatin C): {x.ckdepi_sistatin_mlmin:.0f} mL/dk")
    satirlar += ["Bulgular:"] + [f"- {g}" for g in (k.gerekceler if k else [])] + [f"- {n}" for n in x.notlar]
    # Etiket pasajları doz/sıklık ifadesi içerir; LLM'e yalnızca varlıkları bildirilir, metinleri verilmez.
    satirlar += ["Kaynaklar:"] + [
        (f"[{i}] {q.baslik} (ilaç etiketi pasajı; içeriği bu özete verilmedi, yalnızca atıf için kullan)"
         if q.tur == "etiket" else f"[{i}] {q.atif}: {q.metin}")
        for i, q in enumerate(r.kaynaklar, 1)]
    return "\n".join(satirlar)


@dataclass
class LLMSonucu:
    durum: str                      # GECTI | ENGELLENDI | ULASILAMADI | ATLANDI
    metin: str = ""
    ihlaller: list[str] = field(default_factory=list)
    mesaj: str = ""
    model: str = ""


def ozet_uret(r: Rapor, istemci: OllamaIstemci) -> LLMSonucu:
    if r.renal is None:
        return LLMSonucu("ATLANDI", mesaj="Veri hatası nedeniyle LLM özeti üretilmedi.", model=istemci.model)
    try:
        metin = istemci.uret(istem_olustur(r))
    except LLMHatasi as hata:
        return LLMSonucu("ULASILAMADI", mesaj=f"{hata} Ollama açık mı? (ollama serve)", model=istemci.model)
    ihlaller = cikti_denetle(metin, len(r.kaynaklar)) + sayisal_sadakat(metin, r)
    if ihlaller:
        return LLMSonucu("ENGELLENDI", ihlaller=ihlaller, model=istemci.model,
                         mesaj="LLM çıktısı güvenlik denetiminden geçmedi ve gösterilmedi.")
    return LLMSonucu("GECTI", metin=metin, model=istemci.model)
