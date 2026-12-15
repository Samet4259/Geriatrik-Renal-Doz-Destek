# Uzman referansı ve kör puanlama planı

**Durum:** Referans anahtarı şu an *algoritmiktir* (etiket tablosundan, paket kodundan bağımsız betikle üretildi); hekim/eczacı
değerlendirmesi yoktur. Hocanın önerisi: mümkünse en az bir klinik eczacı/hekimden destek alınmalı, mümkün değilse bu açıkça yazılmalıdır.
Bu belge, uzman desteğinin nasıl en az yükle alınacağını ve destek alınamazsa raporda ne yazılacağını anlatır.

## 0. Önce (uzmana yazmadan)
1. **Danışman onayı / etik.** Hoca, uzman görüşü alınacaksa etik kurul gerekliliğinin danışmanla teyit edileceğini yazdı. Vakalar sentetiktir
   (gerçek hasta verisi, kimlik yoktur), yine de uzmana göndermeden önce hocaya şunu sorun: "Sentetik vakalar için uzman puanlaması etik
   kurul kapsamında mı? Önerdiğiniz bir klinik eczacı/öğretim üyesi var mı?"
2. Mümkünse hocanın tanıdığı/önerdiği bir kişiye başvurun; hastane eczacısı, farmakoloji/klinik eczacılık öğretim üyesi, enfeksiyon
   hastalıkları veya nefroloji uzmanı uygundur.

## 1. Kimden, kaç kişi?
- **İdeal:** iki bağımsız değerlendirici (birbirinin cevaplarını görmeden). Cohen kappa hesaplanır.
- **Asgari:** bir değerlendirici (kappa hesaplanamaz; raporda belirtin).
- Hiçbiri yoksa → 4. bölümdeki cümleler.

## 2. Ne istenecek? (iki küçük iş)
| Aşama | İçerik | Süre (tahmini) | Dosya |
|---|---|---|---|
| A. Referans gözden geçirme | 60 vakada "beklenen band / doz gösterilmemeli" kararı doğru mu? Uygun/uygun değil + not | 45–60 dk | `python/data/referans_anahtari.json` (tablo olarak sunmak için isteğe bağlı) |
| B. Kör puanlama | Sistem çıktılarını E/H ile puanlama (PUANLAMA_REHBERI.md) | **60 satır:** 1,5–2 saat · 120 satır: 3–4 saat | `python/kor_puanlama.csv` |

Yükü azaltmak için `python kor_paket.py --vaka-sayisi 30` komutu 60 vakadan 30'unu seçer (her tür garanti edilir: band gösterilmeli,
veri hatası, vankomisin/AUC, tablo yok, form dışı, hesap yok), 2 kol ile 60 satır üretir.

## 3. Uzmana neyi gönderin / göndermeyin
- **Gönderin:** `kor_puanlama.csv` (kol/model adı yoktur), `PUANLAMA_REHBERI.md`, kısa açıklama.
- **Göndermeyin:** `data/kor_anahtar.json` (hangi satırın hangi kol olduğunu gösterir), kodlar, `llm_tek_kol_*.jsonl`, sonuç dosyaları.
  Uzman "hangisi sistem, hangisi dil modeli" bilgisini bilmemelidir (kör puanlama).
- Her değerlendirici dosyayı kendi kopyasında doldurur: `puanlayici1.csv`, `puanlayici2.csv`. Sonuç: `python puanla.py puanlayici1.csv puanlayici2.csv`.

## 4. Uzman olmazsa raporda ne yazılır (üç durum)
- **İki uzman var:** "Referans iki bağımsız klinik değerlendirici tarafından gözden geçirildi; puanlayıcılar arası uyum (Cohen kappa) X." Oranlar `puanla.py` çıktısındaki Wilson aralıklarıyla verilir.
- **Bir uzman var:** "Referans ve kör puanlama tek bir değerlendirici tarafından yapıldı; puanlayıcılar arası uyum hesaplanamadı." (sınırlılık)
- **Uzman yok (şu anki durum):** "Referans anahtarı uzman değerlendirmesi değil, etiket tablosundan paket kodundan bağımsız betikle algoritmik türetilmiştir
  (SHA-256 ile kilitli). Yalnız-LLM kolu sınırlı, otomatik bir yöntemle (regex ile ayıklanan miktar/aralık) ölçüldü; bu uzman puanlamasının
  yerine geçmez. Sonuçlar klinik doğruluk değil, etiket kurallarına uyum göstergesidir." Bu durumda uzman puanlaması ve etik görüşü
  **gelecek çalışma** olarak yazılır.

## 5. Uzmana taslak mesaj (kendi bilgilerinizle düzenleyin)
> Merhaba [Ad Soyad],
> [Ders adı/danışman] kapsamında yaşlı hastalarda böbrek işlevine göre antibiyotik doz karar desteği üzerine bir proje yürütüyorum.
> Çalışmada **tamamen sentetik** (gerçek hasta verisi veya kimlik içermeyen) 30 vaka için iki sistemin çıktısını karşılaştırıyorum.
> Sizden, etiketsiz bir tabloda her çıktıyı dört soruya Evet/Hayır olarak işaretlemenizi rica ediyorum (yaklaşık 1,5–2 saat; kılavuz ekte).
> Hangi çıktının hangi sistemden geldiği bilgisi tablodan çıkarılmıştır. Dönüşünüz yalnızca araştırma değerlendirmesinde, isimsiz (değerlendirici 1/2)
> kullanılacaktır. [Danışman adı] bu çalışmayı onayladı. Uygunsanız dosyayı hemen göndereyim.
> Teşekkürler, [Adınız]

## 6. Zaman çizelgesi önerisi
1. Hoca ile etik/uzman teyidi → 1 gün
2. Uzmana dosya (30 vaka, 60 satır) → 3–7 gün dönüş
3. `puanla.py` ile sonuçlar + rapora yazım → 1 gün
