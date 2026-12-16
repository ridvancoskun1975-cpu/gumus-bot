# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""bot/yorum_topla.py sınamaları (ağ yok, sahte Instagram ve sahte uç). Çalıştır: python bot/test_yorum_topla.py"""
import contextlib
import io
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import yorum_topla as yt  # noqa: E402

SIMDI = datetime(2026, 12, 21, 6, 10, tzinfo=timezone.utc)
gecen = 0


def esit(a, b, ad):
    global gecen
    assert a == b, f"{ad}: {a!r} != {b!r}"
    gecen += 1


def z(gun):
    return (SIMDI - timedelta(days=gun)).strftime("%Y-%m-%dT%H:%M:%S+0000")


class Ig:
    def __init__(self, yorum_hatasi=None, liste_hatasi=None, patla=False):
        self.istekler, self.yorum_hatasi, self.liste_hatasi, self.patla = [], yorum_hatasi, liste_hatasi, patla

    def get(self, yol, **p):
        self.istekler.append(yol)
        if self.patla:
            raise RuntimeError("gizli ayrıntı")
        if yol == "me":
            return {"username": "gunlukgumus"}, None
        if yol == "me/media":
            return (None, self.liste_hatasi) if self.liste_hatasi else ({"data": [
                {"id": "1", "timestamp": z(1), "comments_count": 4}, {"id": "2", "timestamp": z(2), "comments_count": 0},
                {"id": "3", "timestamp": z(30), "comments_count": 1}, {"id": "4", "timestamp": z(90), "comments_count": 9}]}, None)
        if self.yorum_hatasi:
            return None, self.yorum_hatasi
        return {"data": {"1": [
            {"id": "11", "text": "@gunlukgumus altının da haftalık değişimi olsa", "timestamp": z(1), "username": "birkisi"},
            {"id": "12", "text": "👏👏", "timestamp": z(1), "username": "ikinci"},
            {"id": "13", "text": "Teşekkür ederiz, değerlendireceğiz.", "timestamp": z(1), "username": "GunlukGumus"},
            {"id": "14", "text": "eski bir yorum, alınmaz", "timestamp": z(20), "username": "ucuncu"}],
            "3": [{"id": "31", "text": "aylık en yüksek fiyat da görünsün", "timestamp": z(0), "username": "dorduncu"}]}[yol[0]]}, None


class Yanit:
    def __init__(self, kod=200):
        self.status_code = kod


esit(yt.temizle("@ali_veli.1  çok   güzel olmuş"), "çok güzel olmuş", "@ad ve boşluk temizlenir")
esit(yt.temizle("bilgi@ornek.com adresine yazın"), "bilgi@ornek.com adresine yazın", "e-posta bozulmaz (uç maskeler)")
esit(yt.temizle("@ali süper"), "", "kısa yorum boş")
esit(len(yt.temizle("a" * 3000)), 1000, "en uzun 1000")
ig = Ig()
y = yt.oku(ig, SIMDI)
esit([m for _, m in y], ["aylık en yüksek fiyat da görünsün", "altının da haftalık değişimi olsa"], "doğru yorumlar, yeni önce")
esit(ig.istekler, ["me", "me/media", "1/comments", "3/comments"], "yalnız yorumu olan yeni gönderiler sorulur")
esit(yt.oku(Ig(), SIMDI), y, "kimlik değişmez (aynı yorum ikinci kayıt açmaz)")
import re  # noqa: E402
esit(all(re.fullmatch(r"[A-Za-z0-9_-]{16,64}", k) for k, _ in y), True, "kimlik uç biçimine uyar")
esit(yt.oku(Ig(yorum_hatasi="HTTP 400, kod 10"), SIMDI), None, "izin yoksa None")
esit(yt.oku(Ig(liste_hatasi="HTTP 500, kod 2"), SIMDI), None, "liste alınamazsa None")

giden = []
esit(yt.gonder(y, post=lambda u, timeout, json: giden.append((u, json)) or Yanit()), True, "gönderilir")
esit(len(giden), 2, "iki yorum gider")
esit(set(giden[0][1]), {"uygulama", "surum", "platform", "cihaz", "metin", "web_sitesi", "acildi_ms"}, "yalnız uç alanları")
esit(any(a in str(giden) for a in ("birkisi", "dorduncu", "@")), False, "kullanıcı adı gitmez")
esit(yt.gonder(y, post=lambda *a, **k: Yanit(503)), False, "uç kapalıysa durur")
esit(yt.gonder(y, post=lambda *a, **k: Yanit(422)), True, "uygunsuz yorum ötekileri durdurmaz")


def gunluk(ig, deneme=False):
    g = []
    eski, yt.gonder = yt.gonder, lambda yorumlar: g.append(yorumlar) or True
    c = io.StringIO()
    try:
        with contextlib.redirect_stdout(c):
            yt.calistir(ig, deneme)
    finally:
        yt.gonder = eski
    return c.getvalue(), g


m, g = gunluk(Ig())
esit(("okundu" in m, len(g), "görünsün" in m or "birkisi" in m or any(c.isdigit() for c in m)), (True, 1, False),
     "günlükte metin, ad ya da sayı yok")
m, g = gunluk(Ig(), True)
esit(("deneme" in m, g), (True, []), "denemede gönderilmez")
m, g = gunluk(Ig(patla=True))
esit(("::warning::" in m, "gizli" in m, g), (True, False, []), "hata fırlatmaz, ayrıntı yazmaz")
yt.YORUM_TOPLA = False
esit(gunluk(Ig()), ("", []), "kapatma")
yt.YORUM_TOPLA = True
import sayfa  # noqa: E402
esit(yt.UC, sayfa.FIKIR_UCU, "uç siteyle aynı")
r = (Path(__file__).parent / "rapor.py").read_text(encoding="utf-8")
esit(r.index("ozel_depoya_yaz(yol, metin") < r.index("yorum_topla.calistir(ig, deneme)"), True, "rapor önce yazılır")

print(f"test_yorum_topla: {gecen} sınama geçti")
