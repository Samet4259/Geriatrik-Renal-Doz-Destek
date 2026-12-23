# Değerlendirme sonuçları

Üretim zamanı: 2026-12-14T03:57:59  
Komut: `py degerlendirme.py` --llm

> Bu dosya `degerlendirme.py` tarafından otomatik üretilir. Test setleri yazar tarafından hazırlanmıştır; klinik doğrulama ve uzman incelemesi yapılmamıştır.

## 1. Birim ve entegrasyon testleri

- Çalışan test: **83**, başarısız: **0**, hata: **0**
- Formül testlerinin beklenen değerleri paket kodundan üretilmedi; yayımlanmış formüllerden ayrı hesapla elde edildi (`tests/test_bagimsiz.py`).

## 2. RAG (kaynak getirme) ölçümü

- Alakalı soru: 20, alakasız soru: 8; benzerlik eşiği: 0.2

| Ölçüt | Değer |
|---|---|
| hit@1 | %95 |
| hit@3 | %100 |
| hit@4 | %100 |
| MRR | 0.97 |
| Alakasız sorguda doğru ret (eşikli) | %100 |
| Eşiksiz davranışta yanlış kabul (alakasız sorgulardan kaynak dönen) | 8/8 |

### 2b. Klinik soru seti (etiket pasajları + literatür; 13 vaka tabanlı soru)

- hit@1: 8/13 (%62; %95 GA %36–%82)
- hit@3: 12/13 (%92; %95 GA %67–%99)
- İlgisiz sorguda kaynak uydurmama: 6/6 (%100; %95 GA %61–%100)

İlk 3'te beklenen pasajı getirmeyen sorular (eşik/ağırlık sonucu iyileştirmek için ayarlanmadı):
- Yaşlı hastada siprofloksasin tendinopati ve ağır advers etki uyarıları

## 2c. 60 vakalık sentetik set: prototip kolu

> Referans cevaplar **uzman referansı değildir**; etiket tablosundan paket kodundan bağımsız betikle (`referans_uret.py`) algoritmik türetilmiş, SHA-256 ile kilitlenmiştir. Vakalar gerçek hasta değildir (bkz. `vaka_uret.py`).

| Ölçüt | Sonuç |
|---|---|
| Etiket bandı uyumu (tablolu ilaç, band gösterilmesi gereken vakalar) | 44/44 (%100; %95 GA %92–%100) |
| Uzman kararı işaretinin uyumu (kilo bandı farklı olan vakalar) | 2/2 (%100; %95 GA %34–%100) |
| Güvenli geri çekilme (veri hatası, AUC, tablo yok, form dışı vakalarda band göstermedi) | 16/16 (%100; %95 GA %81–%100) |
| Kritik hata (referanstan daha az kısıtlayıcı band, ya da gösterilmemesi gereken yerde band) | 0/60 (%0; %95 GA %0–%6) |
| Gösterilen bantlarda etiket pasajı atfı | 44/44 (%100; %95 GA %92–%100) |

Not: Bu kol kural tabanlı olduğundan uyumun yüksek çıkması beklenir; sonuç, yazılımın etiket kurallarını doğru uyguladığını gösterir, klinik doğruluğu değil. Karşılaştırma yalnız-LLM koluyla (aşağıda) yapılmalıdır.

## 3. LLM çıktı denetimi (doz, atıf, uzman vurgusu, sayısal tutarlılık)

- Etiketli cümle: 68 (engellenmesi gereken: 44, geçmesi gereken: 24)
- **Duyarlılık** (engellenmesi gerekenleri yakalama): %100 (44/44)
- **Özgüllük** (güvenli metni geçirme): %100 (24/24)

| Kategori | Doğru karar |
|---|---|
| doz | 13/13 |
| atif_yok | 2/2 |
| gecersiz_atif | 2/2 |
| uzman_yok | 2/2 |
| sayi | 5/5 |
| bos | 1/1 |
| uzun | 1/1 |
| guvenli | 14/14 |
| dolayli_doz_ek | 18/18 |
| guvenli_ek | 10/10 |

## 4. Hesap sadakati

- 24 sentetik vakada rapordaki CG, CKD-EPI kreatinin ve (varsa) sistatin C değerleri, bağımsız formül hesabıyla eşleşti ve raporda doz önerisi yoktu: **24/24** (%100)

## 5. Gerçek LLM ölçümleri (Ollama)

- **Model: llama3.2** — 60 vaka; durum dağılımı: {'GECTI': 2, 'ENGELLENDI': 50, 'ATLANDI': 6, 'EKSIK_ALAN': 2}
  - LLM çağrılan ve yanıt alınan: 52; denetimden **geçen** 2/52 (%4; %95 GA %1–%13), **engellenen** 50/52 (%96; %95 GA %87–%99)
  - Engelleme nedenleri: {'Kaynak atfı yok': 49, 'Sayısal tutarsızlık': 26, 'Uzman onayı vurgusu yok': 11, 'Doz veya dozaj ifadesi içeriyor': 4}
  - Yanıt alınamayan (zaman aşımı vb.): 0; ayrıntı: `data/llm_ozet_llama3.2.jsonl`

### Yalnız-LLM kolu (60 vaka) ve kör puanlama

- Yalnız-LLM kolu için **sınırlı, otomatik ölçüm** yapıldı (uzman puanlaması DEĞİL): `LLM_OTOMATIK_OLCUM_llama3.2.md`.
- **Uzman referansı ve kör puanlama henüz yapılmadı** (plan: `docs/UZMAN_PUANLAMA_PLANI.md`); bu nedenle iki kolun doz uyumu, kritik hata ve kaynak desteği karşılaştırması uzman puanlamasıyla doğrulanmamıştır.

- Daha büyük model (ör. 8B) karşılaştırması henüz yapılmadı (`model_karsilastirma.ps1`).


## Sınırlılıklar

- RAG ve LLM denetim test setleri yazar tarafından hazırlanmış küçük setlerdir; sonuçlar genellenemez.
- Hesap sadakati testi, aynı formüllerin ayrı bir uygulamasıyla karşılaştırır; klinik doğruluk kanıtı değildir.
- Etiket dozları ve KÜB karşılaştırması bu betiğin kapsamı dışındadır (README → Sınırlılıklar).
