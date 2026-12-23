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
yt.YORUM_TOPLA = True   # canlıda kapalı olsa da kuralları sınanır (kapalı hâli aşağıda)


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
                {"id": "1", "timestamp": z(1), "comments_count": 6}, {"id": "5", "timestamp": z(3), "comments_count": 1, "caption": "💡 … gunlukgumus.com/fikir …"}, {"id": "2", "timestamp": z(2), "comments_count": 0},
                {"id": "3", "timestamp": z(30), "comments_count": 1}, {"id": "4", "timestamp": z(90), "comments_count": 9}]}, None)
        if self.yorum_hatasi:
            return None, self.yorum_hatasi
        return {"data": {"1": [
            {"id": "11", "text": "@gunlukgumus altının da haftalık değişimi olsa", "timestamp": z(1), "username": "birkisi"},
            {"id": "12", "text": "👏👏", "timestamp": z(1), "username": "ikinci"},
            {"id": "13", "text": "Teşekkür ederiz, değerlendireceğiz.", "timestamp": z(1), "username": "GunlukGumus"},
            {"id": "15", "text": "gümüş bu hafta çok düştü yahu", "timestamp": z(1), "username": "besinci"},
            {"id": "16", "text": "zamanı bozuk ama öneri olsun"},
            {"id": "14", "text": "eski bir öneri olsun, alınmaz", "timestamp": z(20), "username": "ucuncu"}],
            "3": [{"id": "31", "text": "emeğinize sağlık, harika sayfa", "timestamp": z(0), "username": "dorduncu"}],
            "5": [{"id": "51", "text": "ons grafiği ve dolar kuru", "timestamp": z(2), "username": "altinci"}]}[yol[0]]}, None


class Yanit:
    def __init__(self, kod=200, anahtar=None):
        self.status_code, self.anahtar = kod, anahtar

    def json(self):
        return {"mesaj_anahtari": self.anahtar}


esit(yt.temizle("@ali_veli.1  çok   güzel olmuş"), "çok güzel olmuş", "@ad ve boşluk temizlenir")
esit(yt.temizle("bana bilgi@ornek.com adresinden yazın"), "bana [gizlendi] adresinden yazın", "e-posta gizlenir")
esit(yt.temizle("çok güzel@ali_veli olmuş bence"), "çok güzel olmuş bence", "bitişik @ad da silinir")
esit(yt.temizle("＠ali_veli bunu da ekleyin"), "bunu da ekleyin", "tam genişlikli ＠ad silinir")
for _m, _b in (("Altın da OLSUN isterim", True), ("KEŞKE haftalık grafik olsa", True), ("ayar fiyatlarını da paylaşın", True),
               ("Gümüş bu hafta çok düştü", False), ("emeğinize sağlık, harika", False)):
    esit(yt.oneri_mi(_m), _b, f"öneri sözü: {_m}")
esit(yt.temizle("@ali süper"), "", "kısa yorum boş")
esit(len(yt.temizle("a" * 3000)), 1000, "en uzun 1000")
ig = Ig()
y = yt.oku(ig, SIMDI)
esit([m for _, m in y], ["altının da haftalık değişimi olsa", "ons grafiği ve dolar kuru"], "yalnız öneriler, yeni önce")
esit(ig.istekler, ["me", "me/media", "1/comments", "5/comments", "3/comments"], "yalnız yorumu olan yeni gönderiler sorulur")
esit(yt.oku(Ig(), SIMDI), y, "kimlik değişmez (aynı yorum ikinci kayıt açmaz)")
import re  # noqa: E402
esit(all(re.fullmatch(r"[A-Za-z0-9_-]{16,64}", k) for k, _ in y), True, "kimlik uç biçimine uyar")
esit(yt.oku(Ig(yorum_hatasi="HTTP 400, kod 10"), SIMDI), None, "izin yoksa None")
esit(yt.oku(Ig(liste_hatasi="HTTP 500, kod 2"), SIMDI), None, "liste alınamazsa None")

giden = []
esit(yt.gonder(y, post=lambda u, timeout, json: giden.append((u, json)) or Yanit()), True, "gönderilir")
esit(len(giden), 2, "iki yorum gider")
esit(set(giden[0][1]), {"uygulama", "surum", "platform", "cihaz", "metin", "web_sitesi", "acildi_ms"}, "yalnız uç alanları")
esit(any(a in str(giden) for a in ("birkisi", "altinci", "@")), False, "kullanıcı adı gitmez")
for _k in (503, 429, 500, 403, 404, 415):
    esit(yt.gonder(y, post=lambda *a, **k: Yanit(_k)), False, f"HTTP {_k} ulaşmadı sayılır")
esit(yt.gonder(y, post=lambda *a, **k: Yanit(400, "gecersiz")), False, "sözleşme bozuksa ulaşmadı sayılır")
esit(yt.gonder(y, post=lambda *a, **k: Yanit(400, "kisa")), True, "temizlenince kısa kalan yorum olağan")
esit(yt.gonder(y, post=lambda *a, **k: Yanit(), bitis=0.001), False, "süre sınırı: gönderme")
with contextlib.redirect_stdout(io.StringIO()):
    esit(yt.oku(Ig(), SIMDI, bitis=0.001), None, "süre sınırı: okuma")
esit(yt.gonder(y, post=lambda *a, **k: Yanit(422)), True, "uygunsuz yorum ötekileri durdurmaz")


def gunluk(ig, deneme=False):
    g = []
    eski, yt.gonder = yt.gonder, lambda yorumlar, bitis=None: g.append(yorumlar) or True
    c = io.StringIO()
    try:
        with contextlib.redirect_stdout(c):
            yt.calistir(ig, deneme)
    finally:
        yt.gonder = eski
    return c.getvalue(), g


m, g = gunluk(Ig())
esit(("okundu" in m, len(g), "değişimi" in m or "birkisi" in m or any(c.isdigit() for c in m)), (True, 1, False),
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
esit([yt.paylasim_saati(datetime(2026, 12, 21, *s)) for s in ((9, 50), (11, 35), (14, 0), (20, 0), (22, 0))],
     [True, False, True, True, False], "paylaşım saatlerinde okunmaz")
with contextlib.redirect_stdout(io.StringIO()):
    esit(yt.calistir(Ig(yorum_hatasi="HTTP 400, kod 10")), False, "izin yoksa iş kırmızı biter")


def ana(**ortam):
    import os
    cagri, eski, eski_t = [], (yt.calistir, yt.paylasim_saati), dict(os.environ)
    yt.calistir, yt.paylasim_saati = lambda ig, d: cagri.append(d) or ortam.get("sonuc", True), lambda s: ortam.get("saat", False)
    for k in ("IG_TOKEN", "DENEME"):
        os.environ.pop(k, None)
        if ortam.get(k):
            os.environ[k] = ortam[k]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return yt.main(), cagri
    finally:
        yt.calistir, yt.paylasim_saati = eski
        os.environ.clear()
        os.environ.update(eski_t)


esit(ana(), (1, []), "anahtar yoksa çıkış 1")
esit(ana(IG_TOKEN="x", DENEME="false"), (0, [False]), "zamanlı çalışma gönderir")
esit(ana(IG_TOKEN="x", DENEME="true", saat=True), (0, [True]), "deneme paylaşım saatinde de okur")
esit(ana(IG_TOKEN="x", saat=True), (0, []), "paylaşım saatinde okumadan biter")
esit(ana(IG_TOKEN="x", sonuc=False), (1, [False]), "ulaşmadıysa çıkış 1")
y_ = (Path(__file__).parent.parent / ".github" / "workflows" / "yorumlar.yml").read_text(encoding="utf-8")
esit("python bot/yorum_topla.py" in y_ and "'35 8 * * 1,2'" in y_, True, "kendi iş akışı")
esit("yorum_topla" in (Path(__file__).parent / "rapor.py").read_text(encoding="utf-8"), False, "kapalı rapora bağlı değil")

print(f"test_yorum_topla: {gecen} sınama geçti")
