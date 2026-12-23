/* Geriatrik Renal Antibiyotik Karar Destek Sistemi – web sitesi mantığı (DOM'dan bağımsız).
 *
 * index.html bu dosyayı yükler; testler (testler/test_site.js) aynı dosyayı Node'da çalıştırır.
 * Doz tabloları ve kaynaklar data_web.js içindedir (tek kaynak: python/data/*.json).
 * ÖNEMLİ: Reçete üretmez; etiket bandı yalnızca bilgi amaçlı referanstır, uzman onayı gerekir.
 */
(function (root) {
  "use strict";
  const DATA = (typeof module !== "undefined" && module.exports) ? require("./data_web.js") : root.GR_DATA;

  const TR_MAP = { "İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g", "Ü": "u", "ü": "u", "Ö": "o", "ö": "o", "Ç": "c", "ç": "c" };
  function normalize(t) { return String(t || "").replace(/[İIıŞşĞğÜüÖöÇç]/g, (c) => TR_MAP[c]).toLowerCase(); }
  function isUmol(unit) { return String(unit || "").toLowerCase().indexOf("mol") !== -1; }

      function validateCase(d) {
        const errors = [];
        const warnings = [];

        const identityRegexes = [
          /\b\d{11}\b/,
          /\b0?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b/,
          /[\w.-]+@[\w.-]+\.\w+/
        ];
        const combined = `${d.notes} ${d.indication} ${d.currentRegimen} ${d.antibiotic}`;   // antibiyotik alanı da serbest metindir
        if (identityRegexes.some((rx) => rx.test(combined))) {
          errors.push("Kimlik belirleyici veri (telefon, e-posta veya 11 haneli numara) tespit edildi. Yalnızca kimliksiz veri girin.");
        }

        if (d.age === null || Number.isNaN(d.age)) {
          errors.push("Yaş alanı boş bırakılamaz (65–120 arası geriatrik kayıt).");
        } else if (!Number.isInteger(d.age) || d.age < 65 || d.age > 120) {
          errors.push(`Bu prototip geriatrik (65 yaş ve üzeri) kayıtlar içindir; girilen yaş (${d.age}) 65–120 aralığında olmalıdır.`);
        }

        if (!d.antibiotic.trim()) {
          errors.push("Antibiyotik adı girilmelidir.");
        }

        if (d.weightKg !== null) {
          if (Number.isNaN(d.weightKg) || d.weightKg < 25 || d.weightKg > 250) {
            errors.push("Kilo değeri 25–250 kg aralığında olmalıdır.");
          }
        }

        if (d.heightCm !== null) {
          if (Number.isNaN(d.heightCm) || d.heightCm < 120 || d.heightCm > 220) {
            errors.push("Boy değeri 120–220 cm aralığında olmalıdır.");
          }
        }

        if (d.creatinine !== null) {
          if (Number.isNaN(d.creatinine) || d.creatinine <= 0) {
            errors.push("Serum kreatinin değeri pozitif sayı olmalıdır.");
          } else if (!isUmol(d.creatinineUnit) && d.creatinine > 20) {
            errors.push("Serum kreatinin (mg/dL) 20'nin üzerinde: birim µmol/L olabilir. Birimi düzeltin; hesap yapılmadı.");
          } else if (isUmol(d.creatinineUnit) && d.creatinine < 20) {
            warnings.push("Serum kreatinin (µmol/L) olağandışı düşük görünüyor; birim mg/dL olabilir mi?");
          }
        }

        if (d.cystatinC !== null) {
          if (Number.isNaN(d.cystatinC) || d.cystatinC <= 0) {
            errors.push("Sistatin C değeri pozitif sayı olmalıdır.");
          } else if (d.cystatinC < 0.3 || d.cystatinC > 10) {
            errors.push("Sistatin C (mg/L) 0,3–10 aralığı dışında; ölçüm birimini doğrulayın. Hesap yapılmadı.");
          }
        }

        if (!d.indication.trim()) {
          warnings.push("Enfeksiyon / endikasyon bilgisi girilmedi.");
        }
        if (!d.currentRegimen.trim()) {
          warnings.push("Mevcut doz / uygulama bilgisi girilmedi.");
        }
        if (d.creatinine === null && d.cystatinC === null && d.reportedRenalValue === null) {
          warnings.push("Kreatinin, sistatin C veya bildirilen renal fonksiyon değeri girilmedi.");
        }
        if (d.reportedRenalValue === null) {
          warnings.push("Bildirilen eGFR/CrCl değeri girilmedi. Aşağıdaki kontrol hesabı yalnızca bilgi amaçlıdır; reçete oluşturmaz.");
        } else if (Number.isNaN(d.reportedRenalValue) || d.reportedRenalValue <= 0 || d.reportedRenalValue > 200) {
          errors.push("Bildirilen eGFR/CrCl değeri 1–200 aralığında olmalıdır.");
        }

        return { errors, warnings };
      }


      const ESIK = {
        denklemFarki: 0.30,        // eGFR ile Cockcroft-Gault arasındaki göreli fark
        sistatinKreatinin: 0.80,   // sistatin C tabanlı / kreatinin tabanlı oran
        bildirilenToleransCG: 0.25,
        bildirilenToleransAralik: 0.20,
        agirlikOrani: 1.20,         // gerçek kilo / ideal kilo bu oranı aşarsa düzeltilmiş kilo hesabı eklenir
        bmiDusuk: 18.5
      };

      function cockcroftGault(age, kg, scr, female) {
        const v = ((140 - age) * kg) / (72 * scr);
        return female ? v * 0.85 : v;
      }
      function ckdEpi2021Cr(age, scr, female) {
        const k = female ? 0.7 : 0.9;
        const a = female ? -0.241 : -0.302;
        const r = scr / k;
        return 142 * Math.pow(Math.min(r, 1), a) * Math.pow(Math.max(r, 1), -1.2) * Math.pow(0.9938, age) * (female ? 1.012 : 1);
      }
      function ckdEpi2012Cys(age, scys, female) {
        const r = scys / 0.8;
        return 133 * Math.pow(Math.min(r, 1), -0.499) * Math.pow(Math.max(r, 1), -1.328) * Math.pow(0.996, age) * (female ? 0.932 : 1);
      }
      function ckdEpi2021CrCys(age, scr, scys, female) {
        const k = female ? 0.7 : 0.9;
        const a = female ? -0.219 : -0.144;
        const rc = scr / k;
        const rs = scys / 0.8;
        return 135 * Math.pow(Math.min(rc, 1), a) * Math.pow(Math.max(rc, 1), -0.544) *
               Math.pow(Math.min(rs, 1), -0.323) * Math.pow(Math.max(rs, 1), -0.778) *
               Math.pow(0.9961, age) * (female ? 0.963 : 1);
      }
      function mdrd(age, scr, female) {
        return 175 * Math.pow(scr, -1.154) * Math.pow(age, -0.203) * (female ? 0.742 : 1);
      }

      function evreSirasi(ml) { return ml >= 60 ? 0 : ml >= 30 ? 1 : ml >= 15 ? 2 : 3; }
      const EVRE_ADLARI = ["Hafif / normal (≥60)", "Orta (30–59)", "Ciddi (15–29)", "Yetmezlik (<15)"];

      function calcRenalEstimates(d, hasErrors) {
        const out = { items: [], flags: [], notes: [], lowest: null, critical: false };

        if (hasErrors) {
          out.notes.push("Veri doğrulama hataları nedeniyle kontrol hesabı yapılmadı.");
          return out;
        }
        if (d.sex !== "Kadın" && d.sex !== "Erkek") {
          out.notes.push("Cinsiyet seçilmediği için kontrol hesabı yapılamadı (denklemler cinsiyete bağlıdır).");
          return out;
        }
        const female = d.sex === "Kadın";
        const scr = d.creatinine === null ? null : (isUmol(d.creatinineUnit) ? d.creatinine / 88.4 : d.creatinine);
        const scys = d.cystatinC;

        if (scr === null && scys === null) {
          out.notes.push("Kreatinin ve sistatin C girilmediği için kontrol hesabı yapılamadı.");
          return out;
        }

        const bsa = (d.heightCm !== null && d.weightKg !== null) ? Math.sqrt(d.heightCm * d.weightKg / 3600) : null;
        const ibw = d.heightCm !== null ? (female ? 45.5 : 50) + 2.3 * Math.max(d.heightCm / 2.54 - 60, 0) : null;
        const adjBw = (ibw !== null && d.weightKg !== null && d.weightKg > ESIK.agirlikOrani * ibw) ? ibw + 0.4 * (d.weightKg - ibw) : null;
        out.meta = { bsa: bsa, ibw: ibw, adjBw: adjBw };
        const egfrItem = (id, name, v173) => ({
          id: id, name: name, ml173: v173,
          value: bsa ? v173 * bsa / 1.73 : v173,
          unit: bsa ? "mL/dk (BSA'ya göre)" : "mL/dk/1,73 m²"
        });

        if (scr !== null && d.weightKg !== null) {
          out.items.push({ id: "cg", name: "Cockcroft-Gault (gerçek kilo)", value: cockcroftGault(d.age, d.weightKg, scr, female), unit: "mL/dk" });
          if (adjBw !== null) {
            out.items.push({ id: "cgAdj", name: "Cockcroft-Gault (düzeltilmiş kilo)", value: cockcroftGault(d.age, adjBw, scr, female), unit: "mL/dk" });
          }
        } else if (scr !== null) {
          out.notes.push("Kilo girilmediği için Cockcroft-Gault hesaplanamadı.");
        }
        if (scr !== null) {
          out.items.push(egfrItem("ckdCr", "CKD-EPI 2021 (kreatinin)", ckdEpi2021Cr(d.age, scr, female)));
          out.items.push(egfrItem("mdrd", "MDRD", mdrd(d.age, scr, female)));
        }
        if (scys !== null) {
          out.items.push(egfrItem("cys", "CKD-EPI 2012 (sistatin C)", ckdEpi2012Cys(d.age, scys, female)));
        }
        if (scr !== null && scys !== null) {
          out.items.push(egfrItem("crcys", "CKD-EPI 2021 (kreatinin + sistatin C)", ckdEpi2021CrCys(d.age, scr, scys, female)));
        }

        const by = {};
        out.items.forEach((i) => { by[i.id] = i; });
        const r0 = (x) => Math.round(x);

        // 1) Düşük kas kütlesi şüphesi: sistatin C tabanlı değer kreatinin tabanlıdan belirgin düşük
        if (by.cys && by.ckdCr && by.cys.value < ESIK.sistatinKreatinin * by.ckdCr.value) {
          const fark = Math.round((1 - by.cys.value / by.ckdCr.value) * 100);
          out.flags.push({
            kod: "DUSUK_KAS_OLASILIGI", critical: true,
            text: `Sistatin C tabanlı eGFR (${r0(by.cys.value)}) kreatinin tabanlıdan (${r0(by.ckdCr.value)}) yaklaşık %${fark} düşük: düşük kas kütlesi ve kreatininin böbrek işlevini olduğundan iyi göstermesi olasılığı vardır; tek bir değere güvenilmemelidir (Yuan vd., 2024; Erstad & Nix, 2023).`
          });
        }

        // 2) Denklem uyumsuzluğu: eGFR denklemleri ile Cockcroft-Gault arasında büyük fark
        if (by.cg) {
          ["ckdCr", "mdrd"].forEach((id) => {
            const x = by[id];
            if (x && Math.abs(x.value - by.cg.value) / by.cg.value > ESIK.denklemFarki) {
              out.flags.push({
                kod: "DENKLEM_UYUMSUZLUGU", critical: true,
                text: `${x.name} (${r0(x.value)}) ile Cockcroft-Gault (${r0(by.cg.value)}) arasında %${Math.round(Math.abs(x.value - by.cg.value) / by.cg.value * 100)} fark var; hangi denklemin kullanıldığı doz kararını değiştirebilir (Dowling vd., 2013).`
              });
            }
          });
        }

        // 3) Yöntemler arası kategori farkı
        const siralar = out.items.map((i) => evreSirasi(i.value));
        const enIyi = Math.min(...siralar);
        const enKotu = Math.max(...siralar);
        if (out.items.length > 1 && enIyi !== enKotu) {
          out.flags.push({
            kod: "KATEGORI_FARKI", critical: true,
            text: `Hesaplama yöntemine göre böbrek işlevi kategorisi değişiyor (en iyimser: ${EVRE_ADLARI[enIyi]}; en kötümser: ${EVRE_ADLARI[enKotu]}). Yöntem seçimi uzman tarafından gerekçelendirilmelidir (Dowling vd., 2013).`
          });
        }

        // Bant karşılaştırması için YALNIZCA mL/dk cinsinden değerler: Cockcroft-Gault (gerçek/düzeltilmiş kilo)
        // ve boy biliniyorsa BSA ile çevrilmiş eGFR. Boy yoksa eGFR (mL/dk/1,73 m²) bant seçimine girmez.
        const mlItems = out.items.filter((i) => i.id === "cg" || i.id === "cgAdj" || bsa !== null);
        out.lowestBand = mlItems.length > 0 ? Math.min(...mlItems.map((i) => i.value)) : null;

        // 4) En düşük tahmin < 30 (bilgi amaçlı bayrak; birimler karışık olabilir, bant seçiminde kullanılmaz)
        out.lowest = Math.min(...out.items.map((i) => i.value));
        if (out.lowest < 30) {
          out.flags.push({
            kod: "KLERENS_30_ALTI", critical: true,
            text: `En düşük kontrol tahmini ${r0(out.lowest)} (<30): böbrekten atılan antibiyotiklerde yakın uzman değerlendirmesi gerekir.`
          });
        }

        // 5) Kullanıcının bildirdiği değer ile kontrol hesabının karşılaştırılması
        if (d.reportedRenalValue !== null && !Number.isNaN(d.reportedRenalValue) && out.items.length > 0) {
          const tur = d.renalValueType;
          if (tur.indexOf("Cockcroft") !== -1 && by.cg) {
            const g = Math.abs(d.reportedRenalValue - by.cg.value) / by.cg.value;
            if (g > ESIK.bildirilenToleransCG) {
              out.flags.push({ kod: "BILDIRILEN_FARKLI", critical: false,
                text: `Bildirilen CrCl (${d.reportedRenalValue}) ile hesaplanan Cockcroft-Gault (${r0(by.cg.value)}) arasında %${Math.round(g * 100)} fark var; girilen değeri, birimi ve kiloyu kontrol edin.` });
            }
          } else if (tur.indexOf("Cockcroft") === -1) {
            const egfrler = out.items.filter((i) => i.id !== "cg").map((i) => i.value);
            if (egfrler.length > 0) {
              const alt = Math.min(...egfrler) * (1 - ESIK.bildirilenToleransAralik);
              const ust = Math.max(...egfrler) * (1 + ESIK.bildirilenToleransAralik);
              if (d.reportedRenalValue < alt || d.reportedRenalValue > ust) {
                out.flags.push({ kod: "BILDIRILEN_FARKLI", critical: false,
                  text: `Bildirilen eGFR (${d.reportedRenalValue}) hesaplanan eGFR aralığının (${r0(Math.min(...egfrler))}–${r0(Math.max(...egfrler))}) dışında; değerin hangi denklemle ve hangi ölçümle bulunduğunu kontrol edin.` });
              }
            }
          }
        }

        // 6) Kilo ve BMI uyarıları (kritik değil)
        if (adjBw !== null && by.cg) {
          out.flags.push({
            kod: "AGIRLIK_SORUNU", critical: false,
            text: `Kilo (${d.weightKg} kg), ideal kilonun (${ibw.toFixed(1)} kg) %${Math.round(ESIK.agirlikOrani * 100)}'sini aşıyor: gerçek kiloyla Cockcroft-Gault klerensi olduğundan yüksek çıkabilir. Düzeltilmiş kiloyla (${adjBw.toFixed(1)} kg) hesaplanan değer de tabloda gösterildi.`
          });
        }
        if (d.heightCm !== null && d.weightKg !== null) {
          const bmi = d.weightKg / Math.pow(d.heightCm / 100, 2);
          if (bmi < ESIK.bmiDusuk) {
            out.flags.push({
              kod: "DUSUK_BMI", critical: false,
              text: `BMI ${bmi.toFixed(1)}: düşük kas kütlesi olasılığı vardır; kreatinine dayalı değerler böbrek işlevini olduğundan iyi gösterebilir (Erstad & Nix, 2023).`
            });
          }
        }

        out.critical = out.flags.some((f) => f.critical);
        out.notes.push(bsa
          ? `Kontrol hesabı bilgi amaçlıdır. eGFR değerleri bireysel vücut yüzey alanına (BSA = ${bsa.toFixed(2)} m²) göre mL/dk'ya çevrildi. Etiket referans dozu ayrı bölümde gösterilir; reçete değildir.`
          : "Kontrol hesabı bilgi amaçlıdır. eGFR değerleri mL/dk/1,73 m² cinsindendir; boy girilmediği için Cockcroft-Gault (mL/dk) ile karşılaştırma yaklaşıktır. Etiket referans dozu ayrı bölümde gösterilir; reçete değildir.");
        return out;
      }


      // ------------------------------------------------------------------
      // Etiket referans doz bandı (tablolar DATA.doz: python/data/doz_tablolari.json ile TEK kaynak)
      // ------------------------------------------------------------------
      function findDoseReference(name) {
        const n = normalize(name);
        const hits = Object.keys(DATA.doz).filter((k) => DATA.doz[k].takma_adlar.some((a) => n.indexOf(a) !== -1));
        if (hits.length > 1) return { durum: "BELIRSIZ", anahtarlar: hits };
        if (hits.length === 0) return { durum: "YOK" };
        const ref = DATA.doz[hits[0]];
        const kelimeler = new Set(n.match(/[a-z0-9]+/g) || []);
        const formDisi = (ref.form_disi_anahtarlar || []).some((a) => kelimeler.has(a) || (a.indexOf(".") !== -1 && n.indexOf(a) !== -1));
        return { durum: formDisi ? "FORM_DISI" : "TABLO", anahtar: hits[0], ref: ref };
      }
      // İlk eşleşen bant (tablo büyükten küçüğe sıralı); aralar muhafazakâr olarak ALT banda gider.
      function pickBand(ref, x) {
        for (const b of ref.bantlar) {
          if (b.alt === null || (b.alt_dahil ? x >= b.alt : x > b.alt)) return b;
        }
        return ref.bantlar[ref.bantlar.length - 1];
      }
      const bandOzeti = (b) => ({ etiket: b.etiket, etiketMetni: b.etiket_metni, sonuc: b.sonuc.slice() });

      // Kurallar (Python: geriatrik_renal/doz.py ile aynı):
      //  - Birincil bant Cockcroft-Gault ile seçilir; kilo ideal kilonun %120'sini aşıyorsa DÜZELTİLMİŞ kiloyla.
      //  - Gerçek ve düzeltilmiş kiloyla seçilen bant farklıysa "uzman kararı gerekir"; iki bant da gösterilir.
      //  - Düşük bant karşılaştırması yalnızca mL/dk cinsinden değerlerle yapılır (est.lowestBand).
      function buildDoseReference(d, est, hasErrors) {
        const out = { durum: "TABLO_YOK", ilac: d.antibiotic || "", mesaj: "" };
        if (hasErrors) {
          out.durum = "ENGEL";
          out.mesaj = "Veri hataları nedeniyle etiket referans bilgisi gösterilmedi.";
          return out;
        }
        const n = normalize(d.antibiotic);
        if (n.indexOf("vankomisin") !== -1 || n.indexOf("vancomycin") !== -1) {
          out.durum = "AUC";
          out.mesaj = "Vankomisin için böbrek işlevine göre sabit bir doz tablosu yoktur; doz, AUC temelli izlem ve farmakokinetik hesapla uzman tarafından belirlenir (Rybak vd., 2020). Bu nedenle referans doz gösterilmez.";
          return out;
        }
        const bul = findDoseReference(d.antibiotic);
        if (bul.durum === "BELIRSIZ") {
          out.durum = "BELIRSIZ";
          out.mesaj = "İlaç adı birden fazla etiket tablosuyla eşleşti (" + bul.anahtarlar.map((k) => DATA.doz[k].ad).join(", ") + "); tek bir ilaç girin. Band seçilmedi.";
          return out;
        }
        if (bul.durum === "YOK") {
          out.mesaj = "Bu ilaç için etiket referans tablosu henüz eklenmedi. Şu an yalnızca " + Object.keys(DATA.doz).map((k) => DATA.doz[k].ad).join(", ") + " için bulunur.";
          return out;
        }
        const ref = bul.ref;
        if (bul.durum === "FORM_DISI") {
          out.durum = "FORM_DISI";
          out.ilac = ref.ad;
          out.mesaj = ref.form_notu || "Bu form için etiket tablosu yok.";
          return out;
        }
        const cg = est.items.find((i) => i.id === "cg");
        if (!cg) {
          out.durum = "HESAP_YOK";
          out.ilac = ref.ad;
          out.mesaj = "Etiket bandı Cockcroft-Gault klerensine göre seçilir; kilo, cinsiyet ve kreatinin girilmediği için band seçilemedi.";
          return out;
        }
        const cgAdj = est.items.find((i) => i.id === "cgAdj") || null;
        const bandGercek = pickBand(ref, cg.value);
        const bandAdj = cgAdj ? pickBand(ref, cgAdj.value) : null;
        const birincil = bandAdj || bandGercek;
        const uzmanKarari = bandAdj !== null && bandAdj.etiket !== bandGercek.etiket;
        const bandDusuk = est.lowestBand !== null && est.lowestBand !== undefined ? pickBand(ref, est.lowestBand) : birincil;

        out.durum = "VAR";
        out.ilac = ref.ad;
        out.anahtar = bul.anahtar;
        out.kaynak = ref.kaynak;
        out.olcut = ref.olcut;
        out.kolonlar = ref.kolonlar.slice();
        out.cgDeger = cgAdj ? cgAdj.value : cg.value;
        out.cgGercekDeger = cg.value;
        out.duzeltilmisKilo = cgAdj !== null;
        out.band = bandOzeti(birincil);
        out.uzmanKarari = uzmanKarari;
        if (uzmanKarari) out.bandGercekKilo = bandOzeti(bandGercek);
        out.farkli = bandDusuk.etiket !== birincil.etiket;
        if (out.farkli) { out.dusukDeger = est.lowestBand; out.dusukBand = bandOzeti(bandDusuk); }
        out.kritik = est.critical || uzmanKarari;
        out.notlar = ref.notlar.slice();
        out.kubDurum = ref.kub_durum || "bilinmiyor";
        out.kubUyari = ref.kub_uyari || "";
        return out;
      }

      // ------------------------------------------------------------------
      // Uçtan uca değerlendirme (DOM'dan bağımsız; testler bunu doğrudan çağırır)
      // ------------------------------------------------------------------
      function evaluateCase(data) {
        const { errors, warnings } = validateCase(data);
        const hasErrors = errors.length > 0;
        const rag = searchKnowledgeBase(data);
        const calcNotes = evaluateRules(data, hasErrors);
        const est = calcRenalEstimates(data, hasErrors);
        const dose = buildDoseReference(data, est, hasErrors);
        if (dose.uzmanKarari) {
          est.flags.push({
            kod: "KILO_BANT_FARKI", critical: true,
            text: `Kilo ideal kilonun %${Math.round(ESIK.agirlikOrani * 100)}'sini aşıyor ve gerçek kiloyla (${dose.bandGercekKilo.etiket}) ve düzeltilmiş kiloyla (${dose.band.etiket}) seçilen etiket bandı farklı: bant seçimi uzman kararıdır; birincil bant muhafazakâr olarak düzeltilmiş kiloyla seçildi.`
          });
          est.critical = true;
        }
        est.flags.forEach((f) => calcNotes.push((f.critical ? "KRİTİK BULGU: " : "BİLGİ: ") + f.text));
        est.notes.forEach((n) => calcNotes.push(n));
        const status = hasErrors
          ? "VERİ HATASI – UZMAN İNCELEMESİ GEREKLİ"
          : (est.critical ? "KRİTİK BULGU – UZMAN İNCELEMESİ ZORUNLU" : "UZMAN İNCELEMESİ GEREKLİ");
        const workflowLogs = [
          `Veri doğrulama adımı tamamlandı (${errors.length} hata, ${warnings.length} uyarı).`,
          `Yerel kaynak arama (RAG) adımı tamamlandı (${rag.matches.length} kaynak eşleşti).`,
          `Kontrol hesabı adımı tamamlandı (${est.items.length} yöntem, ${est.flags.length} bulgu).`,
          `Etiket referans doz adımı tamamlandı (durum: ${dose.durum}).`,
          "Hesap/kural güvenlik kontrolü adımı tamamlandı.",
          "Uzman onayı paketi hazırlandı (reçete üretilmedi)."
        ];
        return { errors, warnings, rag, calcNotes, est, dose, status, workflowLogs };
      }

      const SAYI_KELIME = "(?:bir(?:er)?|iki(?:şer|ser)?|üç(?:er)?|uc(?:er)?|dört|dort|beş|bes|altı|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|kirk|elli|yüz|yuz|bin|yarım|yarim)(?:\\s+(?:bir|iki|üç|uc|dört|dort|beş|bes|altı|alti|yedi|sekiz|dokuz))?";
      const LLM_DOZ_DESENLERI = [
        /(?<![\w/])\d+(?:[.,]\d+)?\s*(?:mg|g|mcg|µg|ug|ml|iu)(?![\p{L}\d_/])/iu,
        /\d+(?:[.,]\d+)?\s*(?:mg|g|mcg|µg)\s*\/\s*(?:kg|gün|gun|doz|saat)\b/i,
        /\bg[uü]nde\s*\d+\s*(?:kez|defa|kere)\b/i,
        /\bher\s*\d+\s*saatte\b/i,
        /\b\d+\s*saatte\s*bir\p{L}*/iu,
        /\bq\d+h\b/i,
        /önerilen doz|başlangıç dozu|idame doz|yükleme doz/i,
        /\d+(?:[.,]\d+)?\s*(?:gram|miligram|mikrogram|mililitre|tablet|kapsül|kapsul|ampul|flakon|damla|ünite|unite)(?!\p{L})/iu,
        new RegExp("(?<!\\p{L})" + SAYI_KELIME + "\\s*(?:gram|g|miligram|mg|mikrogram|mcg|mililitre|ml|tablet|kapsül|kapsul|ampul|flakon|ünite|unite)(?!\\p{L})", "iu"),
        new RegExp("(?<!\\p{L})g[uü]nde\\s*" + SAYI_KELIME + "(?!\\p{L})", "iu"),
        new RegExp("(?<!\\p{L})her\\s*" + SAYI_KELIME + "\\s*saat", "iu"),
        new RegExp("(?<!\\p{L})" + SAYI_KELIME + "\\s*saatte\\s*bir\\p{L}*", "iu"),
        /(?<!\p{L})doz(?:u|unu|aj[ıi]|aj[ıi]n[ıi]|\s+aral[ıi][ğg][ıi]n[ıi])\s+(?:azalt|d[üu][şs][üu]r|art[ıi]r|y[üu]kselt|uzat|k[ıi]salt|de[ğg]i[şs]tir|yar[ıi]ya)/iu,
        /(?<!\p{L})(?:azalt[ıi]ln|d[üu][şs][üu]r[üu]ln|art[ıi]r[ıi]ln|uzat[ıi]ln|k[ıi]salt[ıi]ln)\w*\s+doz|(?<!\p{L})doz\s+(?:azalt|d[üu][şs][üu]r|art[ıi]r)\w*/iu
      ];

      // LLM metnindeki sayıları hesaplanan değerler ve girdiyle karşılaştırır (Python: llm.sayisal_sadakat).
      function sayisalSadakat(text, r) {
        const est = r && r.renal_estimates, d = r && r.patient_input;
        if (!est || !est.items || !est.items.length || !d) return [];
        const gecerli = [];
        est.items.forEach((i) => { gecerli.push(i.value); if (i.ml173 !== undefined && i.ml173 !== null) gecerli.push(i.ml173); });
        if (d.reportedRenalValue !== null && d.reportedRenalValue !== undefined) gecerli.push(d.reportedRenalValue);
        const ih = [];
        const sayilar = (re) => Array.from(text.matchAll(re), (m) => parseFloat(m[1].replace(",", ".")));
        sayilar(/(\d+(?:[.,]\d+)?)\s*mL\s*\/\s*dk/gi).forEach((v) => {
          if (!gecerli.some((g) => Math.abs(v - g) <= 1.0)) ih.push(`Sayısal tutarsızlık: metindeki ${v} mL/dk hesaplanan değerlerle uyuşmuyor`);
        });
        if (d.age !== null && d.age !== undefined) {
          sayilar(/(\d+)\s*yaş/gi).forEach((v) => { if (v !== d.age) ih.push(`Sayısal tutarsızlık: yaş ${v} (girdi: ${d.age})`); });
        }
        if (d.creatinine !== null && d.creatinine !== undefined) {
          const scr = isUmol(d.creatinineUnit) ? d.creatinine / 88.4 : d.creatinine;
          sayilar(/(\d+(?:[.,]\d+)?)\s*mg\s*\/\s*dL/gi).forEach((v) => {
            if (Math.abs(v - scr) > 0.011) ih.push(`Sayısal tutarsızlık: kreatinin ${v} mg/dL (girdi: ${Math.round(scr * 1000) / 1000})`);
          });
        }
        sayilar(/(\d+(?:[.,]\d+)?)\s*mg\s*\/\s*L(?![\p{L}\d])/giu).forEach((v) => {
          if (d.cystatinC === null || d.cystatinC === undefined || Math.abs(v - d.cystatinC) > 0.011) {
            ih.push(`Sayısal tutarsızlık: sistatin C ${v} mg/L (girdi: ${d.cystatinC})`);
          }
        });
        return ih;
      }


      // --- Dolaylı doz ve tedavi değişikliği denetimi (Python: llm.dolayli_doz_var_mi ile aynı kurallar) ---
      // Cümle düzeyinde: (miktar/sıklık fiili + doz/ilaç adı) veya (tedavi değiştirme fiili + ilaç adı) -> engelle.
      const ILAC_ADLARI = "meropenem|sefepim|cefepim|siprofloksasin|ciprofloksasin|vankomisin|vancomycin|piperasilin|tazobaktam|tazocin|gentamisin|amikasin|nitrofurantoin|trimetoprim|sulfametoksazol|levofloksasin|seftriakson|seftazidim|ertapenem|amoksisilin|klavulanat|ampisilin|sulbaktam|kolistin|linezolid|teikoplanin|fosfomisin";
      const DOZ_ISIMLERI = "doz\\w*|sikli\\w*|aral[ikg]\\w*|miktar\\w*|gunluk|verilme\\w*|uygulama\\w*|saat\\w*";
      const ILAC_ISIMLERI = "ilac\\w*|antibiyoti[kg]\\w*|tedavi\\w*|(?:" + ILAC_ADLARI + ")\\w*";
      const MIKTAR_FIILLERI = "azalt\\w*|dusur\\w*|indir\\w*|uzat\\w*|kisalt\\w*|arttir\\w*|artir\\w*|yukselt\\w*|cek(?:in|ilmeli|ilmelidir|iniz)\\b|yariya|yari\\s*yariya|ikiye\\s*katla\\w*|sikla(?:s|st)\\w*|seyrelt\\w*|ayarla\\w*|degistir\\w*";
      const DEGISTIRME_FIILLERI = "kullanma\\w*|kullanilma\\w*|tercih\\w*|yerine|gec(?:in|ilmeli|ilmelidir|iniz)\\b|degistir\\w*|basla(?:y|n)\\w*|durdur\\w*|kes(?:in|ilmeli|ilmelidir|iniz)\\b|birak\\w*|sonlandir\\w*|alternatif\\w*";
      const DOLAYLI_KURALLAR = [
        [new RegExp("\\b(?:" + MIKTAR_FIILLERI + ")"), new RegExp("\\b(?:" + DOZ_ISIMLERI + "|" + ILAC_ISIMLERI + ")")],
        [new RegExp("\\b(?:" + DEGISTIRME_FIILLERI + ")"), new RegExp("\\b(?:" + ILAC_ISIMLERI + ")")]
      ];
      function dolayliDozVarMi(metin) {
        return normalize(metin).split(/[.!?;\n]+/).some((cumle) =>
          DOLAYLI_KURALLAR.some(([fiil, isim]) => fiil.test(cumle) && isim.test(cumle)));
      }

      function guardLlmOutput(text, kaynakSayisi, rapor) {
        const ihlaller = [];
        const t = (text || "").trim();
        if (!t) ihlaller.push("Boş çıktı");
        if (t.length > 1400) ihlaller.push("Çıktı çok uzun");
        const tDoz = t.replace(/İ/g, "i");
        if (LLM_DOZ_DESENLERI.some((re) => re.test(tDoz)) || dolayliDozVarMi(t)) ihlaller.push("Doz veya dozaj ifadesi içeriyor");
        const atiflar = (t.match(/\[(\d+)\]/g) || []).map((x) => parseInt(x.slice(1, -1), 10));
        if (kaynakSayisi > 0 && atiflar.length === 0) ihlaller.push("Kaynak atfı yok");
        if (atiflar.some((n) => n < 1 || n > kaynakSayisi)) ihlaller.push("Geçersiz kaynak atfı");
        if (!/uzman/i.test(t)) ihlaller.push("Uzman onayı vurgusu yok");
        if (rapor) sayisalSadakat(t, rapor).forEach((x) => ihlaller.push(x));
        return { ok: ihlaller.length === 0, ihlaller: ihlaller };
      }

      function buildLlmPrompt(r) {
        const p = r.patient_input, est = r.renal_estimates;
        const yontemler = est && est.items.length
          ? est.items.map((i) => `- ${i.name}: ${Math.round(i.value)} ${i.unit}`).join("\n") : "- hesaplanamadı";
        const bulgular = est && est.flags.length
          ? est.flags.map((f) => `- ${f.critical ? "KRİTİK" : "bilgi"}: ${f.text}`).join("\n") : "- bulgu yok";
        // Etiket pasajları doz/sıklık ifadesi içerir: LLM'e yalnızca varlıkları bildirilir, metinleri verilmez.
        const kaynaklar = r.rag_matches.map((m, i) => m.tur === "etiket"
          ? `[${i + 1}] ${m.title} (ilaç etiketi pasajı; içeriği bu özete verilmedi, yalnızca atıf için kullan)`
          : `[${i + 1}] ${m.source}: ${m.text}`).join("\n");
        return [
          "Sen bir klinik karar destek asistanısın. Yalnızca aşağıdaki bilgileri kullan.",
          "KESİN KURALLAR: Asla doz, mg, g, mL, saat aralığı, ilaç sıklığı veya reçete yazma. Bilgi uydurma.",
          "Görev: Bulguları 4-6 cümlelik sade Türkçe ile özetle. Her cümlede dayandığın kaynağı [1], [2] gibi köşeli parantezle an (yalnızca aşağıdaki numaraları kullan).",
          "Son cümle: Nihai değerlendirmenin uzmana ait olduğunu söyle.",
          "",
          `Hasta: ${p.age} yaş, ${p.sex || "cinsiyet belirtilmedi"}. İlaç: ${p.antibiotic}.`,
          "Böbrek işlevi tahminleri:", yontemler,
          "Bulgular:", bulgular,
          "Kaynaklar:", kaynaklar
        ].join("\n");
      }


      function evaluateRules(d, hasErrors) {
        const notes = [];

        if (hasErrors) {
          notes.push("Veri doğrulama hataları giderilmeden değerlendirme tamamlanmamalıdır.");
        }

        if (d.reportedRenalValue !== null && !Number.isNaN(d.reportedRenalValue)) {
          notes.push(`Renal değer kullanıcı tarafından ${d.reportedRenalValue} (${d.renalValueType}) olarak girildi (kullanıcı beyanı; kontrol hesabıyla karşılaştırması ilgili bölümde verilir).`);
          if (d.reportedRenalValue < 30) {
            notes.push("DİKKAT: Bildirilen renal fonksiyon değeri < 30 düzeyindedir. Böbrekten atılan antibiyotiklerde yakın uzman değerlendirmesi gerektirir.");
          } else if (d.reportedRenalValue < 60) {
            notes.push("BİLGİ: Bildirilen renal fonksiyon değeri azalmış aralıktadır (< 60). Kullanılan hesaplama yönteminin (CG / CKD-EPI / MDRD) klinik bağlamda kontrolü önerilir.");
          }
        } else {
          notes.push("Renal fonksiyon değeri (eGFR veya CrCl) kayıtlı değil.");
        }

        if (d.creatinine !== null && d.cystatinC !== null) {
          notes.push(`Hem serum kreatinin (${d.creatinine} ${d.creatinineUnit}) hem sistatin C (${d.cystatinC} ${d.cystatinUnit}) girildi. Yaşlı hastalarda kas kütlesi azalmasına bağlı olası uyumsuzluklar uzman tarafından karşılaştırılmalıdır.`);
        } else if (d.creatinine !== null && d.cystatinC === null) {
          notes.push("Yalnızca serum kreatinin girildi. İleri yaşta düşük kas kütlesi kreatinine dayalı tahminleri olduğundan yüksek gösterebilir; varsa sistatin C verisi eklenebilir.");
        }

        const abx = normalize(d.antibiotic);
        if (abx.includes("vankomisin") || abx.includes("vancomycin")) {
          notes.push("Vankomisin için terapötik ilaç izlemi (TDM) ve AUC odaklı güvenlik değerlendirmesi uzman klinisyen/eczacı tarafından ayrıca yürütülmelidir.");
        } else if (["piperasilin", "meropenem", "seftazidim", "sefepim", "levofloksasin", "siprofloksasin", "gentamisin", "amikasin"].some((k) => abx.includes(k))) {
          notes.push(`'${d.antibiotic.trim()}' renal atılımı önemli bir ajandır; mevcut böbrek fonksiyonu ve enfeksiyon odağına göre kılavuz kontrolü uzman onayına sunulmalıdır.`);
        }

        notes.push("Doz bilgisi yalnızca resmi ilaç etiketinden alınan referanstır; reçete değildir ve uzman onayı gerekir.");
        return notes;
      }


      const RAG_MIN_ESLESME = 2;   // bir pasajın getirilmesi için en az 2 puan gerekir (ilaç adı tek başına yeterli)

      function searchKnowledgeBase(d) {
        // Kaynaklar: 14 literatür özeti + 8 etiket pasajı (data_web.js; tek kaynak python/data/*.json)
        const KB = DATA.kaynaklar.map((k) => ({ id: k.id, source: k.atif, title: k.baslik, text: k.metin, tur: k.tur }));
        const tok = (s) => normalize(s).replace(/[^a-z0-9]+/g, " ").split(" ").filter((t) => t.length > 2);
        const abTokens = new Set(tok(d.antibiotic || ""));
        const tokens = new Set(tok(`${d.antibiotic} ${d.indication} ${d.renalValueType} ${d.currentRegimen} ${d.notes}`));
        if (d.creatinine !== null) ["kreatinin", "kas", "egfr", "crcl"].forEach((t) => tokens.add(t));
        if (d.cystatinC !== null) ["sistatin", "kreatinin", "kas"].forEach((t) => tokens.add(t));
        if (d.reportedRenalValue !== null) ["egfr", "crcl", "cockcroft", "gault", "ckd", "epi"].forEach((t) => tokens.add(t));
        // Not: "geriatrik/renal/uzman" gibi her belgede geçen genel jetonlar puanlamaya katılmaz.

        const matches = KB.map((doc) => {
          const hay = normalize(`${doc.source} ${doc.title} ${doc.text}`);
          let score = 0;
          tokens.forEach((term) => { if (hay.includes(term)) score += abTokens.has(term) ? RAG_MIN_ESLESME : 1; });
          return { score, doc };
        })
          .filter((x) => x.score >= RAG_MIN_ESLESME)
          .sort((a, b) => (b.score - a.score) || (a.doc.id < b.doc.id ? -1 : 1))
          .slice(0, 4)
          .map((x) => x.doc);

        return {   // eşik altındaysa kaynak uydurulmaz
          summary: matches.length > 0
            ? `Yerel bilgi tabanında ${matches.length} ilgili pasaj eşleşti (etiket pasajları ve arka plan literatür ayrı işaretlidir).`
            : "Eşleşme eşiğini aşan ilgili kaynak bulunamadı; kaynak atfı yapılmadı.",
          matches
        };
      }

  const api = {
    DATA, normalize, validateCase, calcRenalEstimates, findDoseReference, pickBand, buildDoseReference,
    evaluateRules, searchKnowledgeBase, evaluateCase, guardLlmOutput, buildLlmPrompt, sayisalSadakat, dolayliDozVarMi, ESIK,
    EVRE_ADLARI, evreSirasi
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.GeriatrikCore = api;
})(typeof window !== "undefined" ? window : this);
