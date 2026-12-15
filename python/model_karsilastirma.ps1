# Yalniz-LLM kolunu iki modelle calistirir, zaman asimlarini yeniden dener, otomatik olcum ve karsilastirma tablosunu uretir.
# Kullanim (PowerShell, python klasorunde):
#   powershell -ExecutionPolicy Bypass -File .\model_karsilastirma.ps1 -Python "C:\Users\samet\AppData\Local\Python\pythoncore-3.13-64\python.exe"
# Istege bagli: -OzetOlcumuAtla (degerlendirme.py --llm adimini atlar), -ZamanAsimi 600, -Modeller "llama3.2","llama3.1:8b"
# Ollama uygulamasi acik olmalidir. 8B model CPU'da yavastir: 60 vaka birkac saat surebilir; bilgisayari uyku moduna sokmayin.
param(
    [string]$Python = "python",
    [string[]]$Modeller = @("llama3.2", "llama3.1:8b"),
    [int]$ZamanAsimi = 300,
    [switch]$OzetOlcumuAtla
)
$ErrorActionPreference = "Stop"
$Modeller = @($Modeller | ForEach-Object { $_ -split "," })   # -File ile "a,b" tek metin olarak gelebilir
Set-Location $PSScriptRoot

foreach ($m in $Modeller) { Write-Host "== Model indiriliyor: $m"; ollama pull $m }

$liste = $Modeller -join ","
Write-Host "== 1/5 Yalniz-LLM kolu (60 vaka): $liste"
& $Python degerlendirme.py --llm-tek-kol $liste --zaman-asimi $ZamanAsimi

Write-Host "== 2/5 Zaman asimina ugrayan vakalar yeniden deneniyor"
foreach ($m in $Modeller) { & $Python llm_tekrar_dene.py $m }

Write-Host "== 3/5 Otomatik olcum ve model karsilastirma tablosu"
$dosyalar = $Modeller | ForEach-Object { "data\llm_tek_kol_" + ($_ -replace "[:/]", "_") + ".jsonl" }
& $Python llm_otomatik_olc.py @dosyalar

if (-not $OzetOlcumuAtla) {
    Write-Host "== 4/5 Gercek LLM ozet olcumu (degerlendirme.py --llm)"
    & $Python degerlendirme.py --llm --model $liste --zaman-asimi $ZamanAsimi
} else { Write-Host "== 4/5 Atlandi (-OzetOlcumuAtla)" }

Write-Host "== 5/5 Kor puanlama paketi (30 vaka x 2 kol = 60 satir)"
& $Python kor_paket.py --vaka-sayisi 30
Write-Host "Bitti. Uretilen: LLM_MODEL_KARSILASTIRMA.md, LLM_OTOMATIK_OLCUM_*.md, DEGERLENDIRME_SONUCLARI.md, kor_puanlama.csv"
