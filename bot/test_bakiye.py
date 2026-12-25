# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Kredi kaydı (bot/bakiye.py) yalnız api-bakiye.md'ye, takipçi kaydı (bot/kayit.py) yalnız takipci.md'ye yazar. Ağ yok.
21 Aralık 2026'da kayit.py'nin dosya adı varsayılan parametreye alınınca harcama kaydı takipci.md'nin üstüne yazmıştı.
Çalıştır: python bot/test_bakiye.py
"""
import base64
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ["KAYIT_PAT"] = "sahte"
import bakiye  # noqa: E402
import kayit  # noqa: E402

gecen = 0


def kontrol(kosul, ad):
    global gecen
    if not kosul:
        sys.exit(f"KALDI: {ad}")
    gecen += 1


TAKIPCI = "# Takipçi kaydı · @gunlukgumus\n\n| 2026-12-24 | 09:55 | Reels | 1000 | 0 |\n"
depo = {}
yazilan = []


class Yanit:
    def __init__(self, kod, veri=None):
        self.status_code, self._veri = kod, veri or {}

    def json(self):
        return self._veri


def sahte_github(yontem, yol, **kw):
    ad = yol.replace("/contents/", "")
    if yontem == "GET":
        if not ad:
            return Yanit(200)
        if ad not in depo:
            return Yanit(404)
        return Yanit(200, {"content": base64.b64encode(depo[ad].encode()).decode(), "sha": "s"})
    yazilan.append(ad)
    depo[ad] = base64.b64decode(kw["json"]["content"]).decode()
    return Yanit(200)


kayit._github = sahte_github
with tempfile.TemporaryDirectory() as k:
    yol = Path(k) / "harcama.jsonl"
    yol.write_text(json.dumps({"model": "claude-opus-5-6", "girdi": 1000, "cikti": 100, "arama": 1}) + "\n")
    os.environ["API_HARCAMA_DOSYA"] = str(yol)

    depo.update({"takipci.md": TAKIPCI, "api-bakiye.md": bakiye.dosyayi_olustur(bakiye.veriyi_oku(""))})
    bakiye.kaydet("yorum")
    kontrol(yazilan == ["api-bakiye.md"], f"harcama yalnız api-bakiye.md'ye: {yazilan}")
    kontrol(depo["takipci.md"] == TAKIPCI, "takipçi kaydı değişmez")
    kontrol(len(bakiye.veriyi_oku(depo["api-bakiye.md"])["harcamalar"]) == 1, "harcama satırı eklendi")
    bakiye.kaydet("post", deneme=True)
    kontrol(len(bakiye.veriyi_oku(depo["api-bakiye.md"])["harcamalar"]) == 2, "önceki satır korunur")
    kontrol(kayit.DOSYA == "takipci.md" and kayit.dosyayi_al()[0] == TAKIPCI, "kayit'in kendi dosyası değişmez")
    kontrol("claude-opus-5-6" in bakiye.FIYAT, "pazar yorumunun modeli fiyat listesinde")

    yazilan.clear()
    depo["api-bakiye.md"] = TAKIPCI
    try:
        bakiye.kaydet("yorum")
        kontrol(False, "başka dosyanın içeriği üstüne yazılmamalı")
    except kayit.KayitHatasi:
        kontrol(yazilan == [] and depo["api-bakiye.md"] == TAKIPCI, "başlık tutmazsa yazılmaz")

    depo.pop("api-bakiye.md")
    bakiye.kaydet("yorum")
    kontrol(depo["api-bakiye.md"].startswith(bakiye.BASLIK), "dosya yoksa yeniden kurulur")

print(f"test_bakiye: {gecen} sınama geçti")
