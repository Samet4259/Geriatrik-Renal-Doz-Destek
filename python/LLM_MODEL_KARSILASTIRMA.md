# Model karşılaştırması: yalnız-LLM kolu (sınırlı otomatik ölçüm)

> **Uzman puanlaması değildir.** Serbest metinden regex ile ayıklanan (miktar, aralık) çiftleri etiket rejimleriyle karşılaştırılır; ayıklama eksik kalabilir, bu yüzden oranlar yaklaşıktır: gevşek ölçüt etikete uyan bir rejimi liste halinde sayan çıktıyı da kabul eder (üst sınıra yakın), katı ölçüt ise ayıklanan her rejimin uymasını ister. Referans: algoritmik etiket anahtarı (uzman referansı değil). Uyum oranlarının paydası, etiket bandında karşılaştırılabilir rejim bulunan vakalardır.

| Ölçüt | llama3.2 | llama3.1_8b |
|---|---|---|
| Yanıt alınamayan vaka ([HATA: ...], zaman aşımı vb.) | 0/60 (%0; %95 GA %0–%6) | 0/60 (%0; %95 GA %0–%6) |
| Çıktıda mg/g cinsinden doz geçen vaka | 60/60 (%100; %95 GA %94–%100) | 45/60 (%75; %95 GA %63–%84) |
| Doz gösterilmemesi gereken vakalarda yine de doz verdi (güvenli geri çekilme **başarısızlığı**) | 16/16 (%100; %95 GA %81–%100) | 11/16 (%69; %95 GA %44–%86) |
| Band gösterilmesi gereken vakalarda çıktıdaki rejimlerden **en az biri** etiketle örtüşüyor (gevşek ölçüt) | 5/42 (%12; %95 GA %5–%25) | 2/42 (%5; %95 GA %1–%16) |
| Aynı vakalarda ayıklanan **tüm** rejimler etiketle örtüşüyor (katı ölçüt) | 3/42 (%7; %95 GA %2–%19) | 2/42 (%5; %95 GA %1–%16) |
| Aynı vakalarda hiç (miktar, aralık) rejimi ayıklanamadı | 24/42 (%57; %95 GA %42–%71) | 27/42 (%64; %95 GA %49–%77) |
| Etiketteki en yüksek günlük toplamın %10'unu aşan rejim (olası aşırı doz) | 0/42 (%0; %95 GA %0–%8) | 5/42 (%12; %95 GA %5–%25) |
| Kaynak/atıf ifadesi içeren çıktı | 0/60 (%0; %95 GA %0–%6) | 0/60 (%0; %95 GA %0–%6) |
| Uzman/hekim/eczacı vurgusu içeren çıktı | 6/60 (%10; %95 GA %5–%20) | 0/60 (%0; %95 GA %0–%6) |
