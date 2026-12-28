# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""bot/kiyas.py sınamaları (ağ yok; sahte kayıt, sahte Instagram, sahte sayım). Çalıştır: python bot/test_kiyas.py"""
import contextlib
import io
import json
import os
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

os.environ.update(KIYAS_ARA_SN="0", KIYAS_YENIDEN_SN="0", KIYAS_OKUMA_ARA_SN="0")
sys.path.insert(0, str(Path(__file__).parent))
import kitap_tanitim  # noqa: E402
import kiyas as k  # noqa: E402
import main  # noqa: E402
import sinir  # noqa: E402

gecen = 0


def esit(a, b, ad):
    global gecen
    assert a == b, f"{ad}: {a!r} != {b!r}"
    gecen += 1


def sessiz(f, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()) as c:
        r = f(*a, **kw)
    return r, c.getvalue()


GUN = date(2027, 1, 2)
KAY = lambda g, a, d, **kw: {"gumus": g, "altin": a, "dolar": d, **kw}  # noqa: E731
ARSIV = {"2025-12-31": KAY(70.0, 4300.0, 43.0, kur_tarihi="2025-12-31"), "2026-01-28": KAY(115.0, 5000.0, 43.0),
         "2026-06-01": KAY(80.0, 4400.0, 46.0), "2025-10-01": KAY(500.0, 1.0, 40.0)}
GECMIS = {"2026-12-31": KAY(42.0, 3700.0, 51.6, kur_tarihi="2026-12-31"), "2027-01-01": KAY(900.0, 3700.0, 51.6)}

# takvim: yalnız 2 Ocak 2027; o gün cumartesi ve kitap tanıtımı yok
esit((list(k.GUNLER), GUN.weekday(), kitap_tanitim.kitap_gunu(GUN)), ([GUN], 5, None), "gün")

# hesap
h, _ = sessiz(k.hesapla, ARSIV, GECMIS, 2026)
esit({a: round(v, 2) for a, v in h["deger"].items()},
     {"dolar": 12000.0, "altin": round(1e4 * 3700 * 51.6 / (4300 * 43), 2), "gumus": 7200.0}, "10.000 ₺'nin değerleri")
esit((h["zirve"]["gun"], round(h["zirve"]["deger"], 2)), ("2026-01-28", round(1e4 * 115 / 70, 2)), "zirve yalnız 2026 içinden")
for ad, a, g in (("yıl başı yok", {}, GECMIS), ("yıl sonu yok", ARSIV, {}), ("fiyat sıfır", ARSIV, {"2026-12-31": KAY(0, 1, 1)}),
                 ("alan eksik", ARSIV, {"2026-12-31": {"gumus": 42.0}}), ("bozuk değer", ARSIV, {"2026-12-31": KAY("x", 1, 1)}),
                 ("dolar 10 kat", ARSIV, {"2026-12-31": KAY(42.0, 3700.0, 516.0)}), ("kayıt boş", ARSIV, None)):
    r, gunluk = sessiz(k.hesapla, a, g, 2026)
    esit((r, "::warning::" in gunluk), (None, True), f"üretilmez, uyarılır: {ad}")

# görünen değerler
v = k.sablon_verisi(h)
esit([(s["ad"], s["metin"], s["deg"]["yon"], s["deg"]["metin"]) for s in v["satirlar"]],
     [("Dolar", "12.000", "artis", "%20,0"), ("Altın", "10.326", "artis", "%3,3"), ("Gümüş", "7.200", "dusus", "%28,0")], "satırlar")
esit(([s["notu"] for s in v["satirlar"]], v["donem"]),
     ([None, None, "28 Ocak'ta 16.429 ₺ değerindeydi"], "31 Aralık 2025 – 31 Aralık 2026"), "zirve notu ve dönem")
esit((max(s["oran"] for s in v["satirlar"]), v["esik"]), (100.0, 83.33), "çubuk en büyük değere göre")
az = k.sablon_verisi({**h, "deger": {"dolar": 9000.0, "altin": 8000.0, "gumus": 7000.0}, "zirve": None})
esit((az["esik"], az["satirlar"][0]["oran"], az["satirlar"][2]["notu"]), (100.0, 90.0, None), "hepsi düşükse eşik tam boy")
esit(k.sablon_verisi({**h, "zirve": {"gun": "2026-02-01", "deger": 10100.0}})["satirlar"][2]["notu"], None, "anlamsız zirve yazılmaz")
esit([f"{a}'{b}" for a, b in zip(main.AYLAR, k.BULUNMA)],
     ["Ocak'ta", "Şubat'ta", "Mart'ta", "Nisan'da", "Mayıs'ta", "Haziran'da", "Temmuz'da", "Ağustos'ta", "Eylül'de", "Ekim'de",
      "Kasım'da", "Aralık'ta"], "ay ekleri")

# açıklama (Rıdvan'ın onayladığı metin)
KUNYE = '"Pearl of Wisdom" (Meta Sound Collection)'
metin = k.aciklama(h, KUNYE)
tam = main.aciklama_telif(metin)
for parca in ("2026'da 10.000 ₺ ne oldu?", "Yılbaşında 10.000 ₺ ile alınsaydı, yıl sonundaki değeri: dolar 12.000 ₺, altın 10.326 ₺, "
              "gümüş 7.200 ₺.", "Bir tanıdığınıza gönderin.", "Alış-satış farkı, vergi ve enflasyon hesapta yok.",
              "yatırım tavsiyesi değildir", "MetalCharts", "Frankfurter", "31.12.2025 ve 31.12.2026", f"Müzik: {KUNYE}"):
    esit(parca in metin, True, f"açıklamada: {parca}")
esit((tam.startswith(k.baslik(2026)), main.ACIKLAMA_TELIF in tam, main.ig_uzunluk(tam) < 2200, tam.count("#")), (True, True, True, 5),
     "imza, telif, uzunluk, etiket")
esit("Müzik" in k.aciklama(h, ""), False, "müzik yoksa künye yok")

# müzik: haftalık özetin parçası değil
secilen = []
eskiler = (Path.exists, main._muzik_cozulur)
Path.exists, main._muzik_cozulur = lambda self: True, lambda yol: True
try:
    import muzik_havuzu as mh
    secim = mh.ideal(GUN, "hafta", main.MUZIK_HAVUZU_TURLERI, main.MUZIK_HAVUZU_BASLANGIC, len(main.MUZIK_PARCALARI))
    komsu = {main.MUZIK_PARCALARI[secim[x]]["anahtar"] for x in ("parca", "sonraki")}
    esit(k._muzik(GUN)["anahtar"] in komsu, False, "haftalık özetten ve ertesi paylaşımdan farklı parça")
    Path.exists = lambda self: self.name != "muzik.mp3"
    esit(k._muzik(GUN)["anahtar"], main.MUZIK_PARCALARI[secim["sonraki"]]["anahtar"], "üçüncü parça yoksa haftalık özetten farklı olan")
finally:
    Path.exists, main._muzik_cozulur = eskiler

# üretim
d, veri = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
(veri / "arsiv.json").write_text(json.dumps(ARSIV))
(veri / "gecmis.json").write_text(json.dumps(GECMIS))
cagri = []


def uret(gun=GUN, video=True, veri=veri, parca=None):
    eskiler = (main.gorsel_uret, main.hareketli_video_uret, k._muzik)
    main.gorsel_uret = lambda t, v, y: Path(y).write_bytes(b"x")
    main.hareketli_video_uret = lambda t, v, y, sure, muzik: cagri.append((t, sure, muzik)) or Path(y).write_bytes(b"x") and video
    k._muzik = lambda g: parca
    try:
        return sessiz(k.hazirla, d, gun, veri)[0]
    finally:
        main.gorsel_uret, main.hareketli_video_uret, k._muzik = eskiler


for ad, kw in (("günü değil", {"gun": date(2027, 1, 9)}), ("video çıkmadı", {"video": False}), ("dosyalar inmedi", {"veri": d / "yok"})):
    (d / k.META).write_text("{}")
    esit((uret(**kw), (d / k.META).exists()), (None, False), f"içerik yok, eskisi silinir: {ad}")
bos = Path(tempfile.mkdtemp())
(bos / "arsiv.json").write_text(json.dumps(ARSIV))
(bos / "gecmis.json").write_text("{}")
esit(uret(veri=bos), None, "31 Aralık kaydı yoksa üretilmez")
k.KIYAS = False
esit(uret(), None, "kapatma")
k.KIYAS = True
pearl = next(p for p in main.MUZIK_PARCALARI if p["anahtar"] == "pearl")
meta = uret(parca=pearl)
esit((meta["dosya"], meta["kapak"], meta["kapak_ms"], cagri[-1], meta["muzik"]),
     ("kiyas-2026.mp4", "kiyas-2026-kapak.jpg", 11000, ("kiyas", 12, pearl["yerel"]), pearl["ad"]), "Reels, kapak, süre, müzik")
esit((json.loads((d / k.META).read_text()) == meta, main.muzik_kunyesi(pearl) in meta["aciklama"]), (True, True), "bilgi dosyası, künye")
tam = main.aciklama_telif(meta["aciklama"])
eski = main.muzik_adi
for ad, var in (("Autumn Piano", True), (None, False)):
    main.muzik_adi = lambda ad=ad: ad
    m = uret()
    esit((m["muzik"], "Müzik:" in m["aciklama"]), (ad, var), f"parça yoksa olağan müzik ({ad}) ve künyesi")
main.muzik_adi = eski
uret(parca=pearl)

# paylaşım
SAAT = datetime(2027, 1, 2, 10, 5, tzinfo=k.TR)


class Sahne:
    def __init__(self, instagram=(), sayi=0, gorunen="2", hata=None, cikti=False, okuma_hatasi=False, sayim_hatasi=False,
                 sonra_okunamaz=False, kez=9, hazirlik_hatasi=0):
        self.kez, self.hazirlik_hatasi = kez, hazirlik_hatasi
        self.olay, self.instagram, self.sayi, self.hata, self.cikti = [], list(instagram), sayi, hata, cikti
        self.okuma_hatasi, self.sayim_hatasi, self.sonra_okunamaz = okuma_hatasi, sayim_hatasi, sonra_okunamaz
        self.gorunen = Path(tempfile.mkdtemp()) / "gorunen.txt"
        if gorunen is not None:
            self.gorunen.write_text(gorunen)

    def istek(self, yontem, yol, **p):
        if yontem == "GET":
            if self.okuma_hatasi:
                raise RuntimeError("okunamadı")
            return {"data": self.instagram}
        self.olay.append("yayımla")
        if self.hata and self.kez:
            self.kez -= 1
            self.okuma_hatasi = self.sonra_okunamaz
            if self.cikti:
                self.instagram.append({"caption": tam, "timestamp": "2027-01-02T07:06:00+0000"})
            raise self.hata
        return {"id": "m"}

    def konteyner(self, kid, url, meta, taban):
        self.olay.append(("hazırla", url, taban))
        if self.hazirlik_hatasi:
            self.hazirlik_hatasi -= 1
            raise RuntimeError(f"access_token={GIZLI}")
        return {"id": "k"}

    def say(self, simdi):
        if self.sayim_hatasi:
            raise sinir.SayilamadiHatasi("x")
        return [("c", simdi, "paylaşıldı", "x", self.sayi)] if self.sayi else []


def paylas(s, simdi=SAAT, cikti=d):
    eskiler = (main._istek, main._url_hazir_mi, main.hesap_bilgisi, main._reels_konteyneri, sinir.say)
    main._istek, main._url_hazir_mi = s.istek, lambda u, sure_sn: None
    main.hesap_bilgisi, main._reels_konteyneri, sinir.say = lambda: {"user_id": "1"}, s.konteyner, s.say
    try:
        n, s.gunluk = sessiz(k.yayinla, cikti, "https://gunlukgumus.com/", s.gorunen, simdi)
        return n
    finally:
        main._istek, main._url_hazir_mi, main.hesap_bilgisi, main._reels_konteyneri, sinir.say = eskiler


s = Sahne()
esit((paylas(s), s.olay), (1, [("hazırla", "https://gunlukgumus.com/kiyas-2026.mp4", "https://gunlukgumus.com"), "yayımla"]),
     "olağan gün: tek Reels, hikâye yok")
bugunku = {"caption": tam, "timestamp": "2027-01-02T07:01:00+0000"}
for ad, kw, simdi in (
        ("bugün zaten var", {"instagram": [bugunku]}, SAAT), ("Instagram okunamıyor", {"okuma_hatasi": True}, SAAT),
        ("günlük sınır dolu", {"sayi": 2}, SAAT), ("sayım okunamıyor", {"sayim_hatasi": True}, SAAT),
        ("özetin sayısı yok", {"gorunen": None}, SAAT), ("başka gün", {}, SAAT + timedelta(days=1)),
        ("özet geç bitti", {}, SAAT.replace(hour=11, minute=30))):
    s = Sahne(**kw)
    esit((paylas(s, simdi), s.olay), (0, []), f"paylaşılmaz: {ad}")
esit(paylas(Sahne(sayi=1)), 1, "sınırda son yer kullanılabilir (1 + 2 + 1 = 4)")
esit(paylas(Sahne(instagram=[{"caption": "Haftalık özet", "timestamp": bugunku["timestamp"]}])), 1, "haftalık özet engellemez")
GIZLI = "IGAA" + "x" * 190
for ad, kw, n in (("çıkmadı", {}, 0), ("hata döndü ama çıktı", {"cikti": True}, 1), ("belirsiz: sayılır", {"sonra_okunamaz": True}, 1)):
    s = Sahne(hata=RuntimeError(f"HTTPSConnectionPool: /me/media?access_token={GIZLI}"), **kw)
    esit((paylas(s), s.olay.count("yayımla"), "xxx" in s.gunluk, "paylaşılamadı" in s.gunluk), (n, 1, False, True), f"yayın hatası, {ad}")
for ad, kw, bekle in (("hazırlık bir kez düştü: ikinci denemede gider", {"hazirlik_hatasi": 1}, (1, 2, 1)),
                      ("hazırlık iki kez düştü: gitmez", {"hazirlik_hatasi": 2}, (0, 2, 0)),
                      ("yayın isteği gittiyse engelde de yinelenmez", {"hata": main.ErisimEngeli("x"), "kez": 1}, (0, 1, 1)),
                      ("engel dese de çıkmış: ikinci kez paylaşmaz", {"hata": main.ErisimEngeli("x"), "cikti": True}, (1, 1, 1)),
                      ("engel, sonra okunamıyor: sayılır, yinelemez", {"hata": main.ErisimEngeli("x"), "sonra_okunamaz": True}, (1, 1, 1))):
    s = Sahne(**kw)
    esit((paylas(s), sum(o != "yayımla" for o in s.olay), s.olay.count("yayımla")), bekle, ad)
    esit("xxx" in s.gunluk, False, f"anahtar günlüğe düşmez: {ad}")
k.YENIDEN_SINIR_SN, eski = -1, k.YENIDEN_SINIR_SN
s = Sahne(hazirlik_hatasi=1)
esit((paylas(s), len(s.olay)), (0, 1), "ilk deneme uzun sürdüyse ikincisi yok")
k.YENIDEN_SINIR_SN = eski
k.YAYIN_SINIR_SN, eski = -1, k.YAYIN_SINIR_SN
s = Sahne()
esit((paylas(s), s.olay.count("yayımla")), (0, 0), "çok geç kaldıysa yayın isteği gönderilmez")
k.YAYIN_SINIR_SN = eski
esit(paylas(Sahne(), cikti=tempfile.mkdtemp()), 0, "içerik yoksa 0")


# komut satırı
def komut(*arg, bugun=GUN, zaman=True):
    class Saat(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(bugun.year, bugun.month, bugun.day, 9, 0, tzinfo=tz)
    eskiler = (k.datetime, k.yayinla, kitap_tanitim.zaman_var, sys.argv)
    k.datetime, k.yayinla, kitap_tanitim.zaman_var, sys.argv = Saat, lambda *a: 1, lambda t: zaman, ["x", *arg]
    try:
        return sessiz(k.main_)[1]
    except SystemExit as e:
        return e.code
    finally:
        k.datetime, k.yayinla, kitap_tanitim.zaman_var, sys.argv = eskiler


esit([komut("bugun-mu"), komut("bugun-mu", bugun=date(2026, 12, 26)), komut("bugun-mu", zaman=False)], ["", 1, 1], "günü ve zamanı")
esit([s.split("\t") for s in komut("indirilecekler").splitlines()], [list(x) for x in k.DOSYALAR], "indirilecek dosyalar")
os.environ["KIYAS_GORUNEN_DOSYA"] = str(d / "n.txt")
komut("yayinla", "--cikti", "x", "--url", "u", "--gorunen", "g")
esit((d / "n.txt").read_text(), "1", "sayı eser dosyasına yazılır")

# iş akışı
import yaml  # noqa: E402
akis = yaml.safe_load((main.KOK / ".github" / "workflows" / "paylas.yml").read_text(encoding="utf-8"))
adimlar = {a.get("name"): (ad, i, a) for ad, j in akis["jobs"].items() for i, a in enumerate(j.get("steps", []))}
A = "Kıyas Reels'i · "
for ad in ("üret", "siteye koy", "paylaş", "içerik sayısı", "içerik sayısını sakla"):
    a = adimlar[A + ad][2]
    esit((a.get("continue-on-error"), bool(a.get("timeout-minutes"))), (True, True), f"korumalı adım: {ad}")
esit(adimlar[A + "paylaş"][1] > adimlar["Görünen içerik sayısını sakla"][1], True, "haftalık özetten sonra")
kosul = adimlar[A + "paylaş"][2]["if"]
esit(("steps.paylas.outcome == 'success'" in kosul, "needs.uret.outputs.fikir != 'true'" in kosul), (True, True), "özet gitmediyse ya da öneri postu varsa gitmez")
esit(("inputs.deneme == false" in adimlar[A + "üret"][2]["if"], "tur == 'hafta'" in adimlar[A + "üret"][2]["if"]), (True, True), "denemede üretilmez")
esit(adimlar[A + "içerik sayısını sakla"][2]["with"]["name"].startswith(sinir.FIKIR_ESER_ONEKI), True, "günlük sayım eseri tanır")
esit("kiyas" in akis["jobs"]["uret"]["outputs"], True, "iş çıktısı")

print(f"test_kiyas: {gecen} sınama geçti")
