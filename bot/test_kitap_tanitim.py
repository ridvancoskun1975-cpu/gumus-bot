# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""bot/kitap_tanitim.py sınaması: takvim (tarih → sayı), ses ve müzik planı, okuma metni, önceden kayıtlı ses (canlı
seslendirme yok, yedek yol), açıklama, paylaşım sırası ve hata yolları, günlük sınır muafiyeti (sinir.KITAP_TANITIM_MUAF;
28 Aralık akşam özeti hikâyesiyle gider), iş akışı adımlarının korumaları, telif satırı."""
import array
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import wave
from datetime import date, datetime, timezone
from pathlib import Path

os.environ["KITAP_ARA_SN"] = "0"
os.environ["KITAP_YENIDEN_SN"] = "0"
os.environ["KITAP_OKUMA_ARA_SN"] = "0"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kitap_tanitim as kt  # noqa: E402
import main  # noqa: E402
import rapor  # noqa: E402
import ses  # noqa: E402
import sinir  # noqa: E402
import vitrin  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
TR = kt.TR
gecen = 0


def esit(a, b, ad):
    global gecen
    assert a == b, f"{ad}: beklenen {b!r}, gelen {a!r}"
    gecen += 1


# ---------------------------------------------------------------- takvim
esit(kt.GUNLER, {date(2026, 12, 12): 20, date(2026, 12, 19): 13, date(2026, 12, 26): 6, date(2026, 12, 28): 4},
     "günler ve geri sayım")
for g, n in kt.GUNLER.items():
    esit((kt.CIKIS - g).days, n, f"{g}: sayı 1 Ocak 2027'ye kalan gün")
esit([g.weekday() for g in sorted(kt.GUNLER)], [5, 5, 5, 0], "üç cumartesi ve 28 Aralık pazartesi")
sabah = lambda g, s=9, d=20: datetime(g.year, g.month, g.day, s, d, tzinfo=TR)  # noqa: E731
esit(kt.bugun("hafta", sabah(date(2026, 12, 12))), 20, "12 Ara haftalık özet çalıştırması taşır")
esit(kt.bugun("reels", sabah(date(2026, 12, 28))), 4, "28 Ara sabah Reels'i çalıştırması taşır")
esit(kt.bugun("post", sabah(date(2026, 12, 28), 19)), None, "28 Ara akşam özeti taşımaz")
esit(kt.bugun("yorum", sabah(date(2026, 12, 13))), None, "pazar yorumu taşımaz")
esit(kt.bugun("hafta", sabah(date(2026, 12, 5))), None, "takvim dışı cumartesi")
esit(kt.bugun("reels", sabah(date(2026, 12, 14))), None, "takvim dışı pazartesi")
esit(kt.bugun("hafta", sabah(date(2027, 1, 2))), None, "çıkıştan sonra yok")
kt.KITAP_TANITIM = False
esit([kt.bugun(t, sabah(g)) for g, t in ((date(2026, 12, 12), "hafta"), (date(2026, 12, 28), "reels"))], [None, None],
     "KITAP_TANITIM = False: hiçbir gün")
kt.KITAP_TANITIM = True

# ---------------------------------------------------------------- ses ve müzik planı (belirlenimli)
pl = kt.plan()
esit(pl, kt.plan(), "plan her çağrıda aynı")
muzikler = [pl[g]["muzik"] for g in sorted(pl)]
sesler = [pl[g]["ses"] for g in sorted(pl)]
esit(all(a != b for a, b in zip(muzikler, muzikler[1:])), True, "art arda aynı müzik yok")
esit(len(set(muzikler)), 4, "dört günde dört ayrı parça")
esit(set(muzikler) <= set(kt.PLAN_MUZIKLER), True, "parçalar havuzdan")
esit(set(sesler), {"Sulafat", "Orus"}, "iki ses de en az bir kez")
for g in pl:
    esit(pl[g]["muzik"] != kt.olagan_muzik(g), True, f"{g}: önceki olağan paylaşımla aynı parça değil")
esit(kt.uslup("Orus"), ses.USLUP_ERKEK, "Orus erkek üslubu")
esit(kt.uslup("Sulafat"), ses.USLUP, "Sulafat rehber üslubu")

# ---------------------------------------------------------------- okuma metni (14:36 önlemi)
for n in kt.GUNLER.values():
    o = kt.okuma(n)
    esit(len(o), 4, f"{n}: dört sahne")
    tum = " ".join(o)
    esit(any(c.isdigit() for c in tum), False, f"{n}: okumada rakam yok (sayılar yazıyla)")
    esit(":" in tum, False, f"{n}: iki nokta üst üste yok")
    esit("." not in tum.replace(". ", " ").rstrip("."), True, f"{n}: site adı noktalı değil")
    esit("link" in tum.lower() or "pdf" in tum.lower() or ".com" in tum, False, f"{n}: link bio, PDF, .com okunmaz")
    esit(f"{ses.sayi_yazi(n)} gün kaldı" in o[0], True, f"{n}: sayı yazıyla")
esit("günlük gümüş nokta kom" in kt.okuma(20)[3], True, "site okunuşu")
esit("pi di ef" in kt.okuma(20)[1], True, "PDF okunuşu")


# ---------------------------------------------------------------- açıklama
for n in kt.GUNLER.values():
    for sesli in (True, False):
        a = kt.aciklama(n, sesli, '"Daybreak" (Meta Sound Collection)')
        t = main.aciklama_telif(a)
        esit(len(t) <= 2200, True, f"{n}: açıklama ≤ 2200 ({len(t)})")
        esit(main.ACIKLAMA_TELIF in t, True, f"{n}: telif satırı")
        esit(t.rstrip().splitlines()[-1], kt.HASHTAG, f"{n}: etiketler son satırda")
        esit(any(y in a.lower() for y in kt.YASAK), False, f"{n}: yasak söz yok")
        esit(a.startswith(f"📘 {n} gün kaldı: Gümüş uzmanlık kitabının 2027 baskısı"), True, f"{n}: ilk satır")
        esit(ses.ACIKLAMA_SATIRI in a, sesli, f"{n}: yapay zekâ satırı yalnız seslide")
        esit("Bilgi amaçlıdır, yatırım tavsiyesi değildir." in a, True, f"{n}: uyarı")
        esit("Müzik: " in a, True, f"{n}: Reels'te müzik künyesi")
    g = kt.aciklama(n, True, "x", gonderi=True)
    esit(ses.ACIKLAMA_SATIRI in g or "Müzik:" in g, False, f"{n}: gönderide yapay zekâ satırı ve müzik yok")
    esit(rapor.aciklamadan_ad({"caption": kt.aciklama(n, True, "x")}), "Kitap tanıtımı", f"{n}: raporda adıyla")
    esit(main.instagram_bugun_paylasildi({"tur": "post"}, simdi=sabah(date(2026, 12, 28), 19, 30),
                                         istek=lambda *a, **k: {"data": [{"id": "1", "caption": kt.aciklama(n, True, "x"),
                                                                          "timestamp": "2026-12-28T07:05:00+0000"}]}),
         None, f"{n}: kitap içeriği akşam özetinin çift paylaşım kilidine takılmaz")
sablon = (KOK / "templates" / "kitap.html").read_text(encoding="utf-8").lower()
esit(any(y in sablon for y in ("en iyi", "en kapsamlı", "uzman olursunuz", "claude", "gemini")), False,
     "şablonda yasak söz yok")


# ---------------------------------------------------------------- önceden kayıtlı ses: canlı seslendirme YOK
def canli_yasak(*a, **k):
    raise AssertionError("paylaşım günü canlı seslendirme çağrıldı")


ses.seslendir = canli_yasak
ses.rehber_seslendir = canli_yasak
ses.kisa_seslendir = canli_yasak
cagri = {}


def sahte_video(tur, veri, mp4, sure=7, seslendirme=None, muzik=None, muzik_baslangic=0.0):
    cagri.update(tur=tur, sure=sure, seslendirme=seslendirme, muzik=muzik, kare_sn=veri.get("kare_sn"),
                 sayi=veri.get("sayi"), parca=main._MUZIK["parca"])
    Path(mp4).write_bytes(b"mp4")
    return True


main.hareketli_video_uret = sahte_video
main.gorsel_uret = lambda tur, veri, yol: Path(yol).write_bytes(b"jpg")
rozet = []
vitrin.rozet_ekle = lambda mp4, y=None: rozet.append(y) or True
kt.muzik_sec = lambda gun: None   # sınamada müzik dosyası yok


def wav_yaz(yol, sn):
    with wave.open(str(yol), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(array.array("h", [0] * int(sn * 24000)).tobytes())


def kayit_kur(klasor, gun, n, ses_adi="Orus", bozuk=False):
    ks = [5.0, 4.0, 5.5, 5.75]
    wav = Path(klasor) / f"{kt.kayit_adi(gun)}.wav"
    wav_yaz(wav, sum(ks) + 0.05)
    bilgi = {"gun": gun.isoformat(), "sayi": n, "ses": ses_adi, "kare_sn": ks, "sure": sum(ks), "metin": kt.okuma(n),
             "sha256": hashlib.sha256(wav.read_bytes()).hexdigest()}
    if bozuk:
        bilgi["sha256"] = "0" * 64
    (Path(klasor) / f"{kt.kayit_adi(gun)}.json").write_text(json.dumps(bilgi), encoding="utf-8")


G = date(2026, 12, 12)
with tempfile.TemporaryDirectory() as d:
    sesk, cik = Path(d) / "ses", Path(d) / "kitap"
    sesk.mkdir()
    with contextlib.redirect_stdout(io.StringIO()) as out:
        meta = kt.hazirla(cik, G, sesk)   # kayıt yok
    esit(meta["seslendirme"], None, "kayıt yok: sessiz")
    esit(cagri["seslendirme"], None, "kayıt yok: yalnız müzik yolu")
    esit(cagri["kare_sn"], list(kt.SESSIZ_KARE_SN), "kayıt yok: sessiz sahne süreleri")
    esit(rozet, [], "kayıt yok: rozet yok")
    esit(ses.ACIKLAMA_SATIRI in meta["aciklama"], False, "kayıt yok: açıklamada yapay zekâ satırı yok")
    esit("::warning::" in out.getvalue(), True, "kayıt yok: uyarı yazılır")
    esit(json.loads((cik / "kitap.json").read_text(encoding="utf-8"))["sayi"], 20, "kitap.json yazıldı")

    kayit_kur(sesk, G, 20, bozuk=True)
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit((meta["seslendirme"], cagri["seslendirme"]), (None, None), "bozuk kayıt (sha): yalnız müzik")

    kayit_kur(sesk, G, 13)   # başka sayının kaydı
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit(meta["seslendirme"], None, "başka sayının kaydı: yalnız müzik")

    kayit_kur(sesk, G, 20)
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit(meta["seslendirme"], "Orus", "onaylı kayıt: sesli")
    esit(Path(cagri["seslendirme"]).name, "ses-2026-12-12.wav", "onaylı kayıt kullanıldı")
    esit((cagri["kare_sn"], cagri["sure"]), ([5.0, 4.0, 5.5, 5.75], 20.25), "sahneler kaydın süreleriyle")
    esit(rozet, [kt.ROZET_Y], "sesli: rozet eklendi")
    esit(ses.ACIKLAMA_SATIRI in meta["aciklama"], True, "sesli: açıklamada yapay zekâ satırı")
    esit(ses.ACIKLAMA_SATIRI in meta["aciklama_gonderi"], False, "gönderi açıklamasında yapay zekâ satırı yok")

    def kirik(*a, **k):
        if k.get("seslendirme"):
            raise RuntimeError("ffmpeg")
        return sahte_video(*a, **k)
    main.hareketli_video_uret = kirik
    rozet.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        meta = kt.hazirla(cik, G, sesk)
    esit((meta["seslendirme"], rozet), (None, []), "sesli video düşerse yalnız müzik, rozet yok")
    main.hareketli_video_uret = sahte_video
    esit(main._MUZIK["parca"], None, "olağan müzik seçimi geri bırakıldı")


# ---------------------------------------------------------------- paylaşım: sıra, AI etiketi, hata yolları
class Sahte:
    """Instagram sahtesi. bozuk: kap kurulamayan türler; engel: media_publish'i yapıp ErisimEngeli dönen türler (içerik
    yine de çıkar); engel_cikmaz: ErisimEngeli dönen ve çıkmayan türler; okuma_hata: me/media'nın ilk kaç okuması hata."""
    def __init__(self, bozuk=(), var=(), engel=(), engel_cikmaz=(), okuma_hata=0):
        self.olay, self.bozuk, self.var = [], set(bozuk), list(var)
        self.engel, self.engel_cikmaz, self.okuma_hata = set(engel), set(engel_cikmaz), okuma_hata
        self.yayim, self.okuma = [], 0

    def __call__(self, yontem, yol, **p):
        if yol == "me/media":
            self.okuma += 1
            if self.okuma <= self.okuma_hata:
                raise RuntimeError("okunamadı")
            return {"data": self.var}
        if yol.endswith("/media"):
            tur = "hikaye" if p.get("media_type") == "STORIES" else ("reels" if p.get("media_type") == "REELS" else "gonderi")
            if tur in self.bozuk:
                raise RuntimeError(f"{tur} bozuk")
            self.olay.append((tur, p))
            return {"id": tur}
        if yol.endswith("media_publish"):
            tur = p["creation_id"]
            self.yayim.append(tur)
            if tur in self.engel or tur in self.engel_cikmaz:
                if tur in self.engel:   # Instagram paylaştı ama hata döndü
                    self.var.append({"id": "x", "caption": META["aciklama"], "timestamp": "2026-12-12T07:06:00+0000",
                                     "media_product_type": "REELS" if tur == "reels" else "FEED",
                                     "media_type": "VIDEO" if tur == "reels" else "IMAGE"})
                    self.engel.discard(tur)
                raise main.ErisimEngeli("API access blocked")
            return {"id": "m-" + tur}
        return {}


main.hesap_bilgisi = lambda: {"user_id": "u"}
main._url_hazir_mi = lambda *a, **k: None
main._hazir_olmasini_bekle = lambda *a, **k: None
main._ai_etiketi_bildir = lambda *a, **k: None


def paylas(meta, istek, simdi):
    main._istek = istek
    main._GORUNEN[0] = 0
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "kitap.json").write_text(json.dumps(meta), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            return kt.yayinla(d, "https://site.example", simdi=simdi)


META = {"tur": "kitap", "gun": "2026-12-12", "sayi": 20, "dosya": "k.mp4", "kapak": "k.jpg", "kapak_ms": 1000,
        "gonderi": "g.jpg", "aciklama": kt.aciklama(20, True, "x"), "aciklama_gonderi": kt.aciklama(20, False, "x", True),
        "seslendirme": "Orus", "muzik": "Daybreak"}
SAAT = datetime(2026, 12, 12, 10, 8, tzinfo=TR)
s = Sahte()
esit(paylas(META, s, SAAT), 3, "Reels + hikâye + gönderi = 3")
esit([o[0] for o in s.olay], ["reels", "hikaye", "gonderi"], "sıra: Reels → hikâye → gönderi")
esit(s.olay[0][1].get("is_ai_generated"), "true", "sesli Reels yapay zekâ etiketiyle")
esit("is_ai_generated" in s.olay[2][1], False, "gönderide AI etiketi yok")
esit(ses.ACIKLAMA_SATIRI in s.olay[2][1]["caption"], False, "gönderi açıklamasında yapay zekâ satırı yok")
esit(main.ACIKLAMA_TELIF in s.olay[0][1]["caption"] and main.ACIKLAMA_TELIF in s.olay[2][1]["caption"], True,
     "Reels ve gönderide telif satırı")
s = Sahte()
paylas(dict(META, seslendirme=None), s, SAAT)
esit("is_ai_generated" in s.olay[0][1], False, "yalnız müzikli Reels'te AI etiketi yok")
s = Sahte(bozuk={"reels"})
esit(paylas(META, s, SAAT), 1, "Reels düşerse hikâye gitmez, gönderi gider")
esit([o[0] for o in s.olay], ["gonderi"], "Reels hatası gönderiyi durdurmaz")
s = Sahte(bozuk={"hikaye"})
esit(paylas(META, s, SAAT), 2, "hikâye düşerse Reels ve gönderi kalır")
s = Sahte(var=[{"id": "9", "caption": META["aciklama"], "timestamp": "2026-12-12T07:06:00+0000",
                "media_product_type": "REELS", "media_type": "VIDEO"}])
esit((paylas(META, s, SAAT), [o[0] for o in s.olay]), (1, ["gonderi"]), "bugün Reels varsa yeniden gitmez (hikâye de)")
s = Sahte()
esit((paylas(META, s, datetime(2026, 12, 13, 10, 0, tzinfo=TR)), s.olay), (0, []), "başka gün paylaşılmaz")
esit((paylas(META, s, datetime(2026, 12, 12, 18, 30, tzinfo=TR)), s.olay), (0, []), "18:00'den sonra paylaşılmaz")
esit(kt.yayinla("/olmayan-klasor", "https://x"), 0, "kitap.json yoksa hiçbir şey yapmaz")
# Bağımsız denetim (9 Aralık 2026): geçici engelde çift paylaşım olmasın
s = Sahte(engel={"reels", "gonderi"})
esit(paylas(META, s, SAAT), 3, "publish hata döndü ama çıktı: sayılır, hikâye gider")
esit(s.yayim, ["reels", "hikaye", "gonderi"], "hata dönüp çıkan Reels ve gönderi ikinci kez yayımlanmadı")
s = Sahte(engel_cikmaz={"reels"})
esit(paylas(META, s, SAAT), 1, "Reels iki kez engel, çıkmadı: hikâye yok, gönderi gider")
esit(s.yayim, ["reels", "reels", "gonderi"], "Reels çıkmadığı görülünce yalnız bir kez daha denendi")
s = Sahte(engel_cikmaz={"hikaye"})
esit((paylas(META, s, SAAT), s.yayim.count("hikaye")), (2, 1), "hikâye engelde yeniden denenmez")
s = Sahte(okuma_hata=3)
esit((paylas(META, s, SAAT), s.olay, s.okuma), (0, [], 3), "bugünkü gönderiler 3 denemede okunamazsa kitap paylaşılmaz")
s = Sahte(okuma_hata=2)
esit(paylas(META, s, SAAT), 3, "2 okuma hatası sonra okununca paylaşılır")
s = Sahte(engel_cikmaz={"gonderi"})
esit(paylas(META, s, SAAT), 2, "gönderi iki kez engel: Reels + hikâye kalır")
s = Sahte()
esit((paylas(META, s, datetime(2026, 12, 12, 10, 56, tzinfo=TR)), s.olay), (0, []),
     "olağan paylaşım hedeften 60 dk sonra bittiyse kitap gitmez")
esit(paylas(META, Sahte(), datetime(2026, 12, 12, 10, 54, tzinfo=TR)), 3, "hedeften 59 dk sonra gider")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 44, tzinfo=TR)), True, "09:44: hedefe 11 dk, üretilir")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 46, tzinfo=TR)), False, "09:46: hedefe 9 dk, üretilmez")
esit(kt.URETIM_PAYI_DK > 8, True, "üretim payı adım sınırından (8 dk) büyük")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 15, tzinfo=TR)), True, "09:15: üretime vakit var")
esit(kt.zaman_var("hafta", datetime(2026, 12, 12, 9, 52, tzinfo=TR)), False, "09:52: olağan paylaşım öne")


# ---------------------------------------------------------------- günlük sınır muafiyeti (KITAP_TANITIM_MUAF)
def calisma(i, zaman, adlar):
    return {"id": i}, [{"name": "yayinla", "status": "completed", "conclusion": "success", "completed_at": zaman}], adlar


def say_kur(kayitlar, simdi):
    cal = [c for c, _, _ in kayitlar]
    isler = {c["id"]: j for c, j, _ in kayitlar}
    eserler = {c["id"]: a for c, _, a in kayitlar}
    return lambda simdi_=None, **kw: sinir.paylasim_sayisi(cal, isler, simdi_ or simdi, 999, eserler)


def karar(tur, simdi, sayici):
    sinir.say = sayici
    with tempfile.NamedTemporaryFile("w+", delete=False) as f:
        yol = f.name
    os.environ["GITHUB_OUTPUT"] = yol
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            kod = sinir.kontrol(True, False, tur, "", simdi=simdi)
        cikti = dict(x.split("=", 1) for x in open(yol, encoding="utf-8").read().split())
    finally:
        os.environ.pop("GITHUB_OUTPUT", None)
        os.unlink(yol)
    return kod, cikti.get("hikaye")


AKSAM = datetime(2026, 12, 28, 16, 20, tzinfo=timezone.utc)   # 19:20 TR
sabah_28 = [calisma(1, "2026-12-28T07:12:00Z", ["onizleme-reels", "gorunen-1-2", "kitap-gorunen-1-3"])]
say = say_kur(sabah_28, AKSAM)
esit(sinir.toplam(say(AKSAM)), 2, "28 Ara: kitap içerikleri sayılmaz (sabah Reels + hikâye = 2)")
esit(karar("post", AKSAM, say), (0, "tam"), "28 Ara akşam özeti hikâyesiyle gider (hiçbir olağan içerik düşmez)")
sinir.KITAP_TANITIM_MUAF = False
esit(sinir.toplam(say(AKSAM)), 5, "muafiyet kapalıyken sayılırdı (2 + 3)")
esit(karar("post", AKSAM, say)[0], 1, "muafiyet kapalıyken akşam özeti onaysız dururdu")
sinir.KITAP_TANITIM_MUAF = True
diger = datetime(2026, 12, 14, 16, 20, tzinfo=timezone.utc)
say_d = say_kur([calisma(1, "2026-12-14T07:12:00Z", ["onizleme-reels", "gorunen-1-2", "kitap-gorunen-1-3"])], diger)
esit(sinir.toplam(say_d(diger)), 5, "kitap günü olmayan gün kitap içeriği sayılır (muafiyet yalnız 4 gün)")
cmt = datetime(2026, 12, 12, 8, 0, tzinfo=timezone.utc)
say_c = say_kur([calisma(1, "2026-12-12T07:15:00Z", ["onizleme-hafta", "gorunen-1-2", "kitap-gorunen-1-3"])], cmt)
esit(sinir.toplam(say_c(cmt)), 2, "12 Ara: haftalık özet 2, kitap sayılmaz")
esit(sinir._eserden(["gorunen-1-2", "kitap-gorunen-1-3"])[0], 2, "kitap eseri olağan sayıya karışmaz")
esit(sinir.GUNLUK_SINIR, 4, "genel sınır değişmedi")


# ---------------------------------------------------------------- iş akışı: korumalar ve sıra
import yaml  # noqa: E402
akis = yaml.safe_load((KOK / ".github" / "workflows" / "paylas.yml").read_text(encoding="utf-8"))
uret = [a.get("name") for a in akis["jobs"]["uret"]["steps"]]
yay = [a.get("name") for a in akis["jobs"]["yayinla"]["steps"]]
kitap_adim = [a for j in ("uret", "yayinla") for a in akis["jobs"][j]["steps"] if "Kitap" in (a.get("name") or "")]
esit(len(kitap_adim), 6, "altı kitap adımı")
for a in kitap_adim:
    esit(a.get("continue-on-error"), True, f"{a['name']}: hata olağan paylaşımı durdurmaz")
    esit("timeout-minutes" in a, True, f"{a['name']}: süre sınırı")
esit(uret.index("Kitap tanıtımı · üret") < uret.index("Hedef saate kadar bekle"), True,
     "kitap üretimi hedef saati beklerken (olağan paylaşımı geciktirmez)")
esit(uret.index("Kitap tanıtımı · siteye koy") < uret.index("Önizleme olarak sakla"), True, "kitap dosyaları sitede")
esit(yay.index("Kitap tanıtımı · paylaş (Reels, hikâye, gönderi)") > yay.index("Görünen içerik sayısını sakla"), True,
     "kitap olağan paylaşımdan ve sayısından sonra")
paylas_adim = next(a for a in akis["jobs"]["yayinla"]["steps"] if a.get("name", "").startswith("Kitap tanıtımı · paylaş"))
esit("steps.paylas.outcome == 'success'" in paylas_adim["if"], True, "olağan paylaşım gitmediyse kitap da gitmez")
esit("onay" in json.dumps(kitap_adim), False, "kitap adımları onay işaretini kullanmaz")
uret_adim = next(a for a in akis["jobs"]["uret"]["steps"] if a.get("name") == "Kitap tanıtımı · üret")
esit(0 <= uret_adim["run"].find("zaman-var") < uret_adim["run"].find("indirilecekler"), True,
     "zaman denetimi indirmeden önce")
esit(uret_adim["timeout-minutes"] < kt.URETIM_PAYI_DK, True, "üret adımının sınırı üretim payından kısa")
esit(any("kitap" in (c.get("cron") or "") for c in akis[True]["schedule"]), False, "yeni cron yok")

# ---------------------------------------------------------------- telif
for yol in ("bot/kitap_tanitim.py", "bot/test_kitap_tanitim.py", "templates/kitap.html", "templates/kitap-gonderi.html"):
    esit("Tüm hakları saklıdır" in (KOK / yol).read_text(encoding="utf-8").splitlines()[0], True, f"{yol}: telif satırı")
esit(kt.KAPAK.exists(), True, "kapak görseli depoda")
print(f"test_kitap_tanitim: {gecen} sınama geçti")
