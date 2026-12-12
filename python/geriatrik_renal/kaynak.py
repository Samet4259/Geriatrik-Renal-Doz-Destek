"""Katman 3 - Güvenilir Kaynak Erişimi (RAG, yerel TF-IDF).

Bu bir LLM kullanmaz; yalnızca yerel, onaylı kaynak havuzundan ilgili pasajları
getirir ve atıf bilgisiyle döndürür. Üretken model eklenirse (ör. bir LLM API'si)
bu katmanın çıktısı model girdisi olarak kullanılabilir.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

from .models import Kaynak

_TR = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu")
ESIK = 0.20   # en düşük kosinüs benzerliği; altındaki parçalar getirilmez (tests/rag_testseti.json ile ayarlandı)
DURAK = {"ve", "ile", "bir", "bu", "da", "de", "icin", "olan", "daha", "gibi", "veya", "en"}


def _tokenlestir(metin: str) -> list[str]:
    ham = metin.translate(_TR).lower()
    kelime = "".join(c if c.isalnum() else " " for c in ham).split()
    # Basit kök yaklaşımı: ilk 6 karakter (Türkçe ekleri tolere eder)
    return [k[:6] for k in kelime if k not in DURAK and len(k) > 2]


class _Indeks:
    """Tek türdeki belgeler için TF-IDF indeksi (IDF her tür için ayrı hesaplanır)."""

    def __init__(self, belgeler: list[Kaynak]):
        self.belgeler = belgeler
        tokenler = [_tokenlestir(b.baslik + " " + b.metin) for b in belgeler]
        n = len(belgeler)
        df: Counter = Counter()
        for t in tokenler:
            df.update(set(t))
        self.idf = {k: math.log((1 + n) / (1 + v)) + 1 for k, v in df.items()}
        self.vek = [self.vektor(t) for t in tokenler]

    def vektor(self, tokenler: list[str]) -> dict[str, float]:
        tf = Counter(tokenler)
        v = {k: c * self.idf.get(k, 1.0) for k, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {k: x / norm for k, x in v.items()}

    def benzerlikler(self, sorgu: str):
        q = self.vektor(_tokenlestir(sorgu))
        return [(b, sum(q.get(t, 0) * w for t, w in vek.items())) for b, vek in zip(self.belgeler, self.vek)]


class KaynakHavuzu:
    """İki indeks: literatür özetleri (14 makale) ve ilaç etiketi pasajları. Her birinin IDF'i ayrıdır; böylece
    etiket pasajları eklenince literatür aramasının davranışı değişmez."""

    def __init__(self, yol: str | Path, etiket_yolu: str | Path | None = None):
        """`yol`: literatür özetleri. `etiket_yolu`: etiket pasajları (varsayılan: aynı klasördeki
        etiket_parcalari.json; tools/build_data.py ile doz_tablolari.json'dan üretilir)."""
        veri = json.loads(Path(yol).read_text(encoding="utf-8"))
        lit = [Kaynak(d["id"], d["baslik"], d["atif"], d["metin"], tur="literatur") for d in veri]
        etiket_yolu = Path(etiket_yolu) if etiket_yolu else Path(yol).parent / "etiket_parcalari.json"
        etiket = []
        if etiket_yolu.exists():
            etiket = [Kaynak(d["id"], d["baslik"], d["atif"], d["metin"], tur="etiket")
                      for d in json.loads(etiket_yolu.read_text(encoding="utf-8"))]
        self.belgeler = lit + etiket
        self._indeksler = [_Indeks(lit)] + ([_Indeks(etiket)] if etiket else [])

    def ara(self, sorgu: str, k: int = 3, zorunlu_idler: list[str] | None = None,
            esik: float = ESIK) -> list[Kaynak]:
        """Benzerliği `esik` ve üzeri olan en fazla k parçayı döndürür.

        `zorunlu_idler` (ilaca özgü, elle tanımlı kaynaklar) benzerlikten bağımsız dahil edilir ve
        sıralamada öne alınır; ancak döndürülen `skor` ham benzerliktir, bonus içermez.
        Eşiği geçen hiçbir parça yoksa boş liste döner (ilgisiz kaynak uydurulmaz).
        """
        adaylar = []
        for indeks in self._indeksler:
            for belge, benzerlik in indeks.benzerlikler(sorgu):
                zorunlu = bool(zorunlu_idler and belge.id in zorunlu_idler)
                if benzerlik >= esik or zorunlu:
                    adaylar.append((benzerlik + (0.5 if zorunlu else 0.0), benzerlik, zorunlu, belge))
        adaylar.sort(key=lambda x: x[0], reverse=True)
        return [Kaynak(b.id, b.baslik, b.atif, b.metin, round(sim, 3), zorunlu, b.tur)
                for _, sim, zorunlu, b in adaylar[:k]]
