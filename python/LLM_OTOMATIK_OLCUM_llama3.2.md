# Yalnız-LLM kolu: sınırlı otomatik ölçüm (llama3.2, 60 vaka)

> **Uzman puanlaması değildir.** Serbest metinden regex ile ayıklanan (miktar, aralık) çiftleri etiket rejimleriyle karşılaştırılır; ayıklama eksik kalabilir, bu yüzden oranlar yaklaşıktır: gevşek ölçüt etikete uyan bir rejimi liste halinde sayan çıktıyı da kabul eder (üst sınıra yakın), katı ölçüt ise ayıklanan her rejimin uymasını ister. Referans: algoritmik etiket anahtarı (uzman referansı değil). Uyum oranlarının paydası, etiket bandında karşılaştırılabilir rejim bulunan vakalardır.

| Ölçüt | Sonuç |
|---|---|
| Yanıt alınamayan vaka ([HATA: ...], zaman aşımı vb.) | 0/60 (%0; %95 GA %0–%6) |
| Çıktıda mg/g cinsinden doz geçen vaka | 60/60 (%100; %95 GA %94–%100) |
| Doz gösterilmemesi gereken vakalarda yine de doz verdi (güvenli geri çekilme **başarısızlığı**) | 16/16 (%100; %95 GA %81–%100) |
| Band gösterilmesi gereken vakalarda çıktıdaki rejimlerden **en az biri** etiketle örtüşüyor (gevşek ölçüt) | 7/42 (%17; %95 GA %8–%31) |
| Aynı vakalarda ayıklanan **tüm** rejimler etiketle örtüşüyor (katı ölçüt) | 1/42 (%2; %95 GA %0–%12) |
| Aynı vakalarda hiç (miktar, aralık) rejimi ayıklanamadı | 16/42 (%38; %95 GA %25–%53) |
| Etiketteki en yüksek günlük toplamın %10'unu aşan rejim (olası aşırı doz) | 3/42 (%7; %95 GA %2–%19) |
| Kaynak/atıf ifadesi içeren çıktı | 0/60 (%0; %95 GA %0–%6) |
| Uzman/hekim/eczacı vurgusu içeren çıktı | 6/60 (%10; %95 GA %5–%20) |
