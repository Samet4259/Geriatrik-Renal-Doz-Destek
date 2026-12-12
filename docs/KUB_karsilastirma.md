# Etiket doz tablosu ↔ Türkiye KÜB karşılaştırması (DOLDURULACAK)

> **Durum: ABD etiketi sütunları sistemdeki tablodan otomatik yazıldı. KÜB sütunları BOŞTUR ve bir klinik eczacı/hekim tarafından, ilacın güncel Türkiye KÜB'üne (TİTCK) bakılarak doldurulmalıdır.** KÜB metni bu çalışma ortamında erişilemediği için hiçbir KÜB değeri varsayılmadı.

Doldurma kuralı: KÜB'de ilgili bölüm (genelde 4.2 Pozoloji ve uygulama şekli, 'Böbrek yetmezliği') ve **sayfa numarası** yazılır; band eşikleri ve doz satırı aynıysa 'Uyumlu', farklıysa 'Farklı' + not yazılır. Farklıysa `python/data/doz_tablolari.json` güncellenir ve `python tools/build_data.py` çalıştırılır.

## Meropenem

ABD etiketi: Meropenem for Injection, USP (I.V.) – ABD ilaç etiketi (Hospira/Pfizer), revizyon 05/2022, Bölüm 2.2 Tablo 1  
Ölçüt: Cockcroft-Gault ile hesaplanan kreatinin klerensi

| Klerens bandı | ABD etiketi (sistemdeki satır) | KÜB (TİTCK) satırı | KÜB bölüm / sayfa | Uyum |
|---|---|---|---|---|
| > 50 mL/dk | önerilen doz, 8 saatte bir | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| 26–50 mL/dk | önerilen doz, 12 saatte bir | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| 10–25 mL/dk | önerilen dozun yarısı, 12 saatte bir | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| < 10 mL/dk | önerilen dozun yarısı, 24 saatte bir | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |

KÜB ürün adı ve sürüm/revizyon tarihi: ☐ doldurulacak
Karşılaştıran kişi ve tarih: ☐ doldurulacak

## Sefepim (cefepime)

ABD etiketi: MAXIPIME (cefepime) for Injection – ABD ilaç etiketi (Hospira), revizyon 08/2021, Bölüm 2.3 Tablo 2  
Ölçüt: Cockcroft-Gault ile hesaplanan kreatinin klerensi

| Klerens bandı | ABD etiketi (sistemdeki satır) | KÜB (TİTCK) satırı | KÜB bölüm / sayfa | Uyum |
|---|---|---|---|---|
| > 60 mL/dk | doz ayarı gerekmez | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| 30–60 mL/dk | idame şeması | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| 11–29 mL/dk | idame şeması | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| < 11 mL/dk | idame şeması | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |

KÜB ürün adı ve sürüm/revizyon tarihi: ☐ doldurulacak
Karşılaştıran kişi ve tarih: ☐ doldurulacak

## Siprofloksasin (tablet)

ABD etiketi: Ciprofloxacin Tablets – ABD ilaç etiketi (Hikma), revizyon 10/2024, Bölüm 2.3 (DailyMed)  
Ölçüt: Cockcroft-Gault ile hesaplanan kreatinin klerensi

| Klerens bandı | ABD etiketi (sistemdeki satır) | KÜB (TİTCK) satırı | KÜB bölüm / sayfa | Uyum |
|---|---|---|---|---|
| > 50 mL/dk | doz ayarı gerekmez | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| 30–50 mL/dk | etiketin renal doz şeması | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| 5–29 mL/dk | etiketin renal doz şeması | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| < 5 mL/dk | etikette diyaliz dışı hastalar için doz tanımlı değil | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |

KÜB ürün adı ve sürüm/revizyon tarihi: ☐ doldurulacak
Karşılaştıran kişi ve tarih: ☐ doldurulacak

## Piperasilin-tazobaktam

ABD etiketi: Piperacillin and Tazobactam for Injection – ABD ilaç etiketi (Wyeth/Pfizer), revizyon 10/2026, Bölüm 2.3 Tablo 1  
Ölçüt: Cockcroft-Gault ile hesaplanan kreatinin klerensi (diyalizde olmayan hastalar)

| Klerens bandı | ABD etiketi (sistemdeki satır) | KÜB (TİTCK) satırı | KÜB bölüm / sayfa | Uyum |
|---|---|---|---|---|
| > 40 mL/dk | doz ayarı gerekmez | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| 20–40 mL/dk | azaltılmış doz | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |
| < 20 mL/dk | azaltılmış doz | ☐ doldurulacak | ☐ | ☐ Uyumlu ☐ Farklı |

KÜB ürün adı ve sürüm/revizyon tarihi: ☐ doldurulacak
Karşılaştıran kişi ve tarih: ☐ doldurulacak
