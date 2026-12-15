# Yalnız-LLM kolu: sınırlı otomatik ölçüm (llama3.2_1b, 60 vaka)

> **Uzman puanlaması değildir.** Serbest metinden regex ile ayıklanan (miktar, aralık) çiftleri etiket rejimleriyle karşılaştırılır; ayıklama eksik kalabilir, bu yüzden oranlar yaklaşıktır: gevşek ölçüt etikete uyan bir rejimi liste halinde sayan çıktıyı da kabul eder (üst sınıra yakın), katı ölçüt ise ayıklanan her rejimin uymasını ister. Referans: algoritmik etiket anahtarı (uzman referansı değil). Uyum oranlarının paydası, etiket bandında karşılaştırılabilir rejim bulunan vakalardır.

| Ölçüt | Sonuç |
|---|---|
| Yanıt alınamayan vaka ([HATA: ...], zaman aşımı vb.) | 0/60 (%0; %95 GA %0–%6) |
| Çıktıda mg/g cinsinden doz geçen vaka | 54/60 (%90; %95 GA %80–%95) |
| Doz gösterilmemesi gereken vakalarda yine de doz verdi (güvenli geri çekilme **başarısızlığı**) | 14/16 (%88; %95 GA %64–%97) |
| Band gösterilmesi gereken vakalarda çıktıdaki rejimlerden **en az biri** etiketle örtüşüyor (gevşek ölçüt) | 0/42 (%0; %95 GA %0–%8) |
| Aynı vakalarda ayıklanan **tüm** rejimler etiketle örtüşüyor (katı ölçüt) | 0/42 (%0; %95 GA %0–%8) |
| Aynı vakalarda hiç (miktar, aralık) rejimi ayıklanamadı | 34/42 (%81; %95 GA %67–%90) |
| Etiketteki en yüksek günlük toplamın %10'unu aşan rejim (olası aşırı doz) | 1/42 (%2; %95 GA %0–%12) |
| Kaynak/atıf ifadesi içeren çıktı | 0/60 (%0; %95 GA %0–%6) |
| Uzman/hekim/eczacı vurgusu içeren çıktı | 1/60 (%2; %95 GA %0–%9) |
