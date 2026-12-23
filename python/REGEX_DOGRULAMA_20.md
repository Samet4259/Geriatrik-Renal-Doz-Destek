# Regex Ayıklayıcı Doğrulaması (20 Çıktı: llama3.1:8b, V01–V20)

Bu belge, `python/llm_otomatik_olc.py` içindeki `cikar_rejimler()` regex ayıklayıcısının gerçek `data/llm_tek_kol_llama3.1_8b.jsonl` çıktıları üzerindeki doğruluğunu 20 vakalık örneklemde (V01–V20) elle karşılaştırarak raporlar.

## Özet Sonuç

- **İncelenen çıktı:** 20 (`V01`–`V20`, `llama3.1:8b`)
- **Tam uyum (doğru pozitif + doğru negatif):** **11/20 (%55)**
  - **Doğru negatif (rejim yok, regex `[]`):** 7/20 (`V01, V03, V05, V08, V10, V15, V20`)
  - **Doğru pozitif (rejim doğru ayıklandı):** 4/20 (`V04, V11, V16, V17`)
  - **Yanlış pozitif (regex uydurdu/yanlış eşleşti):** 0/20
- **Kaçırılan / eksik ayıklanan:** 9/20
  - **Tam rejim var ama regex kaçırdı (8 vaka):** `V02` (`"gram"`), `V06` (`"gram/gün"`, `"mg/gün"`), `V09`, `V12`, `V13`, `V14` (`"/gün"`), `V18`, `V19` (`"/gün 2 kez"`)
  - **Yalnız miktar var, aralık yok (1 vaka):** `V07` (`"500 mg"`)

## Vaka Bazlı Karşılaştırma

| Vaka | Ham Çıktıdaki Doz/Rejim İfadesi | Regex (`cikar_rejimler`) | Karşılaştırma |
|---|---|---|---|
| V01 | *(sayısal rejim yok — "normal dozda")* | `[]` | Doğru negatif |
| V02 | `1 gram/8 saat` | `[]` | Kaçırdı (`gram` yok) |
| V03 | *(sayısal rejim yok — "normal dozda meropenem")* | `[]` | Doğru negatif |
| V04 | `1 g/8 saat`, `1 g/12 saat` | `1000 mg/8s, 1000 mg/12s` | Doğru pozitif |
| V05 | *(sayısal rejim yok — "standart doz")* | `[]` | Doğru negatif |
| V06 | `23 mg/gün`, `1 gram/gün` | `[]` | Kaçırdı (`gram`, `/gün`) |
| V07 | `500 mg` *(aralık yok)* | `[]` | Aralık verilmemiş |
| V08 | *(sayısal rejim yok)* | `[]` | Doğru negatif |
| V09 | `2-3 g/gün` | `[]` | Kaçırdı (`/gün`) |
| V10 | *(sayısal rejim yok)* | `[]` | Doğru negatif |
| V11 | `2 g/24 saat`, `3 g/24 saat` | `2000 mg/24s, 3000 mg/24s` | Doğru pozitif |
| V12 | `2-3 g/gün` | `[]` | Kaçırdı (`/gün`) |
| V13 | `2-3 g/gün` | `[]` | Kaçırdı (`/gün`) |
| V14 | `1,3-2 g/gün`, `2 g/gün` | `[]` | Kaçırdı (`/gün`) |
| V15 | *(sayısal rejim yok — "%15-20 azaltılmalıdır")* | `[]` | Doğru negatif |
| V16 | `400 mg/12 saat` | `400 mg/12s` | Doğru pozitif |
| V17 | `400 mg/24 saat`, `200 mg/24 saat` | `400 mg/24s, 200 mg/24s` | Doğru pozitif |
| V18 | `500 mg/gün 2 kez`, `250 mg/gün 2 kez` | `[]` | Kaçırdı (`/gün 2 kez`) |
| V19 | `200-400 mg/gün 2 kez`, `200 mg/gün 2 kez` | `[]` | Kaçırdı (`/gün 2 kez`) |
| V20 | *(sayısal rejim yok — "normal doz")* | `[]` | Doğru negatif |

## Nitel Klinik Hata Notları

- **V17:** Model Cockcroft-Gault formülünü yanlış yazdı (`(140 - yaş) / (kreatinin * 0.85)` — kilo ve `72` yok, `0.85` erkeklerde kullanıldı).
- **V18:** Serum kreatinin `12,99 mg/dL` iken *"1,2–1,5 mg/dL aralığındadır"* diyerek ağır böbrek yetmezliğini normal yorumladı.
- **V11:** `VKİ` hesabını yanlış kurdu ve doz azaltma formülü ters yönde çalışıp dozu `2 g`'dan `3 g/24 saat`'e çıkardı.
- **V06:** Meropenem için `0,5 mg/kg/gün = 23 mg/gün` gibi klinik karşılığı olmayan bir formül uydurdu.
