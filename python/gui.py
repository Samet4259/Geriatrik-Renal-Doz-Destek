"""Geriatrik Renal Antibiyotik Karar Destek Sistemi - pencereli (Tkinter) arayüz.

Kullanım (python klasöründe):
    py gui.py

Mevcut `geriatrik_renal` paketini kullanır; ek kurulum gerekmez.
Eğitim amaçlı araştırma prototipidir. Gerçek hasta kimliği girmeyin.
"""
import re
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from geriatrik_renal.is_akisi import IsAkisi
from geriatrik_renal.llm import OllamaIstemci, ozet_uret
from geriatrik_renal.uzman import kaydet, rapor_metni

ARKA = "#ececec"
UYARI_METNI = ("DİKKAT: Bu yazılım klinik kullanım veya doz önerisi için onaylı değildir. "
               "Gerçek hasta kimliği girmeyin. Tüm çıktılar uzman tarafından doğrulanmalıdır.")
ALT_BASLIK = ("Araştırma prototipi  •  Kimliksiz veri  •  Kaynak arama (RAG)  •  "
              "Güvenlik kontrolü  •  Uzman onayı")

CINSIYET = {"Kadın": "K", "Erkek": "E"}
KRE_BIRIMLERI = ["mg/dL", "µmol/L"]
SIS_BIRIMLERI = ["mg/L"]
RENAL_TURLERI = ["eGFR (mL/dk/1,73 m²)", "CrCl (mL/dk)"]
ENDIKASYONLAR = [
    "İdrar yolu enfeksiyonu / bakteriyemi şüphesi",
    "Pnömoni",
    "Cilt ve yumuşak doku enfeksiyonu",
    "Karın içi enfeksiyon",
    "Sepsis / ateşli nötropeni",
]

ORNEKLER = [
    dict(yas="78", cinsiyet="Kadın", kilo="64", boy="", kreatinin="1.45", kre_birim="mg/dL",
         sistatin="1.62", bildirilen="42", renal_tur=RENAL_TURLERI[0], ilac="Vankomisin",
         endikasyon=ENDIKASYONLAR[0], doz="1000 mg IV 12 saatte bir (test verisi)",
         notlar="Test vakası: kreatinin ve sistatin C birlikte girildi, uzman onayı gerektirir."),
    dict(yas="84", cinsiyet="Erkek", kilo="58", boy="", kreatinin="0.95", kre_birim="mg/dL",
         sistatin="1.85", bildirilen="", renal_tur=RENAL_TURLERI[0], ilac="Piperasilin-tazobaktam",
         endikasyon=ENDIKASYONLAR[1], doz="", notlar="Test vakası: düşük kas kütlesi şüphesi."),
    dict(yas="82", cinsiyet="Kadın", kilo="48", boy="158", kreatinin="0.8", kre_birim="mg/dL",
         sistatin="1.6", bildirilen="", renal_tur=RENAL_TURLERI[0], ilac="Sefepim",
         endikasyon=ENDIKASYONLAR[4], doz="", notlar="Test vakası: düşük kilo."),
]

KIMLIK_DESENLERI = [
    ("telefon numarası", re.compile(r"(?<!\d)(?:\+?90|0)?[\s-]?\(?5\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)")),
    ("e-posta adresi", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("11 haneli numara", re.compile(r"(?<!\d)\d{11}(?!\d)")),
]


# ---------- arayüzden bağımsız mantık (test edilebilir) ----------
def sayi(metin: str, ad: str, zorunlu: bool = True):
    """'1,45' veya '1.45' biçimini kabul eder."""
    metin = metin.strip().replace(",", ".")
    if not metin:
        if zorunlu:
            raise ValueError(f"'{ad}' alanı boş.")
        return None
    try:
        return float(metin)
    except ValueError:
        raise ValueError(f"'{ad}' alanında geçerli bir sayı yok: {metin!r}") from None


def kimlik_tara(alanlar: dict) -> list[str]:
    """Serbest metin alanlarında telefon, e-posta veya 11 haneli numara arar."""
    sorunlar = []
    for alan, metin in alanlar.items():
        for tur, desen in KIMLIK_DESENLERI:
            if desen.search(metin or ""):
                sorunlar.append(f"'{alan}' alanında {tur} gibi görünen bir ifade var.")
    return sorunlar


def ham_ve_ek(f: dict):
    """Form değerlerinden (IsAkisi için ham veri, ek bilgiler) üretir."""
    kre = sayi(f["kreatinin"], "Serum kreatinin")
    if f["kre_birim"] == "µmol/L":
        kre = round(kre / 88.4, 3)
    ham = {
        "yas": int(sayi(f["yas"], "Yaş")),
        "cinsiyet": CINSIYET.get(f["cinsiyet"], ""),
        "kilo_kg": sayi(f["kilo"], "Kilo"),
        "serum_kreatinin_mgdl": kre,
        "ilac": f["ilac"].strip(),
    }
    if not ham["cinsiyet"]:
        raise ValueError("Cinsiyet seçilmedi.")
    if not ham["ilac"]:
        raise ValueError("Antibiyotik adı seçilmedi.")
    boy = sayi(f["boy"], "Boy", zorunlu=False)
    sistatin = sayi(f["sistatin"], "Sistatin C", zorunlu=False)
    if boy:
        ham["boy_cm"] = boy
    if sistatin:
        ham["sistatin_c_mgl"] = sistatin
    ek = {
        "bildirilen": sayi(f["bildirilen"], "Bildirilen eGFR/CrCl", zorunlu=False),
        "renal_tur": f["renal_tur"],
        "endikasyon": f["endikasyon"].strip(),
        "doz": f["doz"].strip(),
        "notlar": f["notlar"].strip(),
    }
    return ham, ek


def ek_bolum(rapor, ek: dict) -> str:
    """Rapora eklenen bölümler: bildirilen değer karşılaştırması ve kayıt amaçlı ek bilgiler."""
    parcalar = []
    x = rapor.renal
    if ek["bildirilen"] is not None and x is not None:
        if ek["renal_tur"].startswith("eGFR"):
            hesap, ad = x.ckdepi_kreatinin_ml173, "CKD-EPI kreatinin (mL/dk/1,73 m²)"
        else:
            hesap, ad = x.cg_mlmin, "Cockcroft-Gault (mL/dk)"
        fark = abs(ek["bildirilen"] - hesap) / max(hesap, 1.0)
        satirlar = ["[Bildirilen böbrek değeri karşılaştırması]",
                    f"  Bildirilen {ek['renal_tur']}: {ek['bildirilen']:.0f}",
                    f"  Sistemin hesapladığı {ad}: {hesap:.0f}"]
        if fark > 0.25:
            satirlar.append(f"  UYARI: Fark yaklaşık %{fark * 100:.0f}; birim, ölçüm zamanı veya "
                            "denklem farkını kontrol edin.")
        else:
            satirlar.append(f"  Değerler tutarlı (fark yaklaşık %{fark * 100:.0f}).")
        parcalar.append("\n".join(satirlar))
    bilgi = []
    if ek["endikasyon"]:
        bilgi.append(f"  Enfeksiyon / endikasyon: {ek['endikasyon']}")
    if ek["doz"]:
        bilgi.append(f"  Mevcut doz / uygulama bilgisi: {ek['doz']}")
        bilgi.append("    (Yalnızca kayıt amaçlıdır; sistem doz değerlendirmesi yapmaz.)")
    if ek["notlar"]:
        bilgi.append("  Not: " + ek["notlar"].replace("\n", "\n       "))
    if bilgi:
        parcalar.append("[Ek bilgiler]\n" + "\n".join(bilgi))
    return "\n\n".join(parcalar)


def llm_metni(sonuc) -> str:
    satirlar = [f"[Yapay zekâ özeti | model: {sonuc.model} | durum: {sonuc.durum}]"]
    if sonuc.durum == "GECTI":
        satirlar += [sonuc.metin, "(Yapay zekâ tarafından üretilmiştir; uzman doğrulaması gerekir.)"]
    elif sonuc.durum == "YEDEK":
        satirlar += [sonuc.metin, "(LLM çıktısı denetimi geçemedi; bu metni sistem üretmiştir, yapay zekâ değildir.)"]
    else:
        satirlar.append(sonuc.mesaj)
        if sonuc.ihlaller:
            satirlar.append("İhlaller: " + "; ".join(sonuc.ihlaller))
    return "\n".join(satirlar)


# ---------- arayüz ----------
class KaydirilabilirCerceve(ttk.Frame):
    """Dikey kaydırma çubuklu çerçeve; içerik `self.icerik` içine konur."""

    def __init__(self, ust):
        super().__init__(ust)
        self.tuval = tk.Canvas(self, highlightthickness=0, bg=ARKA)
        cubuk = ttk.Scrollbar(self, orient="vertical", command=self.tuval.yview)
        self.icerik = ttk.Frame(self.tuval)
        self.icerik.bind("<Configure>", self._boyut)
        self.tuval.create_window((0, 0), window=self.icerik, anchor="nw")
        self.tuval.configure(yscrollcommand=cubuk.set)
        self.tuval.pack(side="left", fill="both", expand=True)
        cubuk.pack(side="right", fill="y")
        self.bind_all("<MouseWheel>", self._tekerlek, add="+")

    def _boyut(self, _olay):
        self.tuval.configure(scrollregion=self.tuval.bbox("all"), width=self.icerik.winfo_reqwidth())

    def _tekerlek(self, olay):
        try:
            w = self.winfo_containing(olay.x_root, olay.y_root)
        except KeyError:
            return
        if w is None or isinstance(w, tk.Text):
            return
        if str(w).startswith(str(self)):
            self.tuval.yview_scroll(int(-olay.delta / 120), "units")


class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Geriatrik Renal Antibiyotik Karar Destek Sistemi")
        self.configure(bg=ARKA)
        g, y = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{min(1250, g - 60)}x{min(800, y - 100)}+20+20")
        self.minsize(900, 560)
        stil = ttk.Style(self)
        stil.theme_use("clam")
        stil.configure(".", background=ARKA, font=("Segoe UI", 10))
        stil.configure("Baslik.TLabel", font=("Segoe UI", 12, "bold"))
        stil.configure("Alt.TLabel", foreground="#555555")
        stil.configure("TButton", padding=(10, 5))
        stil.configure("TLabelframe", background=ARKA)
        stil.configure("TLabelframe.Label", background=ARKA, font=("Segoe UI", 10, "bold"))

        self.koordinator = IsAkisi()
        self.rapor = None
        self.ornek_sirasi = 0
        self.v = {}
        self._baslik()
        self._govde()
        self.durum = tk.StringVar(value="Hazır.")
        ttk.Label(self, textvariable=self.durum, relief="sunken", anchor="w").pack(
            fill="x", side="bottom")

    def _baslik(self):
        ttk.Label(self, text="GERİATRİK RENAL ANTİBİYOTİK KARAR DESTEK SİSTEMİ",
                  font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(12, 0))
        ttk.Label(self, text=ALT_BASLIK, style="Alt.TLabel").pack(anchor="w", padx=16, pady=(0, 8))
        uyari = tk.Label(self, text=UYARI_METNI, bg="#fff3cd", fg="#664d03", bd=1, relief="solid",
                         font=("Segoe UI", 10, "bold"), justify="left", anchor="w", padx=10, pady=8)
        uyari.pack(fill="x", padx=16, pady=(0, 8))
        uyari.bind("<Configure>", lambda e: uyari.configure(wraplength=e.width - 24))

    def _govde(self):
        ana = ttk.Frame(self)
        ana.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        sol = KaydirilabilirCerceve(ana)
        sol.pack(side="left", fill="y", padx=(0, 12))
        sag = ttk.Frame(ana)
        sag.pack(side="left", fill="both", expand=True)
        self._form(sol.icerik)
        self._sag_panel(sag)

    def _form(self, kap):
        ttk.Label(kap, text="1. Kimliksiz veri girişi", style="Baslik.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        ilaclar = [a.capitalize() for a in sorted(self.koordinator.ilaclar)]
        alanlar = [
            ("yas", "Yaş (65+)", "entry", None, ""),
            ("cinsiyet", "Cinsiyet", "ro", list(CINSIYET), "Kadın"),
            ("kilo", "Kilo (kg)", "entry", None, ""),
            ("boy", "Boy (cm) – isteğe bağlı", "entry", None, ""),
            ("kreatinin", "Serum kreatinin", "entry", None, ""),
            ("kre_birim", "Kreatinin birimi", "ro", KRE_BIRIMLERI, KRE_BIRIMLERI[0]),
            ("sistatin", "Sistatin C – isteğe bağlı", "entry", None, ""),
            ("sis_birim", "Sistatin C birimi", "ro", SIS_BIRIMLERI, SIS_BIRIMLERI[0]),
            ("bildirilen", "Bildirilen eGFR/CrCl – isteğe bağlı", "entry", None, ""),
            ("renal_tur", "Renal değer türü", "ro", RENAL_TURLERI, RENAL_TURLERI[0]),
            ("ilac", "Antibiyotik adı", "combo", ilaclar, ""),
            ("endikasyon", "Enfeksiyon / endikasyon", "combo", ENDIKASYONLAR, ""),
            ("doz", "Mevcut doz / uygulama bilgisi", "entry", None, ""),
        ]
        self.varsayilan = {}
        for i, (anahtar, etiket, tur, secenekler, varsayilan) in enumerate(alanlar, start=1):
            ttk.Label(kap, text=etiket).grid(row=i, column=0, sticky="w", padx=(0, 10), pady=4)
            var = tk.StringVar(value=varsayilan)
            self.v[anahtar] = var
            self.varsayilan[anahtar] = varsayilan
            if tur == "entry":
                w = ttk.Entry(kap, textvariable=var, width=34)
            else:
                w = ttk.Combobox(kap, textvariable=var, values=secenekler, width=32,
                                 state="readonly" if tur == "ro" else "normal")
            w.grid(row=i, column=1, sticky="ew", pady=4)
        son = len(alanlar) + 1
        ttk.Label(kap, text="Ek klinik bağlam", style="Baslik.TLabel").grid(
            row=son, column=0, columnspan=2, sticky="w", pady=(16, 4))
        ttk.Label(kap, text="Notlar (kimlik belirleyici bilgi yazmayın)").grid(
            row=son + 1, column=0, columnspan=2, sticky="w")
        self.notlar = tk.Text(kap, height=7, width=44, wrap="word", bg="white", relief="solid",
                              bd=1, font=("Segoe UI", 10))
        self.notlar.grid(row=son + 2, column=0, columnspan=2, sticky="ew", pady=(2, 8))

    def _sag_panel(self, sag):
        dugmeler = ttk.Frame(sag)
        dugmeler.pack(fill="x")
        for metin, komut in (("Değerlendirmeyi çalıştır", self.calistir),
                             ("Örnek vaka doldur", self.ornek_doldur),
                             ("Formu temizle", self.temizle),
                             ("Raporu kopyala", self.kopyala)):
            ttk.Button(dugmeler, text=metin, command=komut).pack(side="left", padx=(0, 6))

        llm = ttk.Frame(sag)
        llm.pack(fill="x", pady=(6, 6))
        self.llm_var = tk.BooleanVar(value=False)
        self.model_var = tk.StringVar(value="llama3.2")
        ttk.Checkbutton(llm, text="Yapay zekâ özeti ekle (yerel Ollama)", variable=self.llm_var).pack(
            side="left")
        ttk.Label(llm, text="Model:").pack(side="left", padx=(12, 4))
        ttk.Entry(llm, textvariable=self.model_var, width=16).pack(side="left")

        alt = ttk.LabelFrame(sag, text="Uzman onayı")
        alt.pack(fill="x", side="bottom", pady=(8, 0))
        ttk.Label(alt, text="Not:").pack(side="left", padx=(8, 4))
        self.not_var = tk.StringVar()
        ttk.Entry(alt, textvariable=self.not_var, width=40).pack(side="left", padx=4, pady=6)
        for metin, karar in (("Onayla", "ONAYLANDI"), ("Reddet", "REDDEDILDI"),
                             ("Düzeltme iste", "DUZELTME_ISTENDI")):
            ttk.Button(alt, text=metin, command=lambda k=karar: self.uzman_karari(k)).pack(
                side="left", padx=4)

        kutu = ttk.Frame(sag)
        kutu.pack(fill="both", expand=True)
        cubuk = ttk.Scrollbar(kutu, orient="vertical")
        self.cikti = tk.Text(kutu, wrap="word", bg="white", relief="solid", bd=1, padx=10, pady=8,
                             font=("Segoe UI", 10), state="disabled", yscrollcommand=cubuk.set)
        cubuk.configure(command=self.cikti.yview)
        cubuk.pack(side="right", fill="y")
        self.cikti.pack(side="left", fill="both", expand=True)

    # ---------- yardımcılar ----------
    def yaz(self, metin: str):
        self.cikti.configure(state="normal")
        self.cikti.delete("1.0", "end")
        self.cikti.insert("1.0", metin)
        self.cikti.configure(state="disabled")

    def form(self) -> dict:
        f = {k: v.get() for k, v in self.v.items()}
        f["notlar"] = self.notlar.get("1.0", "end").strip()
        return f

    def doldur(self, veri: dict):
        for k, v in veri.items():
            if k == "notlar":
                self.notlar.delete("1.0", "end")
                self.notlar.insert("1.0", v)
            else:
                self.v[k].set(v)

    # ---------- düğmeler ----------
    def ornek_doldur(self):
        self.doldur(ORNEKLER[self.ornek_sirasi % len(ORNEKLER)])
        self.durum.set(f"Örnek vaka {self.ornek_sirasi % len(ORNEKLER) + 1} dolduruldu.")
        self.ornek_sirasi += 1

    def temizle(self):
        for k, var in self.v.items():
            var.set(self.varsayilan[k])
        self.notlar.delete("1.0", "end")
        self.rapor = None
        self.yaz("")
        self.durum.set("Form temizlendi.")

    def kopyala(self):
        metin = self.cikti.get("1.0", "end").strip()
        if not metin:
            messagebox.showinfo("Bilgi", "Kopyalanacak rapor yok.")
            return
        self.clipboard_clear()
        self.clipboard_append(metin)
        self.durum.set("Rapor panoya kopyalandı.")

    def calistir(self):
        f = self.form()
        sorunlar = kimlik_tara({"Antibiyotik adı": f["ilac"], "Enfeksiyon / endikasyon": f["endikasyon"],
                                "Mevcut doz / uygulama bilgisi": f["doz"], "Notlar": f["notlar"]})
        if sorunlar:
            messagebox.showerror("Kimlik bilgisi tespit edildi",
                                 "\n".join(sorunlar) + "\n\nLütfen kimlik belirleyici bilgileri kaldırın.")
            return
        try:
            ham, ek = ham_ve_ek(f)
            rapor = self.koordinator.calistir(ham)
        except ValueError as hata:
            messagebox.showerror("Girdi hatası", str(hata))
            return
        self.rapor = rapor
        try:
            kaydet(rapor, "UZMAN_INCELEMESI_BEKLIYOR")
        except OSError as hata:
            self.durum.set(f"Kayıt dosyasına yazılamadı: {hata}")
        metin = rapor_metni(rapor)
        ekstra = ek_bolum(rapor, ek)
        if ekstra:
            metin += "\n\n" + ekstra
        self.yaz(metin)
        self.durum.set("Değerlendirme tamamlandı.")
        if self.llm_var.get():
            self.durum.set("Yapay zekâ özeti hazırlanıyor... (en fazla ~90 sn)")
            istemci = OllamaIstemci(self.model_var.get().strip() or "llama3.2")
            threading.Thread(target=self._llm_calistir, args=(rapor, istemci, metin),
                             daemon=True).start()

    def _llm_calistir(self, rapor, istemci, metin):
        sonuc = ozet_uret(rapor, istemci)
        self.after(0, lambda: self._llm_bitti(rapor, metin, sonuc))

    def _llm_bitti(self, rapor, metin, sonuc):
        if rapor is not self.rapor:  # bu arada yeni değerlendirme yapıldıysa eskisini gösterme
            return
        self.yaz(metin + "\n\n" + llm_metni(sonuc))
        self.durum.set(f"Yapay zekâ özeti: {sonuc.durum}")

    def uzman_karari(self, karar: str):
        if self.rapor is None:
            messagebox.showinfo("Bilgi", "Önce 'Değerlendirmeyi çalıştır' düğmesine basın.")
            return
        kaydet(self.rapor, karar, self.not_var.get().strip())
        self.durum.set(f"Uzman kararı kaydedildi: {karar}")


if __name__ == "__main__":
    Uygulama().mainloop()
