# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""bot/fikir_postu.py sınamaları (ağ yok, sahte Instagram ve sahte sayım). Çalıştır: python bot/test_fikir_postu.py"""
import contextlib
import io
import json
import os
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

os.environ.update(FIKIR_ARA_SN="0", FIKIR_YENIDEN_SN="0", FIKIR_OKUMA_ARA_SN="0")
sys.path.insert(0, str(Path(__file__).parent))
import fikir_postu as fp  # noqa: E402
import kitap_tanitim  # noqa: E402
import main  # noqa: E402
import sinir  # noqa: E402
import yorum_topla  # noqa: E402

gecen = 0
fp.FIKIR_POSTU = True   # canlıda kapalı olsa da kuralları sınanır (kapalı hâli aşağıda)


def esit(a, b, ad):
    global gecen
    assert a == b, f"{ad}: {a!r} != {b!r}"
    gecen += 1


# takvim
gunler = [date(2026, 12, 16) + timedelta(days=i) for i in range(800)]
var = {g: fp.metin_no(g) for g in gunler if fp.metin_no(g) is not None}
esit(list(var)[:5], [date(2027, 1, 2), date(2027, 1, 30), date(2027, 2, 6), date(2027, 2, 20), date(2027, 3, 6)], "ilk günler")
esit({g.weekday() for g in var}, {5}, "yalnız cumartesi")
aylar = {}
for g, n in var.items():
    aylar.setdefault((g.year, g.month), []).append(n)
aylar.pop(max(aylar))
esit(set(map(tuple, aylar.values())), {(0, 1)}, "her ay iki kez, iki metin sırayla")
esit([g for g in var if kitap_tanitim.kitap_gunu(g) is not None], [], "kitap tanıtımı gününde yok")
eski = kitap_tanitim.kitap_gunu
kitap_tanitim.kitap_gunu = lambda g: 1
esit(fp.metin_no(date(2027, 2, 6)), None, "kitap günüyse gitmez")
kitap_tanitim.kitap_gunu = eski
fp.FIKIR_POSTU = False
esit(fp.metin_no(date(2027, 1, 2)), None, "kapatma")
fp.FIKIR_POSTU = True

# açıklama
tam = main.aciklama_telif(fp.ACIKLAMA)
esit(fp.IMZA in tam and main.ACIKLAMA_TELIF in tam and main.ig_uzunluk(tam) < 2200, True, "imza, telif, uzunluk")
esit(tam.count("#"), 5, "en çok 5 etiket")
esit(yorum_topla.CAGRI in fp.ACIKLAMA, True, "yorum okuma bu gönderiyi tanır")
esit("yatırım tavsiyesi değildir" in fp.ACIKLAMA, True, "yasal cümle")

# üretim: günü değilse dosya yok, eski dosya silinir
d = Path(tempfile.mkdtemp())
(d / fp.META).write_text("{}")
esit((fp.hazirla(d, date(2027, 1, 9)), (d / fp.META).exists()), (None, False), "günü değilse içerik yok")
cagri = []
eski_g, main.gorsel_uret = main.gorsel_uret, lambda t, v, y: cagri.append((t, v)) or Path(y).write_bytes(b"x")
with contextlib.redirect_stdout(io.StringIO()):
    meta = fp.hazirla(d, date(2027, 1, 30))
main.gorsel_uret = eski_g
esit((cagri[0][0], cagri[0][1]["baslik"][0], meta["dosya"]), ("fikir-gonderi", "Bu sayfayı", "fikir-postu-2027-01-30.jpg"), "ikinci metin")

# paylaşım
SAAT = datetime(2027, 1, 30, 10, 5, tzinfo=fp.TR)


class Sahne:
    def __init__(self, instagram=(), sayi=0, gorunen="2", hatalar=(), okuma_hatasi=False, sayim_hatasi=False):
        self.olay, self.instagram, self.sayi, self.hatalar = [], list(instagram), sayi, list(hatalar)
        self.okuma_hatasi, self.sayim_hatasi = okuma_hatasi, sayim_hatasi
        self.gorunen = Path(tempfile.mkdtemp()) / "gorunen.txt"
        if gorunen is not None:
            self.gorunen.write_text(gorunen)

    def istek(self, yontem, yol, **p):
        if yontem == "GET":
            if self.okuma_hatasi:
                raise RuntimeError("okunamadı")
            return {"data": self.instagram}
        if yol.endswith("/media"):
            self.olay.append(("hazırla", p["image_url"], p["caption"]))
            return {"id": "k"}
        h = self.hatalar.pop(0) if self.hatalar else None
        if h:
            if h[1]:   # hata döndü ama çıktı
                self.instagram.append({"caption": tam, "timestamp": "2027-01-30T07:06:00+0000"})
            raise h[0]
        self.olay.append("yayımla")
        return {"id": "m"}

    def say(self, simdi):
        if self.sayim_hatasi:
            raise sinir.SayilamadiHatasi("x")
        return [("c", simdi, "paylaşıldı", "x", self.sayi)] if self.sayi else []


def paylas(s, simdi=SAAT, cikti=d):
    eskiler = (main._istek, main._url_hazir_mi, main.hesap_bilgisi, main._hazir_olmasini_bekle, sinir.say)
    main._istek, main._url_hazir_mi = s.istek, lambda u, sure_sn: None
    main.hesap_bilgisi, main._hazir_olmasini_bekle, sinir.say = lambda: {"user_id": "1"}, lambda i: None, s.say
    try:
        with contextlib.redirect_stdout(io.StringIO()) as c:
            n = fp.yayinla(cikti, "https://gunlukgumus.com/", s.gorunen, simdi)
        s.gunluk = c.getvalue()
        return n
    finally:
        main._istek, main._url_hazir_mi, main.hesap_bilgisi, main._hazir_olmasini_bekle, sinir.say = eskiler


s = Sahne()
esit((paylas(s), s.olay), (1, [("hazırla", "https://gunlukgumus.com/fikir-postu-2027-01-30.jpg", tam), "yayımla"]), "olağan gün")
bugunku = {"caption": tam, "timestamp": "2027-01-30T07:01:00+0000"}
for ad, kw, simdi in (
        ("bugün zaten var", {"instagram": [bugunku]}, SAAT), ("Instagram okunamıyor", {"okuma_hatasi": True}, SAAT),
        ("günlük sınır dolu", {"sayi": 2}, SAAT), ("sayım okunamıyor", {"sayim_hatasi": True}, SAAT),
        ("özetin sayısı yok", {"gorunen": None}, SAAT), ("başka gün", {}, SAAT + timedelta(days=1)),
        ("özet geç bitti", {}, SAAT.replace(hour=11, minute=30))):
    s = Sahne(**kw)
    esit((paylas(s, simdi), s.olay), (0, []), f"paylaşılmaz: {ad}")
s = Sahne(sayi=1)
esit(paylas(s), 1, "sınırda son yer kullanılabilir (1 + 2 + 1 = 4)")
s = Sahne(instagram=[{**bugunku, "timestamp": "2027-01-02T07:01:00+0000"}])
esit(paylas(s), 1, "eski gönderi engellemez")
s = Sahne(hatalar=[(main.ErisimEngeli("engel"), False)])
esit((paylas(s), s.olay.count("yayımla")), (1, 1), "geçici engelde bir kez daha dener")
s = Sahne(hatalar=[(main.ErisimEngeli("engel"), True)])
esit((paylas(s), s.olay.count("yayımla"), len(s.olay)), (1, 0, 1), "hata dönse de çıkmışsa ikinci kez paylaşmaz, sayılır")
s = Sahne(hatalar=[(RuntimeError("bozuk"), False)])
esit((paylas(s), len(s.olay)), (0, 1), "başka hatada yeniden denemez")
GIZLI = "IGAA" + "x" * 190
s = Sahne(hatalar=[(RuntimeError(f"HTTPSConnectionPool: /me/media?access_token={GIZLI}"), False)])
paylas(s)
esit(("xxx" in s.gunluk, "paylaşılamadı" in s.gunluk), (False, True), "hata metni (anahtar) günlüğe düşmez")


class Belirsiz(Sahne):   # yayın isteği zaman aşımına uğrar, ardından liste de okunamaz
    def istek(self, yontem, yol, **p):
        if yol.endswith("media_publish"):
            self.okuma_hatasi = True
            raise TimeoutError("x")
        return super().istek(yontem, yol, **p)


esit(paylas(Belirsiz()), 1, "yayın isteği gitti, sonuç belirsiz: sayılır")
esit(paylas(Sahne(), cikti=tempfile.mkdtemp()), 0, "içerik yoksa 0")

# komut satırı: özetin saatine az kaldıysa üretilmez; sayı dosyaya yazılır
def komut(*arg, gun=None, zaman=True):
    cagri = []
    eskiler = (fp.hazirla, fp.yayinla, fp.metin_no, kitap_tanitim.zaman_var, sys.argv)
    fp.hazirla, fp.yayinla = lambda c, g: cagri.append(g), lambda *a: 1
    fp.metin_no, kitap_tanitim.zaman_var, sys.argv = lambda g: gun, lambda t: zaman, ["x", *arg]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fp.main_()
    finally:
        fp.hazirla, fp.yayinla, fp.metin_no, kitap_tanitim.zaman_var, sys.argv = eskiler
    return len(cagri)


esit([komut("hazirla", "--cikti", "x", gun=0), komut("hazirla", "--cikti", "x", gun=0, zaman=False),
      komut("hazirla", "--cikti", "x"), komut("hazirla", "--cikti", "x", "--tur", "reels", gun=0)], [1, 0, 0, 0], "üretim yalnız günü ve zamanı varsa")
os.environ["FIKIR_GORUNEN_DOSYA"] = str(d / "n.txt")
komut("yayinla", "--cikti", "x", "--url", "u", "--gorunen", "g")
esit((d / "n.txt").read_text(), "1", "sayı eser dosyasına yazılır")

# günlük sayım: eser her zaman eklenir
calistirma = [{"id": 7}]
isler = {7: [{"name": sinir.YAYIN_ISI, "status": "completed", "conclusion": "success", "completed_at": "2027-01-30T07:10:00Z"}]}
esit(sinir.toplam(sinir.paylasim_sayisi(calistirma, isler, SAAT, 0, {7: ["onizleme-hafta", "gorunen-1-2", "fikir-gorunen-1-1"]})), 3,
     "öneri postu günlük sınıra sayılır")

# iş akışı
import yaml  # noqa: E402
akis = yaml.safe_load((main.KOK / ".github" / "workflows" / "paylas.yml").read_text(encoding="utf-8"))
adimlar = {a.get("name"): (ad, i, a) for ad, j in akis["jobs"].items() for i, a in enumerate(j.get("steps", []))}
for ad in ("Öneri postu · üret", "Öneri postu · siteye koy", "Öneri postu · paylaş", "Öneri postu · içerik sayısı",
           "Öneri postu · içerik sayısını sakla"):
    a = adimlar[ad][2]
    esit((a.get("continue-on-error"), bool(a.get("timeout-minutes"))), (True, True), f"korumalı adım: {ad}")
esit(adimlar["Öneri postu · paylaş"][1] > adimlar["Görünen içerik sayısını sakla"][1], True, "haftalık özetten sonra")
esit("steps.paylas.outcome == 'success'" in adimlar["Öneri postu · paylaş"][2]["if"], True, "özet gitmediyse gitmez")
esit("inputs.deneme == false" in adimlar["Öneri postu · üret"][2]["if"], True, "denemede üretilmez")
esit("GITHUB_TOKEN" in adimlar["Öneri postu · paylaş"][2]["env"], True, "sayım için anahtar")

print(f"test_fikir_postu: {gecen} sınama geçti")
