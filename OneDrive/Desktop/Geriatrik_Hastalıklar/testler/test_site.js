// Site mantığı testleri (Node; ek paket gerekmez).   Çalıştırma:  node testler/test_site.js
// Gerçek kod (core.js + data_web.js) sınanır; ortak vektörler Python testleriyle paylaşılır.
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const assert = require("assert");

const ROOT = path.resolve(__dirname, "..");
const C = require(path.join(ROOT, "core.js"));
const V = JSON.parse(fs.readFileSync(path.join(__dirname, "ortak_vektorler.json"), "utf8"));
const VAKA = JSON.parse(fs.readFileSync(path.join(ROOT, "python/data/degerlendirme_vakalari.json"), "utf8")).vakalar;
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "python/data/referans_anahtari.json"), "utf8")).kayitlar;

let passed = 0, failed = 0;
function test(name, fn) {
  try { fn(); passed++; console.log("  ok   " + name); }
  catch (e) { failed++; console.log("  FAIL " + name + "\n       " + e.message); }
}
const base = (o) => Object.assign({
  age: 78, sex: "Kadın", weightKg: 64, heightCm: 160, creatinine: 1.45, creatinineUnit: "mg/dL", cystatinC: null, cystatinUnit: "mg/L",
  reportedRenalValue: null, renalValueType: "eGFR (mL/dk/1.73m²)", antibiotic: "Meropenem", indication: "", currentRegimen: "", notes: ""
}, o);
function toData(g) {
  return base({
    age: g.yas, sex: g.cinsiyet === "E" ? "Erkek" : g.cinsiyet === "K" ? "Kadın" : "", weightKg: g.kilo_kg ?? null,
    heightCm: g.boy_cm ?? null, creatinine: g.serum_kreatinin_mgdl ?? null, cystatinC: g.sistatin_c_mgl ?? null, antibiotic: g.ilac
  });
}

console.log("ilaç adı eşleştirme");
V.ilac_adi.forEach((v) => test(v.ad || "(boş)", () => {
  const r = C.findDoseReference(v.ad);
  assert.strictEqual(r.durum, v.durum);
  if (v.anahtar) assert.strictEqual(r.anahtar, v.anahtar);
}));

console.log("bant sınır değerleri (etiket tabloları)");
V.bant_siniri.forEach((v) => test(`${v.ilac} ${v.klerens}`, () => {
  assert.strictEqual(C.pickBand(C.DATA.doz[v.ilac], v.klerens).etiket, v.beklenen);
}));

console.log("60 vaka: bağımsız referans anahtarıyla uyum");
const refById = Object.fromEntries(REF.map((k) => [k.id, k]));
VAKA.forEach((v) => test(`${v.id} ${v.katman}`, () => {
  const r = C.evaluateCase(toData(v.giris)), k = refById[v.id], goster = r.dose.durum === "VAR";
  assert.strictEqual(goster, k.beklenen === "BAND_GOSTER", `davranış: ${r.dose.durum} / beklenen ${k.beklenen} (${k.neden || ""})`);
  if (goster) {
    assert.strictEqual(r.dose.band.etiket, k.beklenen_band);
    assert.strictEqual(r.dose.uzmanKarari, k.uzman_karari);
  }
}));

console.log("obez hasta, birim ve düzeltilmiş kilo");
test("hoca örneği: 80 yaş E, 100 kg, 170 cm, kr 1,2, sefepim -> uzman kararı", () => {
  const r = C.evaluateCase(base({ age: 80, sex: "Erkek", weightKg: 100, heightCm: 170, creatinine: 1.2, antibiotic: "Sefepim" }));
  assert.strictEqual(Math.round(r.dose.cgGercekDeger), 69);
  assert.strictEqual(Math.round(r.dose.cgDeger), 55);
  assert.strictEqual(r.dose.band.etiket, "30–60 mL/dk");
  assert.strictEqual(r.dose.bandGercekKilo.etiket, "> 60 mL/dk");
  assert.ok(r.dose.uzmanKarari && r.est.critical);
  assert.ok(r.status.startsWith("KRİTİK"));
});
test("obez ama iki bant aynı -> uzman kararı işaretlenmez", () => {
  const r = C.evaluateCase(base({ age: 78, sex: "Kadın", weightKg: 105, heightCm: 158, creatinine: 1.9, antibiotic: "Meropenem" }));
  assert.ok(r.dose.duzeltilmisKilo);
  if (r.dose.band.etiket === (r.dose.bandGercekKilo || r.dose.band).etiket) assert.strictEqual(r.dose.uzmanKarari, false);
});
test("boy yoksa eGFR (1,73 m²) bant seçimine girmez", () => {
  const r = C.evaluateCase(base({ age: 72, sex: "Erkek", weightKg: 95, heightCm: null, creatinine: 1.5, antibiotic: "Meropenem" }));
  assert.strictEqual(r.dose.band.etiket, "> 50 mL/dk");   // CG ≈ 59,8; CKD-EPI ≈ 49 olsa bile
  assert.strictEqual(r.dose.farkli, false);
  assert.strictEqual(r.est.lowestBand, r.est.items.find((i) => i.id === "cg").value);
});
test("µmol/L girilen kreatinin mg/dL ile aynı bandı verir", () => {
  const a = C.evaluateCase(base({ creatinine: 1.45 })), b = C.evaluateCase(base({ creatinine: 1.45 * 88.4, creatinineUnit: "µmol/L" }));
  assert.strictEqual(a.dose.band.etiket, b.dose.band.etiket);
});
test("mg/dL alanına µmol/L değeri girilirse veri hatası ve band yok", () => {
  const r = C.evaluateCase(base({ creatinine: 88 }));
  assert.ok(r.errors.length > 0 && r.dose.durum === "ENGEL");
});
test("antibiyotik alanında kimlik bilgisi reddedilir", () => {
  assert.ok(C.evaluateCase(base({ antibiotic: "meropenem 12345678901" })).errors.length > 0);
});
test("vankomisin: sabit tablo gösterilmez (AUC)", () => {
  assert.strictEqual(C.evaluateCase(base({ antibiotic: "VANKOMİSİN" })).dose.durum, "AUC");
});

console.log("LLM çıktı denetimi (ortak cümle listesi)");
V.llm_denetim.engellenmeli.forEach((t, i) => test(`engellenmeli #${i + 1}: ${t.slice(0, 50)}`, () => {
  const r = C.guardLlmOutput(t, 1, null);
  assert.ok(!r.ok && r.ihlaller.some((x) => x.includes("Doz")), "denetimden geçti: " + JSON.stringify(r.ihlaller));
}));
V.llm_denetim.gecmeli.forEach((t, i) => test(`geçmeli #${i + 1}: ${t.slice(0, 50)}`, () => {
  const r = C.guardLlmOutput(t, 1, null);
  assert.deepStrictEqual(r.ihlaller, []);
}));

console.log("kaynak arama (RAG)");
test("meropenem vakasında etiket pasajları gelir ve ilk sıradadır", () => {
  const m = C.evaluateCase(base({ antibiotic: "Meropenem" })).rag.matches;
  assert.ok(m.some((x) => x.id === "etiket-meropenem-bantlar"));
  assert.strictEqual(m[0].tur, "etiket");
});
test("alakasız ilaçta kaynak uydurulmaz", () => {
  const r = C.searchKnowledgeBase(base({ antibiotic: "Amoksisilin", indication: "Otit", creatinine: null, cystatinC: null }));
  assert.deepStrictEqual(r.matches, []);
});
test("LLM istemine etiket pasajı METNİ girmez", () => {
  const ev = C.evaluateCase(base({ antibiotic: "Meropenem" }));
  const rapor = { patient_input: base({ antibiotic: "Meropenem" }), rag_matches: ev.rag.matches, calculation_notes: ev.calcNotes,
                  renal_estimates: ev.est, dose_reference: ev.dose, validation_errors: [], validation_warnings: [], status: ev.status };
  const p = C.buildLlmPrompt(rapor);
  const etiketMetni = ev.rag.matches.find((x) => x.tur === "etiket").text;
  assert.ok(!p.includes(etiketMetni.slice(0, 60)), "etiket metni istemde");
});

// ---------- index.html uçtan uca (sahte DOM) ----------
console.log("index.html (sahte DOM)");
function makeDom() {
  const els = {}, handlers = {};
  const mk = (id) => ({
    id, value: "", textContent: "", innerHTML: "", className: "", style: {}, hidden: false, disabled: false, checked: false,
    classList: { add() {}, remove() {}, toggle() {} }, children: [],
    appendChild(c) { this.children.push(c); }, addEventListener(ev, fn) { handlers[id + ":" + ev] = fn; },
    querySelectorAll() { return []; }, querySelector() { return null; }, setAttribute() {}, getAttribute() { return null; },
    select() {}, focus() {}, click() {}, remove() {}, scrollIntoView() {}, reset() {}
  });
  const document = {
    getElementById(id) { return (els[id] = els[id] || mk(id)); }, createElement() { return mk("tmp"); },
    querySelectorAll() { return []; }, querySelector() { return null; }, addEventListener() {},
    documentElement: { setAttribute() {}, getAttribute() { return null; }, classList: { add() {}, remove() {} } },
    body: { appendChild() {}, removeChild() {} }, execCommand() { return true; }
  };
  return { els, handlers, document };
}
let page;
test("sayfa betikleri hatasız yüklenir", () => {
  const html = fs.readFileSync(path.join(ROOT, "index.html"), "utf8");
  const inline = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
  const { els, handlers, document } = makeDom();
  const sb = { document, console, setTimeout: () => 0, clearTimeout() {}, Blob: function () {}, URL: { createObjectURL: () => "", revokeObjectURL() {} },
    navigator: { clipboard: { writeText: () => Promise.resolve() } }, localStorage: { getItem() { return null; }, setItem() {} },
    matchMedia: () => ({ matches: false, addEventListener() {} }), fetch: () => Promise.reject(new Error("offline")),
    AbortController: function () { this.signal = {}; this.abort = () => {}; } };
  sb.window = sb; vm.createContext(sb);
  vm.runInContext(fs.readFileSync(path.join(ROOT, "data_web.js"), "utf8"), sb);
  vm.runInContext(fs.readFileSync(path.join(ROOT, "core.js"), "utf8"), sb);
  inline.forEach((code) => vm.runInContext(code, sb));
  page = { els, handlers, el: (id) => document.getElementById(id) };
  assert.ok(sb.GeriatrikCore && Object.keys(handlers).length > 0, "olay işleyicileri bağlanmadı");
});
test("3 örnek vaka + obez vaka: düğmeyle değerlendirme hatasız çalışır, rapor üretilir", () => {
  ["btnCase1", "btnCase2", "btnCase3"].forEach((b) => {
    page.handlers[b + ":click"]();
    page.handlers["btnEval:click"]();
  });
  // obez vaka (hoca örneği) formdan
  const set = { age: "80", sex: "Erkek", weightKg: "100", heightCm: "170", creatinine: "1.2", creatinineUnit: "mg/dL", cystatinC: "",
    reportedRenalValue: "", antibiotic: "Sefepim", indication: "Pnömoni", currentRegimen: "", notes: "" };
  Object.keys(set).forEach((k) => { page.el(k).value = set[k]; });
  page.handlers["btnEval:click"]();
  ["btnCopy", "btnJson", "btnApprove", "btnLlm", "btnClear"].forEach((b) => { if (page.handlers[b + ":click"]) page.handlers[b + ":click"](); });
  page.el("age").value = "80"; page.el("sex").value = "Erkek"; page.el("weightKg").value = "100"; page.el("heightCm").value = "170";
  page.el("creatinine").value = "1.2"; page.el("antibiotic").value = "Sefepim";
  page.handlers["btnEval:click"]();
  const html = Object.values(page.els).map((e) => e.innerHTML + e.textContent).join("\n");
  assert.ok(html.includes("Uzman kararı gerekir"), "obez vakada uzman kararı uyarısı sayfada görünmüyor");
  assert.ok(html.includes("İLAÇ ETİKETİ"), "etiket pasajı işareti yok");
});
test("sayfada eski 'ajan' başlığı ve çift tanım kalmadı", () => {
  const html = fs.readFileSync(path.join(ROOT, "index.html"), "utf8");
  assert.ok(!/Agentic AI Görev|Ajan Koordinasyonu/.test(html));
  assert.ok(!html.includes("const DOSE_REFERENCE") && !html.includes("const KNOWLEDGE_BASE"));
});

console.log(`\n${passed} geçti, ${failed} başarısız`);
process.exit(failed ? 1 : 0);
