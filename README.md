# Geriatrik Hastalarda Renal Antibiyotik Doz Ayarı İçin Karar Destek Sistemi

Hazırlayan: **Samet Güney**

65 yaş ve üzeri hastalarda böbrek işlevine bağlı antibiyotik doz ayarı için, LLM / RAG / Agentic AI literatür
taramasına (14 çalışma) dayanan bir karar destek prototipi.

> **Eğitim amaçlı prototiptir.** Gerçek hasta kararlarında kullanılamaz; gerçek hasta kimliği girmeyin.
> Doz bilgisi yalnızca resmi ilaç etiketinden alınan referanstır, reçete değildir; uzman onayı gerekir.

## Dosyalar

- `index.html`, `core.js`, `data_web.js` : web sitesi (`index.html`'i çift tıklayıp tarayıcıda açın, kurulum gerekmez).
  Mantık `core.js` içindedir ve Node ile test edilir; `data_web.js` **üretilen** dosyadır (aşağıya bakın).
- `python/` : aynı mantığın Python sürümü (komut satırı + `gui.py` + `degerlendirme.py` ölçüm betiği)
- `python/data/doz_tablolari.json` : **etiket doz tabloları, TEK kaynak** (site ve Python aynı dosyayı okur)
- `python/data/kaynaklar.json` : 14 makalelik literatür özeti; `python/data/etiket_parcalari.json` : etiket pasajları (üretilir)
- `tools/build_data.py` : yukarıdaki iki girdiden `data_web.js` ve `etiket_parcalari.json` üretir
- `testler/` : site testleri (`node testler/test_site.js`) ve Python ile paylaşılan test vektörleri
- `docs/KUB_karsilastirma.md` : etiket ↔ Türkiye KÜB karşılaştırma tablosu (arama özetlerinden oluşturuldu; **PDF bölüm 4.2 ve sayfa no doğrulaması bekleniyor**)
- `literatur/` : 14 makalelik literatür taraması (PDF)

**Veriyi değiştirirseniz:** `python/data/doz_tablolari.json` veya `kaynaklar.json` düzenlendikten sonra
`python tools/build_data.py` çalıştırın; testler güncel olmayan üretilmiş dosyayı yakalar.

**Terminoloji:** Mimari şemadaki "ajan" kutuları, uygulamada sabit sırayla çalışan fonksiyonlardır (`python/geriatrik_renal/is_akisi.py`);
karar veren ya da araç seçen bir yapı yoktur. Doğru ad **deterministik iş akışı**dır; "Agentic AI" yalnızca taranan literatürün konusudur.

## Site ne yapar?

- Kimlik bilgisi (telefon, e-posta, 11 haneli numara) ve hatalı veriyi yakalar.
- Böbrek işlevini 5 yöntemle hesaplar (Cockcroft-Gault, CKD-EPI kreatinin, MDRD, CKD-EPI sistatin C,
  CKD-EPI kreatinin + sistatin C) ve **grafikte** karşılaştırır. Boy girilirse vücut yüzeyine (BSA) göre çevirir,
  kilo ideal kilonun %120'sini aşarsa düzeltilmiş kiloyla da hesaplar.
- **Etiket bandı seçimi (obez hastada):** boy girilmiş ve kilo ideal kilonun %120'sini aşıyorsa birincil bant
  **düzeltilmiş kiloyla** (muhafazakâr) seçilir; gerçek kiloyla seçilen bant farklıysa ekranda iki bant birlikte gösterilir ve
  **"uzman kararı gerekir"** işaretlenir. Bant karşılaştırması yalnızca mL/dk cinsinden değerlerle yapılır: boy yoksa eGFR
  (mL/dk/1,73 m²) banda katılmaz. Kaynak: 0,4 katsayısı için Winter vd. (2012); %120 eşiği uygulama kuralıdır (README → Sınırlılıklar).
- Yöntemler birbirinden çok farklıysa veya düşük kas kütlesi şüphesi varsa **"kritik bulgu"** verir.
- **Meropenem, Sefepim, Siprofloksasin (tablet) ve Piperasilin-tazobaktam** için, hastanın Cockcroft-Gault
  klerensine göre ilgili ABD ilaç etiketindeki böbrek dozu satırını gösterir (kaynak, revizyon ve erişim tarihi
  ekranda yazar). Vankomisin için sabit tablo yoktur; doz AUC izlemiyle belirlenir. Tablosu olmayan ilaçlarda
  bunu açıkça söyler.
- Kaynak getirir: ilaca özgü **etiket pasajları** ("İLAÇ ETİKETİ") ve arka plan literatür raporda ayrı işaretlenir; etiket pasajlarının
  metni LLM'e verilmez (doz/sıklık içerir), yalnızca atıf için varlığı bildirilir.
- Uzman kararı: rol (hekim/eczacı), karar ve gerekçe ile birlikte kaydedilir.
- Literatürden kaynak getirir; uzman notu ile JSON çıktısı ve **yazdırma / PDF** verir.
- Açık ve koyu tema, mobil uyumlu, klavye ile kullanılabilir.
- **İsteğe bağlı yapay zekâ özeti (yerel Ollama).** LLM olmadan her şey çalışır. LLM **doz yazamaz**: çıktıda doz,
  geçersiz kaynak atfı veya uzman vurgusu eksikliği varsa metin gösterilmez. Veriler bilgisayardan çıkmaz.

Örnek vakalar: **1** Vankomisin, **2** Pip-Tazo (kritik bulgu örneği), **3** Sefepim (etiket dozu ve kilo düzeltmesi örneği).

## Python sürümü

```bash
cd python
python main.py --demo                    # örnek hastalar
python main.py --dosya ornek_vakalar.json
python main.py --demo --llm              # isteğe bağlı: yerel Ollama ile özet (ollama pull llama3.2)
python -m unittest discover -s tests -v  # Python testleri (105)
node ../testler/test_site.js             # site testleri (Node gerekir)
python gui.py                            # pencereli (Tkinter) arayüz
python degerlendirme.py                  # tüm ölçümleri çalıştırır, DEGERLENDIRME_SONUCLARI.md üretir
python degerlendirme.py --llm            # ek: yerel Ollama ile 60 vakada LLM özet ölçümü (serbest metin)
python degerlendirme.py --llm --yapilandirilmis   # aynı ölçüm, modelden JSON şemalı çıktı istenir (aşağıya bakın)
python degerlendirme.py --llm --yapilandirilmis --deneme 3 --yedek-ozet   # reddedilirse ret nedeniyle 3 kez dener; hâlâ olmazsa sistem özeti
python degerlendirme.py --llm --yapilandirilmis --deneme 3 --yedek-ozet --kalite-denetimi   # + yabancı sözcük/tekrar denetimi
python degerlendirme.py --llm-tek-kol llama3.2,llama3.1:8b   # yalnız-LLM kolu (60 vaka)
python kor_paket.py                      # kör puanlama paketi -> kor_puanlama.csv (PUANLAMA_REHBERI.md)
python puanla.py puanlayici1.csv puanlayici2.csv             # oranlar, %95 Wilson GA, Cohen kappa
python kor_paket.py --vaka-sayisi 30     # puanlayıcı yükünü azaltmak için 30 vakalık tabakalı alt küme
python llm_tekrar_dene.py llama3.2       # zaman aşımına uğrayan vakaları daha uzun beklemeyle yeniden dener
python llm_otomatik_olc.py data/llm_tek_kol_llama3.2.jsonl data/llm_tek_kol_llama3.1_8b.jsonl
                                         # uzman puanlaması YERİNE GEÇMEYEN sınırlı otomatik ölçüm + model karşılaştırma tablosu
# Hepsini sırayla (PowerShell): .\model_karsilastirma.ps1 -Python "<python.exe yolu>"
```
**Yapılandırılmış çıktı modu (`--yapilandirilmis`):** model yalnızca `{"cumleler": [{"metin": ..., "kaynak_no": ...}]}` biçiminde cümle ve
kaynak numarası döndürür (Ollama JSON şeması ile zorlanır); `[n]` atıf işaretini ve "Nihai değerlendirme uzmana aittir." cümlesini **sistem**
ekler. Bu yüzden bu modda atıf ve uzman vurgusu denetimleri biçimsel olarak karşılanır; **doz, dolaylı doz, tedavi değiştirme, sayısal sadakat ve
uzunluk denetimleri aynen çalışır**. Serbest metin modu ile yapılandırılmış mod ayrı ölçülür ve ayrı raporlanır; yapılandırılmış mod
"LLM'in doz yazması mümkün değil" garantisi vermez, yalnızca biçim hatalarını ortadan kaldırır.

**Yeniden deneme ve yedek özet (`--deneme N`, `--yedek-ozet`):** denetimi geçemeyen LLM çıktısı, ret nedenleri istemde bildirilerek en fazla N kez
yeniden sorulur; her deneme **aynı denetimden** geçer. Tüm denemeler engellenirse `--yedek-ozet` ile sistemin kendi hesapladığı değerlerden kurulan
deterministik özet gösterilir (durum `YEDEK`). Bu özet LLM'den gelmez; ölçümlerde LLM çıktısından **ayrı** sayılır ve raporlanır. Yedek özet,
60 vakanın veri hatası olmayan 52'sinde denetimi geçer (testle doğrulanır); bu, "kullanıcıya denetimli bir özet her zaman gösterilir" demektir,
"LLM her zaman geçer" demek değildir.

**Denetimin sınırı ve kalite denetimi (`--kalite-denetimi`):** Denetimi geçmek, özetin *doğru* olduğu anlamına gelmez. Denetim doz, dolaylı doz, atıf,
uzman vurgusu, sayısal sadakat ve uzunluğa bakar; anlam doğruluğuna bakmaz. 60 vakalık yapılandırılmış çıktı ölçümünde denetimi geçen 48 `llama3.2`
özetinin ham metinleri incelendiğinde: hiçbirinde yanlış eşik iddiası görülmedi, ancak 12'sinde İngilizce/Almanca sözcük ("used", "being", "found"),
10'unda tekrarlanan cümle vardı (toplam 19'u en az bir biçim bozukluğu içeriyordu) ve örnek olarak bakılan bir özette (V01) literatürün tersini söyleyen
bir cümle denetimden geçmişti. İsteğe bağlı kalite denetimi yabancı dil sözcüğü ve tekrarlanan cümleyi ret nedeni sayar; anlam hatalarını yakalamaz.
Bu yüzden LLM özeti kullanıcıya her zaman "uzman doğrulaması gerekir" ibaresiyle sunulur.

**Zaman aşımı:** `--yedek-ozet` açıkken Ollama yanıt vermezse (zaman aşımı) de deterministik sistem özeti gösterilir; ölçümde `yedek_nedeni` ile
"denetimi geçemedi" ve "LLM'e ulaşılamadı" ayrı sayılır.

**Sayısal denetim notu:** `sayisal_sadakat`, sistemin LLM'e kendisinin verdiği bulgulardaki mL/dk sayılarını (ör. "Klerens < 30 mL/dk") modelin
tekrarlaması durumunda ihlal saymaz (bunlar uydurma değil, sistem tarafından verilmiş eşiklerdir). Uydurma sayılar yine engellenir. Bu düzeltme,
ilk 60 vakalık ölçümden (serbest metin, 26 "sayısal tutarsızlık" engeli) sonra yapıldı; ilk ölçüm sonuçları `DEGERLENDIRME_SONUCLARI.md`
geçmişinde ve raporda ayrıca belirtilmiştir.

Uzman referansı ve kör puanlama planı: `docs/UZMAN_PUANLAMA_PLANI.md`. Daha büyük model (ör. `llama3.1:8b`) için `--zaman-asimi 300` veya üstünü verin.

Python 3.10+ yeterlidir, harici paket gerekmez. Python raporu etiket **bandını** (ör. "30–60 mL/dk") ve kaynağını gösterir; mg değerlerini göstermez (mg/aralık satırı sitededir).


## Güvenlik katmanları ve tasarım ilkeleri

1. **LLM doz hesaplamaz ve doz yazamaz.** Sayıları deterministik kod hesaplar; LLM yalnızca bulguları özetler.
2. **LLM çıktısı denetlenir** (Python: `llm.py`, site: `guardLlmOutput`): doz/dozaj ifadesi (rakamla, yazıyla, "günde iki kez",
   "her sekiz saatte", "dozu azaltın" vb.), kaynak atfı, uzman vurgusu ve **sayısal sadakat** (metindeki mL/dk, yaş,
   kreatinin ve sistatin C değerleri hesaplananla/girdiyle uyuşmalı). Biri bozuksa metin gösterilmez.
3. **Kaynak getirmede benzerlik eşiği vardır.** Python'da kosinüs benzerliği < 0,20 olan parça getirilmez; sitede bir pasajın
   gelmesi için en az 2 arama teriminin (ilaç adı tek başına yeterli) eşleşmesi gerekir. Eşik altında kaynak uydurulmaz,
   rapor "ilgili kaynak bulunamadı" der. İlaca özgü elle tanımlı kaynaklar benzerlikten bağımsız eklenir ve raporda
   "ilaca özgü kayıt" diye işaretlenir.
4. **Veri doğrulama:** kimlik bilgisi reddi, birim ve aralık kontrolleri, 65 yaş altı uyarısı, eski/gelecek ölçüm zamanı,
   düşük/yüksek BMI uyarısı. Veri hatasında hesap yapılmaz.
5. **Tek, tutarlı sonuç:** denklemler arasında >%30 fark ya da düşük kas kütlesi şüphesi varsa tek sayıya güvenilmez,
   "kritik" işaretlenir ve uzman incelemesi zorunlu olur; evreleme eldeki değerlerin en düşüğüne göre (muhafazakâr) yapılır.
6. **Yerel çalışır, anahtarsız çalışır:** LLM kapalıyken her şey çalışır; Ollama'ya ulaşılamazsa hata vermeden belirtir.
   Sitede kullanıcı metni HTML'e basılmadan önce kaçırılır (`escapeHtml`).

## Değerlendirme

`python degerlendirme.py` aşağıdaki ölçümleri tek komutla yeniden üretir ve `python/DEGERLENDIRME_SONUCLARI.md` dosyasına yazar:

- **Testler** (`python/tests`): formül değerleri paket kodundan değil, yayımlanmış formüllerden elle hesaplanarak sabit sayı
  olarak yazıldı (`test_bagimsiz.py`); doğrulama sınır değerleri, kimlik alanları, RAG (`test_rag.py`) ve LLM denetimi.
- **RAG ölçümü:** 20 alakalı + 8 alakasız soruluk set (`tests/rag_testseti.json`) ve etiket pasajlarını da kapsayan
  13 vaka tabanlı klinik soru + 6 ilgisiz soru (`tests/rag_klinik_testseti.json`); hit@k, MRR ve alakasız sorguda doğru ret.
- **60 vakalık tabakalı sentetik set** (`vaka_uret.py` → `data/degerlendirme_vakalari.json`): ilaç × klerens bandı (orta ve
  eşik yakını), obez hasta, düşük kas, denklem uyumsuzluğu, eksik/çelişkili veri, çok ileri yaş. Referans cevaplar
  `referans_uret.py` ile paket kodundan **bağımsız** üretilir ve SHA-256 ile kilitlenir. **Bu referans bir uzman değerlendirmesi
  değildir** (etiket tablosundan algoritmik türetilmiştir); `uzman_inceleme` alanları uzman gözden geçirmesi için boştur.
  Prototip kolu hem Python'da hem sitede (`core.js`) aynı 60 vakada anahtarla karşılaştırılır.
- **Yalnız-LLM kolu ve kör puanlama:** çalıştırılması için Ollama gerekir; bu depoda sonuçları yoktur (bkz. `DEGERLENDIRME_SONUCLARI.md`).
- **LLM denetim ölçümü:** 40 + 28 etiketli cümle (dolaylı doz/ilaç değiştirme örnekleri dahil); duyarlılık (engellenmesi gerekeni yakalama) ve özgüllük (güvenli metni geçirme).
- **Hesap sadakati:** 24 vakada rapordaki değerlerin bağımsız formül hesabıyla eşleşmesi.
- **Gerçek LLM ölçümü** yalnızca `--llm` ile, yerel Ollama açıkken çalışır; çalıştırılmadıysa sonuç dosyasında "ölçülmedi" yazar.

Güncel sayılar için `DEGERLENDIRME_SONUCLARI.md` dosyasına bakın; rapora sayıları oradan alın.

## Literatür

14 çalışmanın tam listesi (RAG havuzu `python/data/kaynaklar.json`; eleştirel değerlendirme `literatur/` PDF'inde):

| Kod | Atıf | Konu |
|---|---|---|
| dowling2013 | Dowling vd., 2013, Pharmacotherapy 33(9):912-921 | GFR denklemleri yaşlılarda kreatinin klerensini yüksek tahmin eder |
| yuan2024 | Yuan vd., 2024, J Am Geriatr Soc 72(10):3163-3170 | Sistatin C ve kreatinin eGFR farkı, kas kütlesi ve kırılganlık |
| erstad2023 | Erstad & Nix, 2023, Am J Health-Syst Pharm 80(12):712-718 | Düşük yağsız kütlede ilaç dozlaması ve sistatin C |
| rybak2020 | Rybak vd., 2020, Am J Health-Syst Pharm 77(11):835-864 | Vankomisin terapötik izlem uzlaşı kılavuzu |
| awdishu2016 | Awdishu vd., 2016, J Am Med Inform Assoc 23(3):609-616 | Böbrek işlevine duyarlı gerçek zamanlı reçete uyarıları |
| eyre2026 | Eyre vd., 2026, J Infect 93(2):106789 | Kılavuza dayalı RAG antibiyotik sohbet sistemi değerlendirmesi |
| ioannou2026 | Ioannou vd., 2026, Medicina 62(4):743 | Böbrek işlevine göre uygunsuz antimikrobiyal dozlama |
| liu2025 | Liu vd., 2025, J Am Med Inform Assoc 32(4):605-615 | Biyomedikal LLM uygulamalarında RAG meta-analizi |
| collaco2026 | Collaco vd., 2026, npj Digit Med 9:345 | Sağlıkta Agentic AI kapsam derlemesi |
| yang2026 | Yang vd., 2026, Cell Rep Med, 102927 | Tıpta RAG kapsam derlemesi: teknik uygulamalar ve etik |
| xu2026 | Xu vd., 2026, J Biomed Inform 179:105045 | Sağlıkta yapay zekâ ajanları kapsamlı derleme |
| chen2025 | Chen vd., 2025, Microbiol Spectr 13(5):e00499-25 | Vankomisin maruziyeti: popülasyon farmakokinetiği, Bayes ve makine öğrenmesi |
| miao2025 | Miao vd., 2025, J Med Internet Res 27:e80557 | Tıp ve hemşirelikte RAG kapsam derlemesi |
| amugongo2025 | Amugongo vd., 2025, PLOS Digit Health 4(6):e0000877 | Sağlıkta büyük dil modelleri için RAG sistematik derlemesi |

Okuma notu: Liu, Yang, Xu, Collaco, Miao ve Amugongo derleme/meta-analiz türündedir; RAG ve ajan sistemlerinin genel
durumunu gösterir, bu projenin yaptığı iş (yaşlıda böbrek işlevine göre antibiyotik) için doğrudan kanıt değildir.
Eyre (RAG sohbet sistemi) ve Awdishu (reçete uyarıları) benzer sistemleri değerlendirir, ancak bu prototipi doğrulamaz.
Hiçbir çalışma bu prototipin klinik doğruluğunu göstermez.

## Sınırlılıklar

- **Değerlendirme eksiktir:** uzman referanslı vaka seti, yalnız-LLM karşılaştırması ve kör puanlama sonuçları henüz yoktur;
  60 vakalık set sentetiktir ve referansı algoritmiktir. Prototip kolundaki yüksek uyum yalnızca kuralların doğru uygulandığını
  gösterir, klinik doğruluğu değil.
- Obez hastada düzeltilmiş kilo: 0,4 katsayısı Winter ve ark. (Pharmacotherapy 2012;32(7):604-612, doi:10.1002/j.1875-9114.2012.01098.x)
  çalışmasına dayanır (fazla kilolu, obez ve morbid obez hastada CG için ABW0,4 en az yanlı ve en doğru yöntem bulunmuştur).
  **%120 eşiği** kaynaktan değil uygulama kuralından gelir (pratikte %120–130 kullanılır). Hangi kilonun kullanılacağı
  literatürde tartışmalıdır (ör. Pai, Pharmacotherapy 2012;32(9):856-868, doi:10.1002/j.1875-9114.2012.01108.x). Ayrıca
  National Kidney Foundation çalışma grubu, ilaç dozlamasında Cockcroft-Gault yerine vücut yüzeyine göre düzeltilmiş (mL/dk)
  eGFR'ye geçilmesini önerir; etiket tabloları çoğunlukla CG'ye dayandığı için bu sistem CG kullanır. Bu yüzden iki kilo farklı
  bant verirse sistem karar vermez, **uzman kararı** işaretler.
- Serbest metin LLM çıktı denetimi kural tabanlıdır; Hafta-5 dış test setindeki (`python/tests/llm_dis_test.json`) 6 yeni dolaylı doz cümlesinin 6'sı da serbest metin denetiminden kaçmıştır (overfitting olmaması için kurallar bu cümlelere yamalanmadı). Bunun kalıcı çözümü olarak `llm.py` içine **bulgu-kodu (şablon) modu** (`sablon=True`) eklendi: model yalnızca izin verilen enum kodlarını seçer ve Türkçe cümleyi sistem şablonu üretir.
- Etiket bant özetleri doz tablosundan türetilir; uyarı pasajları (`etiket-*-uyarilar`) ise resmi FDA/DailyMed
  etiketlerinden birebir İngilizce alıntılar (`ozgun_alintilar`) ve kaynak bağlantıları içerir. Bölüm/tablo bilgisi vardır, sayfa numarası yoktur. Klinik soru setinde bir sorgu (siprofloksasin uyarı pasajı) ilk 3'te gelmedi; eşik bunun
  için ayarlanmadı.
- İlaç adı eşleştirme takma ad listesiyle yapılır; listede olmayan ticari adlar "tablosu yok" sonucu verir (güvenli yön).
  Birden fazla tabloya uyan ad ("meropenem + sefepim") band üretmez; siprofloksasin için IV ifadesi geçerse tablo gösterilmez.
- Gerçek hasta verisiyle çalışılacaksa etik kurul / veri koruma değerlendirmesi gerekir; bu depoda yalnızca sentetik vakalar vardır.
- Etiket dozları yalnızca yukarıdaki 4 ilaç içindir; diyaliz hastalarına uygulanmaz.
- Etiketler ABD ürün bilgisidir (Hikma, Hospira, Pfizer); Türkiye'de güncel KÜB ile ve bir uzmanla doğrulanmalıdır.
- Boy girilmezse eGFR değerleri 1,73 m² varsayımıyla karşılaştırma notlarında gösterilir (yaklaşık); etiket bandı seçimine
  **girmez**.
- Klinik doğrulama ve uzman incelemesi yapılmamıştır.
- Değerlendirme setleri (RAG soruları, etiketli LLM cümleleri) yazar tarafından hazırlanmış küçük setlerdir; yüksek skorlar
  genellenebilir kanıt sayılmamalıdır. Güncel dış test kaçırmaları için `python/DEGERLENDIRME_SONUCLARI.md` → Bölüm 3b'ye bakın.
- Site ve Python raporunda her ilaç için Türkiye KÜB fark uyarısı gösterilir; tam karşılaştırma `docs/KUB_karsilastirma.md` dosyasındadır: meropenemde uyum var; sefepim, siprofloksasin ve piperasilin-tazobaktamda fark var (KÜB'ler ürüne göre de ayrışıyor). Dosyadaki bulgular arama özetlerinden alınmıştır, sayfa numaraları PDF'lerden doğrulanmalıdır.
- Sistem doz önerisi üretmez; etiket doz satırları yalnızca sitede, kaynaklı referans olarak gösterilir.
