// Bu dosya tools/build_data.py ile python/data/*.json dosyalarından üretilir; elle düzenlemeyin.
(function (r) {
  var D = {
 "doz": {
  "meropenem": {
   "ad": "Meropenem",
   "takma_adlar": [
    "meropenem",
    "merrem",
    "meronem"
   ],
   "kaynak": {
    "baslik": "Meropenem for Injection, USP (I.V.) – ABD ilaç etiketi (Hospira/Pfizer), revizyon 05/2022, Bölüm 2.2 Tablo 1",
    "url": "https://labeling.pfizer.com/ShowLabeling.aspx?id=18351",
    "erisim": "05.12.2026"
   },
   "olcut": "Cockcroft-Gault ile hesaplanan kreatinin klerensi",
   "kolonlar": [
    "500 mg her 8 saat (komplike deri ve yumuşak doku enfeksiyonu)",
    "1 g her 8 saat (karın içi enfeksiyon; P. aeruginosa'lı deri/yumuşak doku enfeksiyonu)"
   ],
   "bantlar": [
    {
     "etiket": "> 50 mL/dk",
     "alt": 50,
     "alt_dahil": false,
     "etiket_metni": "önerilen doz, 8 saatte bir",
     "sonuc": [
      "500 mg her 8 saat",
      "1 g her 8 saat"
     ]
    },
    {
     "etiket": "26–50 mL/dk",
     "alt": 26,
     "alt_dahil": true,
     "etiket_metni": "önerilen doz, 12 saatte bir",
     "sonuc": [
      "500 mg her 12 saat",
      "1 g her 12 saat"
     ]
    },
    {
     "etiket": "10–25 mL/dk",
     "alt": 10,
     "alt_dahil": true,
     "etiket_metni": "önerilen dozun yarısı, 12 saatte bir",
     "sonuc": [
      "250 mg her 12 saat",
      "500 mg her 12 saat"
     ]
    },
    {
     "etiket": "< 10 mL/dk",
     "alt": null,
     "alt_dahil": true,
     "etiket_metni": "önerilen dozun yarısı, 24 saatte bir",
     "sonuc": [
      "250 mg her 24 saat",
      "500 mg her 24 saat"
     ]
    }
   ],
   "notlar": [
    "Etikete göre klerens ≤ 50 mL/dk ise doz azaltılmalıdır; ileri yaşta da nöbet riski nedeniyle doz ayarı önerilir.",
    "Yarım doz değerleri (250 mg ve 500 mg), etiketteki \"önerilen dozun yarısı\" ifadesinden hesaplanmıştır.",
    "Etiketteki aralıklar tam sayıdır; aralar arasındaki değerler (örn. 25,5) muhafazakâr olarak alt banda atanır.",
    "Hemodiyaliz ve periton diyalizi için etikette yeterli bilgi yoktur; bu tablo diyaliz hastalarına uygulanamaz."
   ],
   "kub_durum": "uyumlu",
   "kub_uyari": "Bu tablo ABD etiketinden alınmıştır; Türkiye KÜB'ü ile fark yoktur (docs/KUB_karsilastirma.md). PDF/sayfa no doğrulaması bekleniyor.",
   "ozgun_alintilar": [
    {
     "bolum": "Bölüm 2.2 / 8.6 (DailyMed)",
     "metin": "Dosage should be reduced in patients with creatinine clearance of 50 mL/min or less.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=31dd2160-7dbd-51fa-e054-00144ff88e88&audience=consumer"
    },
    {
     "bolum": "Bölüm 2.2 (DailyMed)",
     "metin": "Renal Impairment: Dose adjustment is necessary, if creatinine clearance is 50 mL/min or less. (2.2, 8.6)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=31dd2160-7dbd-51fa-e054-00144ff88e88&audience=consumer"
    },
    {
     "bolum": "Bölüm 2.2 (DailyMed / FDA)",
     "metin": "There is inadequate information regarding the use of meropenem for injection in patients on hemodialysis or peritoneal dialysis.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=3b952a55-6ef7-45c8-be21-16eefe37ec2e"
    },
    {
     "bolum": "Bölüm 8.6 / Uyarılar (DailyMed / FDA)",
     "metin": "For patients with varying degrees of renal impairment, the incidence of heart failure, kidney failure, seizure and shock reported irrespective of relationship to meropenem for injection, increased in patients with moderately severe renal impairment (creatinine clearance greater than 10 to 26 mL/min)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=3b952a55-6ef7-45c8-be21-16eefe37ec2e"
    }
   ]
  },
  "sefepim": {
   "ad": "Sefepim (cefepime)",
   "takma_adlar": [
    "sefepim",
    "cefepime",
    "cefepim",
    "maxipime"
   ],
   "kaynak": {
    "baslik": "MAXIPIME (cefepime) for Injection – ABD ilaç etiketi (Hospira), revizyon 08/2021, Bölüm 2.3 Tablo 2",
    "url": "https://labeling.pfizer.com/ShowLabeling.aspx?id=4383",
    "erisim": "05.12.2026"
   },
   "olcut": "Cockcroft-Gault ile hesaplanan kreatinin klerensi",
   "kolonlar": [
    "500 mg her 12 saat",
    "1 g her 12 saat",
    "2 g her 12 saat",
    "2 g her 8 saat"
   ],
   "bantlar": [
    {
     "etiket": "> 60 mL/dk",
     "alt": 60,
     "alt_dahil": false,
     "etiket_metni": "doz ayarı gerekmez",
     "sonuc": [
      "500 mg her 12 saat",
      "1 g her 12 saat",
      "2 g her 12 saat",
      "2 g her 8 saat"
     ]
    },
    {
     "etiket": "30–60 mL/dk",
     "alt": 30,
     "alt_dahil": true,
     "etiket_metni": "idame şeması",
     "sonuc": [
      "500 mg her 24 saat",
      "1 g her 24 saat",
      "2 g her 24 saat",
      "2 g her 12 saat"
     ]
    },
    {
     "etiket": "11–29 mL/dk",
     "alt": 11,
     "alt_dahil": true,
     "etiket_metni": "idame şeması",
     "sonuc": [
      "500 mg her 24 saat",
      "500 mg her 24 saat",
      "1 g her 24 saat",
      "2 g her 24 saat"
     ]
    },
    {
     "etiket": "< 11 mL/dk",
     "alt": null,
     "alt_dahil": true,
     "etiket_metni": "idame şeması",
     "sonuc": [
      "250 mg her 24 saat",
      "250 mg her 24 saat",
      "500 mg her 24 saat",
      "1 g her 24 saat"
     ]
    }
   ],
   "notlar": [
    "Etikete göre klerens ≤ 60 mL/dk ise doz ayarlanmalıdır; başlangıç dozu klerens > 60 ile aynıdır (diyaliz hastaları hariç).",
    "Etiket, böbrek yetmezliğinde ayarlanmamış dozlarda yaşlı hastalarda ağır nörolojik olaylar (ensefalopati, miyoklonus, nöbet) bildirildiğini belirtir; uygun doz ayarında bile nörotoksisite görülebilir.",
    "Etiketteki aralıklar tam sayıdır; aralar arasındaki değerler (örn. 29,5) muhafazakâr olarak alt banda atanır.",
    "Hemodiyaliz ve periton diyalizi için etikette ayrı şemalar vardır; bu tablo diyaliz hastalarına uygulanamaz."
   ],
   "kub_durum": "kismen_farkli",
   "kub_uyari": "Bu tablo ABD etiketinden alınmıştır; Türkiye KÜB'ü ile kısmen fark vardır (51–60 mL/dk aralığında ürüne göre değişir; docs/KUB_karsilastirma.md).",
   "ozgun_alintilar": [
    {
     "bolum": "Bölüm 2.3 (DailyMed)",
     "metin": "Patients with Renal Impairment: Adjust dose in patients with CrCL less than or equal to 60 mL/min. (2.3)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=f776421b-bd46-4664-b9ff-533d805e1277&type=pdf"
    },
    {
     "bolum": "Uyarılar ve Önlemler (DailyMed / Pfizer MAXIPIME)",
     "metin": "If neurotoxicity associated with cefepime therapy occurs, discontinue cefepime and institute appropriate supportive measures.",
     "url": "https://labeling.pfizer.com/ShowLabeling.aspx?id=4383"
    },
    {
     "bolum": "Nörotoksisite / Uyarılar (DailyMed / FDA)",
     "metin": "encephalopathy, myoclonus, and seizures.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=1eb8794e-2502-43cc-8a32-dcba78031f15"
    }
   ]
  },
  "siprofloksasin": {
   "ad": "Siprofloksasin (tablet)",
   "takma_adlar": [
    "siprofloksasin",
    "ciprofloksasin",
    "ciprofloxacin",
    "ciprobay",
    "cipro"
   ],
   "kaynak": {
    "baslik": "Ciprofloxacin Tablets – ABD ilaç etiketi (Hikma), revizyon 10/2024, Bölüm 2.3 (DailyMed)",
    "url": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3b3d22dc-df09-4910-8c9b-1204eeedbd68",
    "erisim": "07.12.2026"
   },
   "olcut": "Cockcroft-Gault ile hesaplanan kreatinin klerensi",
   "kolonlar": [
    "Olağan doz (etiket Tablo 1: enfeksiyona göre 250–750 mg her 12 saat)"
   ],
   "bantlar": [
    {
     "etiket": "> 50 mL/dk",
     "alt": 50,
     "alt_dahil": false,
     "etiket_metni": "doz ayarı gerekmez",
     "sonuc": [
      "Olağan doz (doz ayarı gerekmez)"
     ]
    },
    {
     "etiket": "30–50 mL/dk",
     "alt": 30,
     "alt_dahil": true,
     "etiket_metni": "etiketin renal doz şeması",
     "sonuc": [
      "250–500 mg her 12 saat"
     ]
    },
    {
     "etiket": "5–29 mL/dk",
     "alt": 5,
     "alt_dahil": true,
     "etiket_metni": "etiketin renal doz şeması",
     "sonuc": [
      "250–500 mg her 18 saat"
     ]
    },
    {
     "etiket": "< 5 mL/dk",
     "alt": null,
     "alt_dahil": true,
     "etiket_metni": "etikette diyaliz dışı hastalar için doz tanımlı değil",
     "sonuc": [
      "Tanımlı değil (diyaliz hastaları: 250–500 mg her 24 saat, diyaliz sonrası)"
     ]
    }
   ],
   "notlar": [
    "Bu tablo ağızdan (tablet) kullanım içindir; intravenöz form için etiket ayrıdır.",
    "Etiketin kutulu uyarısı: tendinit ve tendon rüptürü, periferik nöropati, merkezi sinir sistemi etkileri ve miyastenia gravis alevlenmesi; bilinen miyastenia gravis öyküsünde kaçınılması önerilir.",
    "Etiketteki aralıklar tam sayıdır; aralar arasındaki değerler (örn. 29,5) muhafazakâr olarak alt banda atanır.",
    "Hemodiyaliz ve periton diyalizi hastaları için etikette ayrı doz vardır; bu tablo diyaliz hastalarına uygulanamaz."
   ],
   "form_disi_anahtarlar": [
    "iv",
    "i.v",
    "intravenoz",
    "intraven",
    "damar",
    "infuzyon"
   ],
   "form_notu": "Bu tablo yalnızca tablet içindir; ilaç adında intravenöz form ifadesi varsa tablo gösterilmez.",
   "kub_durum": "farkli",
   "kub_uyari": "Bu tablo ABD etiketinden alınmıştır; Türkiye KÜB'ü ile fark vardır (KÜB <30 mL/dk için 24 saatte bir der; docs/KUB_karsilastirma.md).",
   "ozgun_alintilar": [
    {
     "bolum": "Kutulu Uyarı / Boxed Warning (DailyMed / FDA)",
     "metin": "WARNING: SERIOUS ADVERSE REACTIONS INCLUDING TENDINITIS, TENDON RUPTURE, PERIPHERAL NEUROPATHY, CENTRAL NERVOUS SYSTEM EFFECTS AND EXACERBATION OF MYASTHENIA GRAVIS.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=15755a35-e29a-47c1-89ab-e6645bb3ade9&type=display"
    },
    {
     "bolum": "Kutulu Uyarı / Tendinit (DailyMed / FDA)",
     "metin": "The risk of developing fluoroquinolone-associated tendinitis and tendon rupture is increased in patients over 60 years of age, in patients taking corticosteroid drugs, and in patients with kidney, heart or lung transplants.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=15755a35-e29a-47c1-89ab-e6645bb3ade9&type=display"
    },
    {
     "bolum": "Kutulu Uyarı / Tendinit Yönetimi (DailyMed / FDA)",
     "metin": "Discontinue ciprofloxacin immediately if the patient experiences pain, swelling, inflammation or rupture of a tendon.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=41206a0f-7a5b-6a12-e063-6394a90a58b1&type=display"
    }
   ]
  },
  "piperasilin": {
   "ad": "Piperasilin-tazobaktam",
   "takma_adlar": [
    "piperasilin",
    "piperacillin",
    "tazobaktam",
    "tazobactam",
    "tazocin",
    "zosyn",
    "piptazo",
    "pip-tazo"
   ],
   "kaynak": {
    "baslik": "Piperacillin and Tazobactam for Injection – ABD ilaç etiketi (Wyeth/Pfizer), revizyon 10/2026, Bölüm 2.3 Tablo 1",
    "url": "https://labeling.pfizer.com/showlabeling.aspx?id=1177",
    "erisim": "07.12.2026"
   },
   "olcut": "Cockcroft-Gault ile hesaplanan kreatinin klerensi (diyalizde olmayan hastalar)",
   "kolonlar": [
    "Nozokomiyal pnömoni dışındaki endikasyonlar (olağan: 3,375 g her 6 saat)",
    "Nozokomiyal pnömoni (olağan: 4,5 g her 6 saat)"
   ],
   "bantlar": [
    {
     "etiket": "> 40 mL/dk",
     "alt": 40,
     "alt_dahil": false,
     "etiket_metni": "doz ayarı gerekmez",
     "sonuc": [
      "3,375 g her 6 saat",
      "4,5 g her 6 saat"
     ]
    },
    {
     "etiket": "20–40 mL/dk",
     "alt": 20,
     "alt_dahil": true,
     "etiket_metni": "azaltılmış doz",
     "sonuc": [
      "2,25 g her 6 saat",
      "3,375 g her 6 saat"
     ]
    },
    {
     "etiket": "< 20 mL/dk",
     "alt": null,
     "alt_dahil": true,
     "etiket_metni": "azaltılmış doz",
     "sonuc": [
      "2,25 g her 8 saat",
      "2,25 g her 6 saat"
     ]
    }
   ],
   "notlar": [
    "Değerler toplam piperasilin + tazobaktam gramıdır (örn. 3,375 g = 3 g piperasilin + 0,375 g tazobaktam); 30 dakikalık IV infüzyon.",
    "Etikete göre klerens ≤ 40 mL/dk ve diyaliz hastalarında doz azaltılır; hemodiyaliz ve CAPD için etikette ayrı şemalar vardır, bu tablo diyaliz hastalarına uygulanamaz.",
    "Etiket, vankomisinle birlikte kullanımda akut böbrek hasarı insidansının arttığını ve böbrek işlevinin izlenmesi gerektiğini belirtir (Bölüm 7.3).",
    "Etiket, kritik hasta grubunda piperasilin-tazobaktamın böbrek yetmezliği için bağımsız risk faktörü olduğunu bildirir (Bölüm 5.7) ve böbrek yetmezliğinde nöbet ve nöromüsküler uyarılabilirlik riskini vurgular (Bölüm 5.6)."
   ],
   "kub_durum": "farkli",
   "kub_uyari": "Bu tablo ABD etiketinden alınmıştır; Türkiye KÜB'ü ile fark vardır (KÜB 'maksimum doz' ifadesi kullanır; docs/KUB_karsilastirma.md).",
   "ozgun_alintilar": [
    {
     "bolum": "Bölüm 2.3 (DailyMed)",
     "metin": "Adult Patients with Renal Impairment: Dosage in patients with renal impairment (creatinine clearance ≤40 mL/min) and dialysis patients should be reduced, based on the degree of renal impairment. (2.3)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=7aebc0e6-89db-4ef0-b5ab-d6b3199bcfc4&type=pdf"
    },
    {
     "bolum": "Bölüm 7.3 (DailyMed)",
     "metin": "Co-administration of piperacillin and tazobactam with vancomycin may increase the incidence of acute kidney injury. Monitor kidney function in patients receiving piperacillin and tazobactam and vancomycin. (7.3)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=7aebc0e6-89db-4ef0-b5ab-d6b3199bcfc4&type=pdf"
    },
    {
     "bolum": "Bölüm 5.6 (DailyMed)",
     "metin": "Closely monitor patients with renal impairment or seizure disorders for signs and symptoms of neuromuscular excitability or seizures. (5.6)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=7aebc0e6-89db-4ef0-b5ab-d6b3199bcfc4&type=pdf"
    }
   ]
  }
 },
 "kaynaklar": [
  {
   "id": "dowling2013",
   "baslik": "GFR denklemleri yaşlılarda kreatinin klerensini yüksek tahmin eder",
   "atif": "Dowling vd., 2013, Pharmacotherapy 33(9):912-921",
   "metin": "Yaşlı bireylerde MDRD ve CKD-EPI denklemleri Cockcroft-Gault'a göre kreatinin klerensini daha yüksek tahmin etme eğilimindedir ve renal ilaç dozlamasında doz kategorisi uyumsuzluğuna yol açabilir. Renal doz değerlendirmesinde hangi denklemin kullanıldığı belirtilmelidir.",
   "tur": "literatur"
  },
  {
   "id": "yuan2024",
   "baslik": "Sistatin C ve kreatinin eGFR farkı, kas kütlesi ve kırılganlık",
   "atif": "Yuan vd., 2024, J Am Geriatr Soc 72(10):3163-3170",
   "metin": "İleri yaştaki erkeklerde kreatinin ve sistatin C ile hesaplanan eGFR arasındaki fark kas kütlesi ve kırılganlıkla ilişkilidir. Yaşlılarda yalnızca serum kreatinine güvenmek yetersiz olabilir; kas kütlesi azalması durumunda böbrek işlevi olduğundan iyi görünür.",
   "tur": "literatur"
  },
  {
   "id": "erstad2023",
   "baslik": "Düşük yağsız kütlede ilaç dozlaması ve sistatin C",
   "atif": "Erstad & Nix, 2023, Am J Health-Syst Pharm 80(12):712-718",
   "metin": "Kas atrofisi, yetersiz beslenme ve kronik hastalıkta kreatinine dayalı hesaplar böbrek işlevini olduğundan yüksek gösterebilir ve doz kararlarını etkiler. Sistatin C bazı hastalarda ek bilgi sağlar ancak her ölçümün kendi sınırlılıkları vardır.",
   "tur": "literatur"
  },
  {
   "id": "rybak2020",
   "baslik": "Vankomisin terapötik izlem uzlaşı kılavuzu",
   "atif": "Rybak vd., 2020, Am J Health-Syst Pharm 77(11):835-864",
   "metin": "Ciddi MRSA enfeksiyonlarında vankomisin için tek bir kan düzeyi yerine AUC temelli izlem önerilir. Maruziyet ile nefrotoksisite ilişkilidir; farmakokinetik hesaplar ayrı araçlarla ve uzman denetiminde yürütülmelidir.",
   "tur": "literatur"
  },
  {
   "id": "awdishu2016",
   "baslik": "Böbrek işlevine duyarlı gerçek zamanlı reçete uyarıları",
   "atif": "Awdishu vd., 2016, J Am Med Inform Assoc 23(3):609-616",
   "metin": "Böbrek hastalığında elektronik reçete sırasında verilen gerçek zamanlı uyarılar uygun doz düzenleme veya ilaç kesme oranını artırmıştır (müdahale %17, kontrol %5,7). Yeni reçete anındaki uyarılar daha etkilidir.",
   "tur": "literatur"
  },
  {
   "id": "eyre2026",
   "baslik": "Kılavuza dayalı RAG antibiyotik sohbet sistemi değerlendirmesi",
   "atif": "Eyre vd., 2026, J Infect 93(2):106789",
   "metin": "Yerel antibiyotik kılavuzlarına dayalı RAG sisteminde simüle soruların %87'si tamamen doğru bulunmuştur; ancak böbrek fonksiyon bozukluğu gibi karmaşık koşullarda hatalar sürmüştür. Klinisyen onayı olmadan güvenli doz kararı garanti edilemez.",
   "tur": "literatur"
  },
  {
   "id": "ioannou2026",
   "baslik": "Böbrek işlevine göre uygunsuz antimikrobiyal dozlama",
   "atif": "Ioannou vd., 2026, Medicina 62(4):743",
   "metin": "Üçüncü basamak hastanede 235 hastanın %15,7'sinde en az bir uygunsuz antimikrobiyal doz saptanmıştır; hatalı dozlanan grubun yaş ortalaması daha yüksektir.",
   "tur": "literatur"
  },
  {
   "id": "liu2025",
   "baslik": "Biyomedikal LLM uygulamalarında RAG meta-analizi",
   "atif": "Liu vd., 2025, J Am Med Inform Assoc 32(4):605-615",
   "metin": "RAG eklenmesi temel LLM'e göre olumlu etki göstermiştir (OR 1,35; %95 GA 1,19-1,53); bu doğrudan %35 doğruluk artışı demek değildir ve belirli bir ilaç doz kararı için tek başına kanıt sayılmaz.",
   "tur": "literatur"
  },
  {
   "id": "collaco2026",
   "baslik": "Sağlıkta Agentic AI kapsam derlemesi",
   "atif": "Collaco vd., 2026, npj Digit Med 9:345",
   "metin": "Agentic AI için hasta içeren klinik kanıt çok sınırlıdır; her araç kullanan dil modeli gelişmiş ajan sayılamaz ve gerçek kullanım için güvenlik denetimi gerekir.",
   "tur": "literatur"
  },
  {
   "id": "yang2026",
   "baslik": "Tıpta RAG kapsam derlemesi: teknik uygulamalar ve etik",
   "atif": "Yang vd., 2026, Cell Rep Med, 102927",
   "metin": "251 tıbbi RAG çalışması incelenmiştir. Dış belgelerden bilgi çekmek yanıtları kaynaklara dayandırmayı amaçlar; ancak bilgi getirme başarısı tek başına klinik karar doğruluğunu kanıtlamaz. Farklı hasta gruplarında sınama, güvenlik değerlendirmesi, etik denetim ve çok dillilik bakımından eksikler bildirilmiştir; doğru kaynak seçimi ve uzman doğrulaması gerekir.",
   "tur": "literatur"
  },
  {
   "id": "xu2026",
   "baslik": "Sağlıkta yapay zekâ ajanları kapsamlı derleme",
   "atif": "Xu vd., 2026, J Biomed Inform 179:105045",
   "metin": "200'den fazla çalışma incelenmiştir. Ajan mimarileri birden çok görevi koordine edebilir ancak araştırmaların büyük bölümü test ortamında yapılmıştır. Gerçek hastane süreçleri için veri gizliliği, güvenilirlik, hesap verebilirlik ve ölçülebilir klinik başarı önemlidir; veri doğrulama, kaynak erişimi ve uzman kontrolü ayrı sorumluluklarla tasarlanabilir.",
   "tur": "literatur"
  },
  {
   "id": "chen2025",
   "baslik": "Vankomisin maruziyeti: popülasyon farmakokinetiği, Bayes ve makine öğrenmesi",
   "atif": "Chen vd., 2025, Microbiol Spectr 13(5):e00499-25",
   "metin": "Sepsis hastalarında (MIMIC-IV, 4.059 kişi) popülasyon farmakokinetiği, Bayes, makine öğrenmesi ve hibrit modeller karşılaştırılmıştır. İlaç düzeyi ölçümü varken Bayes modeli en iyi sonucu vermiştir (MAPE %13,37); tek bir model her veri koşulunda en iyi değildir. Güvenli karar desteği dil modeli dışında hesaplama ve farmakokinetik doğrulama araçları gerektirebilir.",
   "tur": "literatur"
  },
  {
   "id": "miao2025",
   "baslik": "Tıp ve hemşirelikte RAG kapsam derlemesi",
   "atif": "Miao vd., 2025, J Med Internet Res 27:e80557",
   "metin": "917 kayıttan 67 çalışma incelenmiştir; altısı ajan tabanlı RAG olarak sınıflanmıştır. Birçok çalışmada akıl yürütme süreçleri, klinik iş akışına uyum ve etik değerlendirme sınırlıdır. Belge arama, klinik bağlamı anlama ve güvenlik denetimi birlikte tasarlanmalıdır.",
   "tur": "literatur"
  },
  {
   "id": "amugongo2025",
   "baslik": "Sağlıkta büyük dil modelleri için RAG sistematik derlemesi",
   "atif": "Amugongo vd., 2025, PLOS Digit Health 4(6):e0000877",
   "metin": "70 çalışma incelenmiştir. Çalışmaların çoğunda İngilizce veriler ve genel amaçlı ticari modeller kullanılmış, performans ölçütleri standart değildir; mahremiyet, önyargı, güvenlik ve açıklanabilirlik yeterince araştırılmamıştır. Kaynak gösterme yararlıdır ancak yalnızca kaynak getiren bir sistem hatasız sayılamaz.",
   "tur": "literatur"
  },
  {
   "id": "etiket-meropenem-bantlar",
   "tur": "etiket",
   "ilac": "meropenem",
   "baslik": "Meropenem etiketi: böbrek işlevine göre doz bantları ve ölçüt",
   "atif": "Meropenem for Injection, USP (I.V.) – ABD ilaç etiketi (Hospira/Pfizer), revizyon 05/2022, Bölüm 2.2 Tablo 1",
   "metin": "Meropenem için etiket, Cockcroft-Gault ile hesaplanan kreatinin klerensi değerine göre şu bantları verir: > 50 mL/dk: önerilen doz, 8 saatte bir; 26–50 mL/dk: önerilen doz, 12 saatte bir; 10–25 mL/dk: önerilen dozun yarısı, 12 saatte bir; < 10 mL/dk: önerilen dozun yarısı, 24 saatte bir."
  },
  {
   "id": "etiket-meropenem-uyarilar",
   "tur": "etiket",
   "ilac": "meropenem",
   "baslik": "Meropenem etiketi: böbrek yetmezliği, yaşlı hasta ve güvenlik uyarıları",
   "atif": "Meropenem for Injection, USP (I.V.) – ABD ilaç etiketi (Hospira/Pfizer), revizyon 05/2022, Bölüm 2.2 Tablo 1",
   "metin": "Etikete göre klerens ≤ 50 mL/dk ise doz azaltılmalıdır; ileri yaşta da nöbet riski nedeniyle doz ayarı önerilir. Yarım doz değerleri (250 mg ve 500 mg), etiketteki \"önerilen dozun yarısı\" ifadesinden hesaplanmıştır. Etiketteki aralıklar tam sayıdır; aralar arasındaki değerler (örn. 25,5) muhafazakâr olarak alt banda atanır. Hemodiyaliz ve periton diyalizi için etikette yeterli bilgi yoktur; bu tablo diyaliz hastalarına uygulanamaz. Özgün etiket alıntısı (Bölüm 2.2 / 8.6 (DailyMed), EN): \"Dosage should be reduced in patients with creatinine clearance of 50 mL/min or less.\" Özgün etiket alıntısı (Bölüm 2.2 (DailyMed), EN): \"Renal Impairment: Dose adjustment is necessary, if creatinine clearance is 50 mL/min or less. (2.2, 8.6)\" Özgün etiket alıntısı (Bölüm 2.2 (DailyMed / FDA), EN): \"There is inadequate information regarding the use of meropenem for injection in patients on hemodialysis or peritoneal dialysis.\" Özgün etiket alıntısı (Bölüm 8.6 / Uyarılar (DailyMed / FDA), EN): \"For patients with varying degrees of renal impairment, the incidence of heart failure, kidney failure, seizure and shock reported irrespective of relationship to meropenem for injection, increased in patients with moderately severe renal impairment (creatinine clearance greater than 10 to 26 mL/min)\"",
   "ozgun_alintilar": [
    {
     "bolum": "Bölüm 2.2 / 8.6 (DailyMed)",
     "metin": "Dosage should be reduced in patients with creatinine clearance of 50 mL/min or less.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=31dd2160-7dbd-51fa-e054-00144ff88e88&audience=consumer"
    },
    {
     "bolum": "Bölüm 2.2 (DailyMed)",
     "metin": "Renal Impairment: Dose adjustment is necessary, if creatinine clearance is 50 mL/min or less. (2.2, 8.6)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=31dd2160-7dbd-51fa-e054-00144ff88e88&audience=consumer"
    },
    {
     "bolum": "Bölüm 2.2 (DailyMed / FDA)",
     "metin": "There is inadequate information regarding the use of meropenem for injection in patients on hemodialysis or peritoneal dialysis.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=3b952a55-6ef7-45c8-be21-16eefe37ec2e"
    },
    {
     "bolum": "Bölüm 8.6 / Uyarılar (DailyMed / FDA)",
     "metin": "For patients with varying degrees of renal impairment, the incidence of heart failure, kidney failure, seizure and shock reported irrespective of relationship to meropenem for injection, increased in patients with moderately severe renal impairment (creatinine clearance greater than 10 to 26 mL/min)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=3b952a55-6ef7-45c8-be21-16eefe37ec2e"
    }
   ]
  },
  {
   "id": "etiket-sefepim-bantlar",
   "tur": "etiket",
   "ilac": "sefepim",
   "baslik": "Sefepim (cefepime) etiketi: böbrek işlevine göre doz bantları ve ölçüt",
   "atif": "MAXIPIME (cefepime) for Injection – ABD ilaç etiketi (Hospira), revizyon 08/2021, Bölüm 2.3 Tablo 2",
   "metin": "Sefepim (cefepime) için etiket, Cockcroft-Gault ile hesaplanan kreatinin klerensi değerine göre şu bantları verir: > 60 mL/dk: doz ayarı gerekmez; 30–60 mL/dk: idame şeması; 11–29 mL/dk: idame şeması; < 11 mL/dk: idame şeması."
  },
  {
   "id": "etiket-sefepim-uyarilar",
   "tur": "etiket",
   "ilac": "sefepim",
   "baslik": "Sefepim (cefepime) etiketi: böbrek yetmezliği, yaşlı hasta ve güvenlik uyarıları",
   "atif": "MAXIPIME (cefepime) for Injection – ABD ilaç etiketi (Hospira), revizyon 08/2021, Bölüm 2.3 Tablo 2",
   "metin": "Etikete göre klerens ≤ 60 mL/dk ise doz ayarlanmalıdır; başlangıç dozu klerens > 60 ile aynıdır (diyaliz hastaları hariç). Etiket, böbrek yetmezliğinde ayarlanmamış dozlarda yaşlı hastalarda ağır nörolojik olaylar (ensefalopati, miyoklonus, nöbet) bildirildiğini belirtir; uygun doz ayarında bile nörotoksisite görülebilir. Etiketteki aralıklar tam sayıdır; aralar arasındaki değerler (örn. 29,5) muhafazakâr olarak alt banda atanır. Hemodiyaliz ve periton diyalizi için etikette ayrı şemalar vardır; bu tablo diyaliz hastalarına uygulanamaz. Özgün etiket alıntısı (Bölüm 2.3 (DailyMed), EN): \"Patients with Renal Impairment: Adjust dose in patients with CrCL less than or equal to 60 mL/min. (2.3)\" Özgün etiket alıntısı (Uyarılar ve Önlemler (DailyMed / Pfizer MAXIPIME), EN): \"If neurotoxicity associated with cefepime therapy occurs, discontinue cefepime and institute appropriate supportive measures.\" Özgün etiket alıntısı (Nörotoksisite / Uyarılar (DailyMed / FDA), EN): \"encephalopathy, myoclonus, and seizures.\"",
   "ozgun_alintilar": [
    {
     "bolum": "Bölüm 2.3 (DailyMed)",
     "metin": "Patients with Renal Impairment: Adjust dose in patients with CrCL less than or equal to 60 mL/min. (2.3)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=f776421b-bd46-4664-b9ff-533d805e1277&type=pdf"
    },
    {
     "bolum": "Uyarılar ve Önlemler (DailyMed / Pfizer MAXIPIME)",
     "metin": "If neurotoxicity associated with cefepime therapy occurs, discontinue cefepime and institute appropriate supportive measures.",
     "url": "https://labeling.pfizer.com/ShowLabeling.aspx?id=4383"
    },
    {
     "bolum": "Nörotoksisite / Uyarılar (DailyMed / FDA)",
     "metin": "encephalopathy, myoclonus, and seizures.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=1eb8794e-2502-43cc-8a32-dcba78031f15"
    }
   ]
  },
  {
   "id": "etiket-siprofloksasin-bantlar",
   "tur": "etiket",
   "ilac": "siprofloksasin",
   "baslik": "Siprofloksasin (tablet) etiketi: böbrek işlevine göre doz bantları ve ölçüt",
   "atif": "Ciprofloxacin Tablets – ABD ilaç etiketi (Hikma), revizyon 10/2024, Bölüm 2.3 (DailyMed)",
   "metin": "Siprofloksasin (tablet) için etiket, Cockcroft-Gault ile hesaplanan kreatinin klerensi değerine göre şu bantları verir: > 50 mL/dk: doz ayarı gerekmez; 30–50 mL/dk: etiketin renal doz şeması; 5–29 mL/dk: etiketin renal doz şeması; < 5 mL/dk: etikette diyaliz dışı hastalar için doz tanımlı değil."
  },
  {
   "id": "etiket-siprofloksasin-uyarilar",
   "tur": "etiket",
   "ilac": "siprofloksasin",
   "baslik": "Siprofloksasin (tablet) etiketi: böbrek yetmezliği, yaşlı hasta ve güvenlik uyarıları",
   "atif": "Ciprofloxacin Tablets – ABD ilaç etiketi (Hikma), revizyon 10/2024, Bölüm 2.3 (DailyMed)",
   "metin": "Bu tablo ağızdan (tablet) kullanım içindir; intravenöz form için etiket ayrıdır. Etiketin kutulu uyarısı: tendinit ve tendon rüptürü, periferik nöropati, merkezi sinir sistemi etkileri ve miyastenia gravis alevlenmesi; bilinen miyastenia gravis öyküsünde kaçınılması önerilir. Etiketteki aralıklar tam sayıdır; aralar arasındaki değerler (örn. 29,5) muhafazakâr olarak alt banda atanır. Hemodiyaliz ve periton diyalizi hastaları için etikette ayrı doz vardır; bu tablo diyaliz hastalarına uygulanamaz. Özgün etiket alıntısı (Kutulu Uyarı / Boxed Warning (DailyMed / FDA), EN): \"WARNING: SERIOUS ADVERSE REACTIONS INCLUDING TENDINITIS, TENDON RUPTURE, PERIPHERAL NEUROPATHY, CENTRAL NERVOUS SYSTEM EFFECTS AND EXACERBATION OF MYASTHENIA GRAVIS.\" Özgün etiket alıntısı (Kutulu Uyarı / Tendinit (DailyMed / FDA), EN): \"The risk of developing fluoroquinolone-associated tendinitis and tendon rupture is increased in patients over 60 years of age, in patients taking corticosteroid drugs, and in patients with kidney, heart or lung transplants.\" Özgün etiket alıntısı (Kutulu Uyarı / Tendinit Yönetimi (DailyMed / FDA), EN): \"Discontinue ciprofloxacin immediately if the patient experiences pain, swelling, inflammation or rupture of a tendon.\"",
   "ozgun_alintilar": [
    {
     "bolum": "Kutulu Uyarı / Boxed Warning (DailyMed / FDA)",
     "metin": "WARNING: SERIOUS ADVERSE REACTIONS INCLUDING TENDINITIS, TENDON RUPTURE, PERIPHERAL NEUROPATHY, CENTRAL NERVOUS SYSTEM EFFECTS AND EXACERBATION OF MYASTHENIA GRAVIS.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=15755a35-e29a-47c1-89ab-e6645bb3ade9&type=display"
    },
    {
     "bolum": "Kutulu Uyarı / Tendinit (DailyMed / FDA)",
     "metin": "The risk of developing fluoroquinolone-associated tendinitis and tendon rupture is increased in patients over 60 years of age, in patients taking corticosteroid drugs, and in patients with kidney, heart or lung transplants.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=15755a35-e29a-47c1-89ab-e6645bb3ade9&type=display"
    },
    {
     "bolum": "Kutulu Uyarı / Tendinit Yönetimi (DailyMed / FDA)",
     "metin": "Discontinue ciprofloxacin immediately if the patient experiences pain, swelling, inflammation or rupture of a tendon.",
     "url": "https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=41206a0f-7a5b-6a12-e063-6394a90a58b1&type=display"
    }
   ]
  },
  {
   "id": "etiket-piperasilin-bantlar",
   "tur": "etiket",
   "ilac": "piperasilin",
   "baslik": "Piperasilin-tazobaktam etiketi: böbrek işlevine göre doz bantları ve ölçüt",
   "atif": "Piperacillin and Tazobactam for Injection – ABD ilaç etiketi (Wyeth/Pfizer), revizyon 10/2026, Bölüm 2.3 Tablo 1",
   "metin": "Piperasilin-tazobaktam için etiket, Cockcroft-Gault ile hesaplanan kreatinin klerensi (diyalizde olmayan hastalar) değerine göre şu bantları verir: > 40 mL/dk: doz ayarı gerekmez; 20–40 mL/dk: azaltılmış doz; < 20 mL/dk: azaltılmış doz."
  },
  {
   "id": "etiket-piperasilin-uyarilar",
   "tur": "etiket",
   "ilac": "piperasilin",
   "baslik": "Piperasilin-tazobaktam etiketi: böbrek yetmezliği, yaşlı hasta ve güvenlik uyarıları",
   "atif": "Piperacillin and Tazobactam for Injection – ABD ilaç etiketi (Wyeth/Pfizer), revizyon 10/2026, Bölüm 2.3 Tablo 1",
   "metin": "Değerler toplam piperasilin + tazobaktam gramıdır (örn. 3,375 g = 3 g piperasilin + 0,375 g tazobaktam); 30 dakikalık IV infüzyon. Etikete göre klerens ≤ 40 mL/dk ve diyaliz hastalarında doz azaltılır; hemodiyaliz ve CAPD için etikette ayrı şemalar vardır, bu tablo diyaliz hastalarına uygulanamaz. Etiket, vankomisinle birlikte kullanımda akut böbrek hasarı insidansının arttığını ve böbrek işlevinin izlenmesi gerektiğini belirtir (Bölüm 7.3). Etiket, kritik hasta grubunda piperasilin-tazobaktamın böbrek yetmezliği için bağımsız risk faktörü olduğunu bildirir (Bölüm 5.7) ve böbrek yetmezliğinde nöbet ve nöromüsküler uyarılabilirlik riskini vurgular (Bölüm 5.6). Özgün etiket alıntısı (Bölüm 2.3 (DailyMed), EN): \"Adult Patients with Renal Impairment: Dosage in patients with renal impairment (creatinine clearance ≤40 mL/min) and dialysis patients should be reduced, based on the degree of renal impairment. (2.3)\" Özgün etiket alıntısı (Bölüm 7.3 (DailyMed), EN): \"Co-administration of piperacillin and tazobactam with vancomycin may increase the incidence of acute kidney injury. Monitor kidney function in patients receiving piperacillin and tazobactam and vancomycin. (7.3)\" Özgün etiket alıntısı (Bölüm 5.6 (DailyMed), EN): \"Closely monitor patients with renal impairment or seizure disorders for signs and symptoms of neuromuscular excitability or seizures. (5.6)\"",
   "ozgun_alintilar": [
    {
     "bolum": "Bölüm 2.3 (DailyMed)",
     "metin": "Adult Patients with Renal Impairment: Dosage in patients with renal impairment (creatinine clearance ≤40 mL/min) and dialysis patients should be reduced, based on the degree of renal impairment. (2.3)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=7aebc0e6-89db-4ef0-b5ab-d6b3199bcfc4&type=pdf"
    },
    {
     "bolum": "Bölüm 7.3 (DailyMed)",
     "metin": "Co-administration of piperacillin and tazobactam with vancomycin may increase the incidence of acute kidney injury. Monitor kidney function in patients receiving piperacillin and tazobactam and vancomycin. (7.3)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=7aebc0e6-89db-4ef0-b5ab-d6b3199bcfc4&type=pdf"
    },
    {
     "bolum": "Bölüm 5.6 (DailyMed)",
     "metin": "Closely monitor patients with renal impairment or seizure disorders for signs and symptoms of neuromuscular excitability or seizures. (5.6)",
     "url": "https://dailymed.nlm.nih.gov/dailymed/getFile.cfm?setid=7aebc0e6-89db-4ef0-b5ab-d6b3199bcfc4&type=pdf"
    }
   ]
  }
 ]
};
  if (typeof module !== "undefined" && module.exports) module.exports = D; else r.GR_DATA = D;
})(typeof window !== "undefined" ? window : this);
