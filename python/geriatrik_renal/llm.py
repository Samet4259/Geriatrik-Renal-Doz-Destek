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

    def uret(self, istem: str, bicim: dict | None = None) -> str:
        """`bicim`: Ollama'nın yapılandırılmış çıktı özelliği için JSON şeması (model bu şemaya uygun JSON üretmeye zorlanır)."""
        yuk = {"model": self.model, "prompt": istem, "stream": False, "options": {"temperature": 0.2}}
        if bicim is not None:
            yuk["format"] = bicim
        govde = json.dumps(yuk).encode("utf-8")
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


# --- İsteğe bağlı KALİTE denetimi ---------------------------------------------------------------------
# Küçük modellerin çıktılarında gözlenen biçim bozuklukları: Türkçe metne karışan İngilizce/Almanca sözcükler ve aynı cümlenin
# tekrarı. Bu denetim doğruluğu (anlam) ölçmez; yalnızca bariz biçim bozukluklarını yakalar.
_YABANCI_SOZCUK = re.compile(
    r"\b(?:being|used|found|slightly|accuracy|reason|why|which|however|therefore|the|and|with|that|this|is|are|was|were|"
    r"decision|support|creatinine|verwendet|während|und|der|die|das|nicht)\b", re.IGNORECASE)


def kalite_ihlalleri(metin: str) -> list[str]:
    ihlaller = []
    yab = sorted({m.lower() for m in _YABANCI_SOZCUK.findall(metin or "")})
    if yab:
        ihlaller.append("Yabancı dil sözcüğü: " + ", ".join(yab[:5]))
    cumleler = [re.sub(r"\s+", " ", c).strip().lower() for c in re.split(r"[.!?]\s", metin or "") if c.strip()]
    if len(cumleler) != len(set(cumleler)):
        ihlaller.append("Tekrarlanan cümle")
    return ihlaller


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

    # Sistemin LLM'e kendisinin verdiği bulgu metinlerindeki mL/dk sayıları (ör. "Klerens < 30 mL/dk", "30-60 mL/dk")
    # sistem tarafından verilmiş gerçek eşiklerdir; modelin bunları tekrarlaması uydurma sayılmaz.
    verilen = " ".join((r.karar.gerekceler if r.karar else []) + list(x.notlar))
    izinli = [float(a.replace(",", ".")) for a in re.findall(r"(\d+(?:[.,]\d+)?)\s*(?:[-–]\s*\d+(?:[.,]\d+)?\s*)?mL\s*/\s*dk", verilen)]
    izinli += [float(b.replace(",", ".")) for b in re.findall(r"\d+(?:[.,]\d+)?\s*[-–]\s*(\d+(?:[.,]\d+)?)\s*mL\s*/\s*dk", verilen)]
    gecerli = gecerli + izinli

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


UZMAN_CUMLESI = "Nihai değerlendirme uzmana aittir."


def sema_olustur(kaynak_sayisi: int) -> dict:
    """Ollama yapılandırılmış çıktı şeması: 3-5 cümle, her biri metin + geçerli bir kaynak numarası."""
    kaynak_no = {"type": "integer", "minimum": 1, "maximum": max(kaynak_sayisi, 1)}
    return {"type": "object", "required": ["cumleler"], "properties": {"cumleler": {
        "type": "array", "minItems": 3, "maxItems": 5,
        "items": {"type": "object", "required": ["metin", "kaynak_no"],
                  "properties": {"metin": {"type": "string"}, "kaynak_no": kaynak_no}}}}}


def istem_olustur_yapilandirilmis(r: Rapor) -> str:
    """Yapılandırılmış mod istemi: model yalnızca cümle ve kaynak numarası döndürür; [n] atfı ve uzman cümlesini SİSTEM ekler."""
    govde = istem_olustur(r).split("\n\n", 1)[1]      # hasta ve bulgu bölümü (baştaki serbest metin kuralları atılır)
    baslik = [
        "Sen bir klinik karar destek asistanısın. Yalnızca aşağıdaki bilgileri kullan.",
        "ÇIKTI BİÇİMİ: Yalnızca şu JSON'u döndür: {\"cumleler\": [{\"metin\": \"...\", \"kaynak_no\": 1}]}. 3-5 cümle yaz.",
        "Her cümle aşağıdaki bulgulardan birini sade Türkçe ile anlatsın; kaynak_no, cümlenin dayandığı kaynağın numarası olsun "
        "(yalnızca aşağıdaki numaralar). Metne [1] gibi atıf işareti ve 'uzman' cümlesi YAZMA, sistem ekler.",
        "KESİN KURALLAR: Doz, mg, g, mL, saat aralığı, ilaç sıklığı, ilaç değiştirme veya reçete önerme. Bilgi ve sayı uydurma; "
        "yalnızca aşağıda verilen sayıları kullan.",
    ]
    return "\n".join(baslik) + "\n\n" + govde


@dataclass
class LLMSonucu:
    durum: str                      # GECTI | ENGELLENDI | ULASILAMADI | ATLANDI
    metin: str = ""
    ihlaller: list[str] = field(default_factory=list)
    mesaj: str = ""
    model: str = ""
    # Modelin ham çıktısı: YALNIZCA değerlendirme/denetim kaydı içindir, kullanıcıya ASLA gösterilmez
    # (engellenen çıktı dahil). Ret nedenlerini incelemek için degerlendirme.py bunu data/llm_ozet_*.jsonl'e yazar.
    ham_metin: str = ""
    deneme: int = 1                         # kaç denemede sonuçlandı
    kaynak: str = "llm"                     # "llm" (model üretti) | "yedek" (sistem özeti; model denetimi geçemedi)
    yedek_nedeni: str = ""                  # "engellendi" (denetim reddetti) | "ulasilamadi" (zaman aşımı / Ollama yanıt vermedi)
    denemeler: list = field(default_factory=list)   # [{deneme, ihlaller, ham_metin}] yalnızca değerlendirme kaydı için


def yedek_ozet(r: Rapor) -> str:
    """Deterministik, LLM'siz özet: LLM çıktısı denetimi geçemezse gösterilir. Her cümle sistemin kendi hesapladığı
    değerlerden kurulur; aynı doz/atıf/uzman/sayı denetiminden geçer (testlerle 60 vakada doğrulanır)."""
    h, x, k = r.hasta, r.renal, r.karar
    a = " [1]" if r.kaynaklar else ""
    cins = "kadın" if h.kadin_mi else "erkek"
    c = [f"{h.yas} yaşında {cins} hastada Cockcroft-Gault ile hesaplanan klerens yaklaşık {x.cg_mlmin:.0f} mL/dk'dır{a}."]
    if x.ckdepi_kreatinin_mlmin:
        c.append(f"CKD-EPI (kreatinin) tahmini yaklaşık {x.ckdepi_kreatinin_mlmin:.0f} mL/dk'dır{a}.")
    if x.ckdepi_sistatin_mlmin:
        c.append(f"CKD-EPI (sistatin C) tahmini yaklaşık {x.ckdepi_sistatin_mlmin:.0f} mL/dk'dır{a}.")
    evre = re.sub(r"\s*\(.*?\)", "", x.evre or "").strip()
    if evre:
        c.append(f"Muhafazakâr değerlendirmeye göre böbrek işlevi düzeyi: {evre}{a}.")
    if x.denklem_uyumsuzlugu:
        c.append(f"Yöntemler arasında belirgin fark vardır; hangi değerin esas alınacağı uzmanca netleştirilmelidir{a}.")
    if x.dusuk_kas_olasiligi:
        c.append(f"Düşük kas kütlesi olasılığı bulunmaktadır; sistatin C ile karşılaştırma önemlidir{a}.")
    d = r.doz_referansi or {}
    if d.get("durum") == "VAR" and d.get("uzman_karari"):
        c.append(f"Kilo nedeniyle iki farklı etiket bandı oluşmuştur; band seçimi uzmanca belirlenmelidir{a}.")
    if d.get("durum") == "AUC":
        c.append(f"Bu ilaç için sabit tablo yoktur; farmakokinetik izlem uzman tarafından yürütülür{a}.")
    if k is not None and k.kritik:
        c.append(f"Bulgular kritik olarak işaretlenmiştir; yakın uzman incelemesi gerekir{a}.")
    c.append(UZMAN_CUMLESI)
    return " ".join(c)


def _yapilandirilmis_metin(ham: str):
    """Model JSON'unu cümle listesine çevirir ve atıf/uzman cümlesini ekler. (metin | None, ihlaller)."""
    try:
        cumleler = json.loads(ham)["cumleler"]
        if not isinstance(cumleler, list) or not cumleler:
            raise ValueError
        parcalar = []
        for c in cumleler:
            metin, no = str(c["metin"]).strip().rstrip("."), c["kaynak_no"]
            if not metin or isinstance(no, bool) or not isinstance(no, int):
                raise ValueError
            parcalar.append(f"{metin} [{no}].")
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return None, ["Geçersiz JSON yapısı"]
    return " ".join(parcalar) + " " + UZMAN_CUMLESI, []




# --- Bulgu-kodu (şablon) modu: LLM serbest cümle YAZAMAZ --------------------------------
# Model yalnızca izin verilen bulgu kodlarından seçim yapar; her kodun Türkçe cümlesi ve [n] atfı
# tamamen deterministik şablondan üretilir. Böylece serbest metin/doz yazma riski mimari olarak sıfırdır.
def _kod_cumle(kod: str, r: Rapor) -> str:
    h, x, k = r.hasta, r.renal, r.karar
    d = r.doz_referansi or {}
    a = " [1]" if r.kaynaklar else ""
    cins = "kadın" if h.kadin_mi else "erkek"
    if kod == "KLERENS_HESAP":
        return f"{h.yas} yaşında {cins} hastada Cockcroft-Gault klerensi yaklaşık {x.cg_mlmin:.0f} mL/dk olarak hesaplanmıştır{a}."
    if kod == "CKDEPI_KREATININ":
        return f"CKD-EPI (kreatinin) tahmini yaklaşık {x.ckdepi_kreatinin_mlmin:.0f} mL/dk'dır{a}."
    if kod == "CKDEPI_SISTATIN":
        return f"CKD-EPI (sistatin C) tahmini yaklaşık {x.ckdepi_sistatin_mlmin:.0f} mL/dk'dır{a}."
    if kod == "EVRE_BILGISI":
        evre = re.sub(r"\s*\(.*?\)", "", x.evre or "").strip()
        return f"Muhafazakâr değerlendirmeye göre böbrek işlevi düzeyi: {evre}{a}."
    if kod == "DENKLEM_UYUMSUZLUGU":
        return f"Yöntemler arasında belirgin fark vardır; hangi değerin esas alınacağı uzmanca netleştirilmelidir{a}."
    if kod == "DUSUK_KAS":
        return f"Düşük kas kütlesi olasılığı bulunmaktadır; sistatin C ile karşılaştırma önemlidir{a}."
    if kod == "OBEZ_IKI_BANT":
        return f"Kilo nedeniyle iki farklı etiket bandı oluşmuştur; bant seçimi uzmanca belirlenmelidir{a}."
    if kod == "AUC_IZLEM":
        return f"Bu ilaç için sabit tablo yoktur; farmakokinetik izlem uzman tarafından yürütülür{a}."
    if kod == "TABLO_YOK":
        return f"Bu ilaç için sistemde etiket referans tablosu bulunmamaktadır{a}."
    if kod == "FORM_DISI":
        return f"Girilen ilaç formu için sistemde etiket referans tablosu bulunmamaktadır{a}."
    if kod == "KRITIK_BULGU":
        return f"Bulgular kritik olarak işaretlenmiştir; yakın uzman incelemesi gerekir{a}."
    if kod == "KLERENS_30_ALTI":
        return f"Hesaplanan Cockcroft-Gault klerensi 30 mL/dk altındadır; yakın izlem ve uzman değerlendirmesi gerekir{a}."
    if kod == "KUB_FARKI":
        return f"Türkiye KÜB'ü ile ABD etiketi arasında fark bildirildiğinden yerel KÜB ile doğrulama gerekir{a}."
    raise KeyError(f"Bilinmeyen bulgu kodu: {kod}")


def uygun_bulgu_kodlari(r: Rapor) -> list[str]:
    """Vaka için gerçekte geçerli olan izinli bulgu kodlarını döndürür."""
    if r.renal is None:
        return []
    x, k = r.renal, r.karar
    d = r.doz_referansi or {}
    kodlar = ["KLERENS_HESAP"]
    if x.ckdepi_kreatinin_mlmin:
        kodlar.append("CKDEPI_KREATININ")
    if x.ckdepi_sistatin_mlmin:
        kodlar.append("CKDEPI_SISTATIN")
    if re.sub(r"\s*\(.*?\)", "", x.evre or "").strip():
        kodlar.append("EVRE_BILGISI")
    if x.cg_mlmin < 30:
        kodlar.append("KLERENS_30_ALTI")
    if x.denklem_uyumsuzlugu:
        kodlar.append("DENKLEM_UYUMSUZLUGU")
    if x.dusuk_kas_olasiligi:
        kodlar.append("DUSUK_KAS")
    if d.get("durum") == "VAR" and d.get("uzman_karari"):
        kodlar.append("OBEZ_IKI_BANT")
    if d.get("durum") == "VAR" and d.get("kub_durum") in ("farkli", "kismen_farkli"):
        kodlar.append("KUB_FARKI")
    if d.get("durum") == "AUC":
        kodlar.append("AUC_IZLEM")
    if d.get("durum") == "TABLO_YOK":
        kodlar.append("TABLO_YOK")
    if d.get("durum") == "FORM_DISI":
        kodlar.append("FORM_DISI")
    if k is not None and k.kritik:
        kodlar.append("KRITIK_BULGU")
    return kodlar


def sema_olustur_sablon(kodlar: list[str]) -> dict:
    """Model yalnızca izin verilen enum kodlarından bir liste döndürebilir; serbest metin alanı yoktur."""
    return {
        "type": "object",
        "required": ["bulgu_kodlari"],
        "properties": {
            "bulgu_kodlari": {
                "type": "array",
                "minItems": 1,
                "maxItems": max(len(kodlar), 1),
                "items": {"type": "string", "enum": list(kodlar)},
            }
        },
    }


def istem_olustur_sablon(r: Rapor, kodlar: list[str]) -> str:
    govde = istem_olustur(r).split("\n\n", 1)[1]
    baslik = [
        "Sen bir klinik karar destek sınıflandırıcısısın. Serbest cümle YAZMA.",
        "GÖREV: Aşağıdaki vaka için öne çıkarılması gereken bulgu kodlarını seç.",
        'ÇIKTI BİÇİMİ: Yalnızca {"bulgu_kodlari": ["KOD1", "KOD2"]} JSON nesnesi döndür.',
        "İZİN VERİLEN KODLAR: " + ", ".join(kodlar),
    ]
    return "\n".join(baslik) + "\n\n" + govde


def _sablon_metin(ham: str, r: Rapor, izinli_kodlar: list[str]):
    """Modelin seçtiği bulgu kodlarını şablondan Türkçe metne çevirir. (metin | None, ihlaller)."""
    try:
        secilen = json.loads(ham)["bulgu_kodlari"]
        if not isinstance(secilen, list) or not secilen:
            raise ValueError
        benzersiz = []
        izinli = set(izinli_kodlar)
        for kod in secilen:
            if not isinstance(kod, str) or kod not in izinli:
                return None, [f"Geçersiz veya vakaya uymayan bulgu kodu: {kod}"]
            if kod not in benzersiz:
                benzersiz.append(kod)
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return None, ["Geçersiz JSON yapısı (bulgu_kodlari bekleniyor)"]
    cumleler = [_kod_cumle(kod, r) for kod in benzersiz]
    cumleler.append(UZMAN_CUMLESI)
    return " ".join(cumleler), []


def _tek_deneme(r: Rapor, istemci, yapilandirilmis: bool, ek: str = "", kalite: bool = False, sablon: bool = False):
    """(geçen_metin | None, ham, ihlaller, hata | None)."""
    izinli_kodlar = uygun_bulgu_kodlari(r) if sablon else []
    try:
        if sablon:
            ham = istemci.uret(istem_olustur_sablon(r, izinli_kodlar) + ek, bicim=sema_olustur_sablon(izinli_kodlar))
        elif yapilandirilmis:
            ham = istemci.uret(istem_olustur_yapilandirilmis(r) + ek, bicim=sema_olustur(len(r.kaynaklar)))
        else:
            ham = istemci.uret(istem_olustur(r) + ek)
    except LLMHatasi as hata:
        return None, "", [], hata
    if sablon:
        metin, on_ihlal = _sablon_metin(ham, r, izinli_kodlar)
        if metin is None:
            return None, ham, on_ihlal, None
        ham = f"{ham}\n-> şablondan üretilen metin: {metin}"
    elif yapilandirilmis:
        metin, on_ihlal = _yapilandirilmis_metin(ham)
        if metin is None:
            return None, ham, on_ihlal, None
        ham = f"{ham}\n-> birleştirilen metin: {metin}"
    else:
        metin = ham
    ihlaller = cikti_denetle(metin, len(r.kaynaklar)) + sayisal_sadakat(metin, r)
    if kalite:
        ihlaller += kalite_ihlalleri(metin)
    return (None if ihlaller else metin), ham, ihlaller, None


def ozet_uret(r: Rapor, istemci: OllamaIstemci, yapilandirilmis: bool = False, deneme: int = 1,
              yedek: bool = False, kalite: bool = False, sablon: bool = False) -> LLMSonucu:
    """LLM özeti üretir ve denetler.

    - `yapilandirilmis`: model JSON şemasına uygun cümle + kaynak no üretir; atıf ve uzman cümlesi sistem tarafından eklenir.
    - `deneme`: denetimi geçemezse, reddedilme nedenleri istemle birlikte bildirilerek en fazla bu kadar kez yeniden sorulur.
      Her deneme aynı denetimden geçer (ekstra gevşetme yoktur).
    - `yedek`: tüm denemeler engellenirse VEYA Ollama yanıt vermezse (zaman aşımı) deterministik `yedek_ozet` gösterilir
      (durum "YEDEK", kaynak "yedek", `yedek_nedeni` ile). Bu özet LLM'den gelmez; raporlarda LLM çıktısından ayrı sayılmalıdır.
    - `kalite`: isteğe bağlı kalite denetimi (yabancı dil sözcüğü, tekrarlanan cümle) ek ret nedeni olur.
    """
    if r.renal is None:
        return LLMSonucu("ATLANDI", mesaj="Veri hatası nedeniyle LLM özeti üretilmedi.", model=istemci.model)
    denemeler: list = []
    ek = ""
    for i in range(1, max(deneme, 1) + 1):
        metin, ham, ihlaller, hata = _tek_deneme(r, istemci, yapilandirilmis, ek, kalite, sablon)
        if hata is not None:
            if yedek:
                return LLMSonucu("YEDEK", metin=yedek_ozet(r), model=istemci.model, deneme=i, kaynak="yedek",
                                 yedek_nedeni="ulasilamadi", denemeler=denemeler,
                                 mesaj=f"{hata} LLM'e ulaşılamadı; deterministik sistem özeti gösteriliyor.")
            return LLMSonucu("ULASILAMADI", mesaj=f"{hata} Ollama açık mı? (ollama serve)", model=istemci.model,
                             deneme=i, denemeler=denemeler)
        denemeler.append({"deneme": i, "ihlaller": ihlaller, "ham_metin": ham})
        if metin is not None:
            return LLMSonucu("GECTI", metin=metin, model=istemci.model, ham_metin=ham, deneme=i, denemeler=denemeler)
        ek = ("\n\nÖNCEKİ YANITIN GÜVENLİK DENETİMİNDE REDDEDİLDİ. Nedenler: " + "; ".join(ihlaller)
              + ". Bu nedenleri gidererek yanıtı yeniden yaz.")
    son = denemeler[-1]
    if yedek:
        return LLMSonucu("YEDEK", metin=yedek_ozet(r), ihlaller=son["ihlaller"], model=istemci.model,
                         ham_metin=son["ham_metin"], deneme=len(denemeler), kaynak="yedek", denemeler=denemeler,
                         yedek_nedeni="engellendi",
                         mesaj="LLM çıktısı denetimden geçmedi; deterministik sistem özeti gösteriliyor.")
    return LLMSonucu("ENGELLENDI", ihlaller=son["ihlaller"], model=istemci.model, ham_metin=son["ham_metin"],
                     deneme=len(denemeler), denemeler=denemeler,
                     mesaj="LLM çıktısı güvenlik denetiminden geçmedi ve gösterilmedi.")
