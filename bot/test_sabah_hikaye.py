# © 2026 Günlük Gümüş (gunlukgumus.com) · Tüm hakları saklıdır / All rights reserved. İzinsiz kopyalanamaz ve kullanılamaz; ayrıntı: LICENSE
"""Sabah hikâyesi (#56) sınamaları: paylaşım (main._yayinla) ve günlük sınır sayımı (sinir.kontrol). Ağ yok.
Çalıştır: python bot/test_sabah_hikaye.py

Rıdvan, 27 Kasım 2026 14:57: "Adam sabah bakıyor 71 lira. Akşamdan kalan reals 67 lira. Çünkü sabah reals çıkmıyor.
Sanırım sabah reals çıkması gerekiyor." Sabah Reels'i hikâyeye de gider; hikâye hatası Reels'i ve günün öbür
paylaşımlarını bozmaz, hikâye iki kez gitmez; günlük sınırda 1 sayılır ve söz verilmiş paylaşımlara yer ayırır.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import main  # noqa: E402
import sinir  # noqa: E402

gecen = 0


def esit(a, b, ad):
    global gecen
    assert a == b, f"{ad}: {a!r} != {b!r}"
    gecen += 1


def utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


# ---------------------------------------------------------------- sabah hikâyesi paylaşımı (main._yayinla)
cagrilar = []
hikaye_hata = [None]


def sahte_istek(yontem, yol, **kw):
    cagrilar.append((yol, kw.get("media_type"), kw.get("is_ai_generated")))
    if kw.get("media_type") == "STORIES":
        if hikaye_hata[0]:
            raise hikaye_hata[0]
        return {"id": "hk"}
    if yol.endswith("/media_publish"):
        return {"id": "9001" if kw.get("creation_id") == "hk" else "8001"}
    if yol == "me/media":
        return {"data": []}
    return {"id": "rk", "permalink": "p"}


main._istek = sahte_istek
main.hesap_bilgisi = lambda: {"user_id": "u"}
main._url_hazir_mi = lambda *a, **k: None
main._hazir_olmasini_bekle = lambda *a, **k: None
main._reels_konteyneri = lambda kid, url, meta, taban: sahte_istek("POST", f"{kid}/media", media_type="REELS")


def paylas(meta, hikaye_env=None, bekle_dk=0):
    cagrilar.clear()
    main._GORUNEN[0] = 0
    with tempfile.TemporaryDirectory() as d:
        if hikaye_env:
            os.environ["HIKAYE"] = hikaye_env
        (Path(d) / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
        cikti = io.StringIO()
        try:
            with contextlib.redirect_stdout(cikti):
                main.yayinla(Path(d), "https://ornek.test/", bekle_dk)
        finally:
            os.environ.pop("HIKAYE", None)
    hikaye_sayisi = sum(1 for y, t, _ in cagrilar if t == "STORIES")
    return main._GORUNEN[0], hikaye_sayisi, cikti.getvalue()


reels = {"tur": "reels", "dosya": "reels.mp4", "aciklama": "a"}
esit(main.SABAH_HIKAYE, sinir.SABAH_HIKAYE, "main ve sinir sabah hikâyesi ayarı aynı")
esit("reels" in main.HIKAYE_TURLERI, main.SABAH_HIKAYE, "sabah Reels'i hikâye türlerinde")
n, h, log = paylas(reels)
esit((n, h), (2, 1), "sabah: Reels + hikâye = 2")
esit([u for u, t, _ in cagrilar if t == "STORIES"], ["u/media"], "sabah hikâyesi bir kez, akşamla aynı yoldan")
esit(any(ai for _, t, ai in cagrilar if t == "STORIES"), False, "müzikli sabah Reels'i: hikâyede yapay zekâ etiketi yok")
n, h, log = paylas(reels, "yok")
esit((n, h), (1, 0), "sınır: sabah hikâyesi düşer, Reels gider")
esit("BİLEREK" in log, True, "sabah hikâyesi düşünce günlükte bilerek yazar")

# Hikâye hatası Reels'i bozmaz, yeniden deneme olmaz, çift paylaşım yok
hikaye_hata[0] = main.ErisimEngeli("Instagram API hatası (500): geçici")
n, h, log = paylas(reels)
esit((n, h), (1, 1), "hikâye geçici engel: Reels sayıldı, hikâye bir kez denendi")
esit(sum(1 for y, t, _ in cagrilar if t == "REELS"), 1, "hikâye hatasında Reels yeniden paylaşılmaz")
esit("::warning::Hikâye paylaşılamadı" in log, True, "hikâye hatası uyarı olarak yazılır")
hikaye_hata[0] = RuntimeError("Instagram API hatası (400): bozuk")
esit(paylas(reels)[:2], (1, 1), "kalıcı hikâye hatası: Reels gider")
hikaye_hata[0] = None

# Reels'ten önce geçici engel: yayinla baştan dener; hikâye yine bir kez gider
deneme = [0]
asil_reels_kabi = main._reels_konteyneri


def engelli_reels(kid, url, meta, taban):
    deneme[0] += 1
    if deneme[0] == 1:
        raise main.ErisimEngeli("Instagram API hatası (500): geçici")
    return sahte_istek("POST", f"{kid}/media", media_type="REELS")


main._reels_konteyneri = engelli_reels
main.YENIDEN_DENEME_SN = 0
with contextlib.redirect_stdout(io.StringIO()):
    sonuc = paylas(reels, bekle_dk=5)
esit(sonuc[:2], (2, 1), "Reels'ten önce geçici engel: yeniden denemede Reels + hikâye birer kez")
main._reels_konteyneri = asil_reels_kabi

# Yeniden çalıştırma (Re-run): Reels bugün Instagram'da varsa ne Reels ne hikâye ikinci kez gider
asil_ig = main.instagram_bugun_paylasildi
main.instagram_bugun_paylasildi = lambda meta, **kw: ("8001", "10:00")
n, h, log = paylas(reels)
esit(h, 0, "ikinci kilit: hikâye ikinci kez gitmez")
main.instagram_bugun_paylasildi = asil_ig


# ---------------------------------------------------------------- günlük sınır: hafta (sinir.kontrol)
def karar(simdi, tur, onceki, onay=False):
    """onceki: bugün paylaşılmış [(tür, sayı)] ya da [(tür, sayı, zaman)] → (çıkış, hikaye)"""
    kayit = [(i, x[2] if len(x) > 2 else simdi - timedelta(hours=1), "paylaşıldı", x[0], x[1])
             for i, x in enumerate(onceki)]
    sinir.say = lambda simdi=None, **kw: kayit
    with tempfile.NamedTemporaryFile("w+", delete=False) as f:
        yol = f.name
    os.environ["GITHUB_OUTPUT"] = yol
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            kod = sinir.kontrol(True, onay, tur, "", simdi=simdi)
        cikti = dict(x.split("=", 1) for x in open(yol, encoding="utf-8").read().split())
    finally:
        os.environ.pop("GITHUB_OUTPUT", None)
        os.unlink(yol)
    return kod, cikti.get("hikaye")


sinir.GUN_SINIRI = {}


def gun(simdiler, sira, onceki=None):
    """Günün zamanlı çalıştırmaları sırayla; her biri kontrol kararına göre sayılır. → (kararlar, toplam)"""
    onceki, kararlar = list(onceki or []), []
    for simdi, tur in zip(simdiler, sira):
        kod, hk = karar(simdi, tur, onceki)
        esit(kod, 0, f"{simdi:%d.%m %H:%M} {tur} onaysız gider")
        kararlar.append(hk)
        onceki.append((tur, sinir.HIKAYESIZ[tur] if hk == "yok" else sinir.TAHMIN[tur], simdi))
    return kararlar, sum(x[1] for x in onceki)


def saatler(y, a, g):
    return [utc(y, a, g, 7, 0), utc(y, a, g, 11, 0), utc(y, a, g, 17, 0)]   # 10:00, 14:00, 20:00 TR


# Rıdvan, 30 Kasım 2026 14:32 "3- b": SABAH_HIKAYE_5E_IZIN açık (B). Kapalı hâl (A) ayar yerelde kapatılarak sınanır.
esit(sinir.SABAH_HIKAYE_5E_IZIN, True, "ayar açık (Rıdvan: 3- b)")


def a_hali():
    """SABAH_HIKAYE_5E_IZIN kapalı (A; ayar yerelde kapatılır): 1–3 Aralık 2026 gerçek takvimi."""
    esit(sinir.SABAH_HIKAYE_5E_IZIN, False, "A: 5. yer kapalı")
    # Salı 1 Aralık: aylık özet günü → sabah R + aylık özet + aylık hikâyesi + akşam özeti (hikâyesiz) = 4
    esit(sinir.ogle_plani(datetime(2026, 12, 1).date()), ("ay", 2), "1 Aralık aylık özet günü")
    esit(gun(saatler(2026, 12, 1), ["reels", "ay", "post"]), (["yok", "tam", "yok"], 4),
         "A, 1 Aralık (aylık): sabah ve akşam hikâyesi düşer, aylık hikâyesi kalır, 4")
    # Çarşamba 2 Aralık: rehber #9 → sabah R + rehber R + rehber hikâye videosu + akşam özeti (hikâyesiz) = 4
    esit(sinir.ogle_plani(datetime(2026, 12, 2).date()), ("bilgi", 2), "2 Aralık çarşamba rehber günü")
    esit(gun(saatler(2026, 12, 2), ["reels", "bilgi", "post"]), (["yok", "tam", "yok"], 4),
         "A, 2 Aralık (rehber): sabah ve akşam hikâyesi düşer, rehber hikâyesi kalır, 4")
    # Perşembe 3 Aralık: olağan gün, sabah R + H, akşam G + H = 4
    esit(gun([utc(2026, 12, 3, 7, 0), utc(2026, 12, 3, 17, 0)], ["reels", "post"]), (["tam", "tam"], 4),
         "A, 3 Aralık (olağan): 4, hiçbir hikâye düşmez")


sinir.SABAH_HIKAYE_5E_IZIN = False   # ---- A (kapalı) bölümü
a_hali()
# Önceden var olan durum (A, #56'dan önce de vardı): rehber 2 hikâye videosu → sabah R 1 + rehber 3 = 4; akşam özeti
# hikâyesiz de 5. olur ve onaysız durur, onayla hikâyesiyle 6.
esit(karar(utc(2026, 12, 2, 17, 0), "post", [("reels", 1), ("bilgi", 3)]), (1, "tam"), "A, rehber 2 video: onaysız durur")
esit(karar(utc(2026, 12, 2, 17, 0), "post", [("reels", 1), ("bilgi", 3)], onay=True), (0, "tam"),
     "A, rehber 2 video: onayla hikâyesiyle (6; değişmedi)")
# Sabah hikâyesi rehber gününde kalsaydı akşam özeti hikâyesiz de 5. olur, onaysız DURURDU (yer ayırmanın nedeni)
esit(karar(utc(2026, 12, 2, 17, 0), "post", [("reels", 2), ("bilgi", 2)]), (1, "tam"),
     "rehber günü sabah hikâyesi gitseydi akşam özeti dururdu")
# Arşiv Reels'i günü (25 Kasım 2026 düzeni): sabah hikâyesi kalır, akşam hikâyesi düşer
esit(sinir.ogle_plani(datetime(2026, 11, 25).date()), ("kisa", 1), "25 Kasım arşiv günü")
esit(gun(saatler(2026, 11, 25), ["reels", "kisa", "post"]), (["tam", "tam", "yok"], 4),
     "arşiv günü: sabah hikâyesi kalır, akşam hikâyesi düşer, 4")
# Sabah Reels'i geç gelirse (14:00 dilimi gitmiş) yeniden yer ayrılmaz
esit(karar(utc(2026, 12, 2, 12, 0), "reels", [("bilgi", 2)]), (0, "yok"),
     "geç sabah Reels'i: 2 + 2 + akşam 1 = 5 → hikâyesiz")
esit(karar(utc(2026, 12, 3, 18, 0), "reels", [("post", 2)]), (0, "tam"), "akşam gitmişse akşama yer ayrılmaz")
esit(karar(utc(2026, 12, 2, 7, 0), "reels", [("post", 2)], onay=True), (0, "yok"),
     "onay sabah hikâyesine akşam özetinin yerini vermez")
# Cumartesi/pazar sabah Reels'i yok; haftalık özet etkilenmez
esit(karar(utc(2026, 12, 5, 7, 0), "hafta", []), (0, "tam"), "cumartesi haftalık özet + hikâyesi")

# Ö1 — gece yarısı kuralı: dünkü akşam özeti GitHub gecikmesiyle 00:44'te gitti (gönderi + hikâye = 2, bugüne sayılır).
# Gündüz sabah çalıştırması onu "bugünün akşam özeti gitti" saymamalı; yoksa 20:00 için yer ayrılmaz, sabah hikâyesi
# gider (2 + 2 = 4) ve 20:00 akşam özeti hikâyesiz de 5. olup onaysız DURURDU.
gece = ("post", 2, utc(2026, 12, 2, 21, 44))   # 3 Aralık 00:44 TR
esit(sinir._bugun_gitmis([(1, gece[2], "paylaşıldı", "post", 2)], gunduz=True), set(),
     "gündüz: gece giden akşam özeti bugün gitmiş sayılmaz")
esit(sinir._bugun_gitmis([(1, gece[2], "paylaşıldı", "post", 2)], gunduz=False), {"post"},
     "gece içindeki çalıştırma o gece gideni görür")
esit(sinir.sabah_rezervi("reels", utc(2026, 12, 3, 7, 0), [(1, gece[2], "paylaşıldı", "post", 2)])[0], 1,
     "00:44'te gitmiş dünkü özete rağmen 20:00 için 1 ayrılır")
k, t = gun([utc(2026, 12, 3, 7, 0), utc(2026, 12, 3, 17, 0)], ["reels", "post"], onceki=[gece])
esit((k, t), (["yok", "yok"], 4),
     "00:44'te 2 sayılmış gün: sabah hikâyesi düşer, 20:00 akşam özeti onaysız durmaz (hikâyesiz), 4")

# Takvim okunamazsa güvenli taraf
import bilgi as _bilgi  # noqa: E402
_eski = _bilgi.bugunun_bolumu


def _bozuk(g):
    raise ValueError("bozuk")


_bilgi.bugunun_bolumu = _bozuk
with contextlib.redirect_stdout(io.StringIO()):
    esit(sinir.ogle_plani(datetime(2026, 12, 3).date()), ("?", 2), "takvim okunamazsa 14:00'e 2 ayrılır")
_bilgi.bugunun_bolumu = _eski

# ---------------------------------------------------------------- SABAH_HIKAYE_5E_IZIN açık (B; Rıdvan "3- b", kalıcı ayar)
sinir.SABAH_HIKAYE_5E_IZIN = True
try:
    # Salı 1 Aralık (aylık): sabah R + H, aylık + hikâyesi, akşam özeti hikâyesiz = 5
    esit(gun(saatler(2026, 12, 1), ["reels", "ay", "post"]), (["tam", "tam", "yok"], 5),
         "B, 1 Aralık (aylık): sabah hikâyesi gider, akşam hikâyesi yine düşer, 5")
    # Çarşamba 2 Aralık (rehber): sabah R + H, rehber R + hikâye videosu, akşam özeti hikâyesiz = 5
    esit(gun(saatler(2026, 12, 2), ["reels", "bilgi", "post"]), (["tam", "tam", "yok"], 5),
         "B, 2 Aralık (rehber): sabah hikâyesi gider, akşam hikâyesi yine düşer, 5")
    # Perşembe 3 Aralık: olağan gün değişmez
    esit(gun([utc(2026, 12, 3, 7, 0), utc(2026, 12, 3, 17, 0)], ["reels", "post"]), (["tam", "tam"], 4),
         "B, 3 Aralık (olağan): 4, 5. yer yok")
    gunun_4u = [("reels", 2), ("bilgi", 2)]
    # Onay işaretiyle 6'ya çıkılmaz: akşam özeti onaylı da hikâyesiz gider
    esit(karar(utc(2026, 12, 2, 17, 0), "post", gunun_4u, onay=True), (0, "yok"), "B: onayla da akşam hikâyesi yok (6 değil)")
    # Başka hiçbir içerik 5. olarak gidemez
    esit(karar(utc(2026, 12, 2, 15, 0), "kisa", gunun_4u), (1, "tam"), "B: elle başka içerik 5. olarak gidemez")
    esit(karar(utc(2026, 12, 2, 15, 0), "tanitim", gunun_4u), (1, "tam"), "B: tanıtım Reels'i 5. olarak gidemez")
    esit(karar(utc(2026, 12, 2, 11, 0), "bilgi", [("reels", 2)])[1], "tam", "B: rehber Reels + hikâye videosu 4'e kadar")
    # Sabah hikâyesi gitmediyse (düştüyse) akşam 5. yeri kullanamaz: akşam özeti normal kuralla
    esit(karar(utc(2026, 12, 2, 17, 0), "post", [("reels", 1), ("bilgi", 2)]), (0, "yok"),
         "B: sabah hikâyesi gitmediyse akşam 4. olarak hikâyesiz")
    esit(karar(utc(2026, 12, 2, 17, 0), "post", [("reels", 1), ("bilgi", 2), ("hikaye", 1)]), (1, "tam"),
         "B: sabah hikâyesi gitmediyse 5. yer yok, akşam 5. olacaksa durur")
    # Olağan günde 5. yer yok
    esit(karar(utc(2026, 12, 3, 17, 0), "post", [("reels", 2), ("hikaye", 1)]), (0, "yok"),
         "B: olağan günde akşam 4. olarak hikâyesiz")
    esit(karar(utc(2026, 12, 3, 17, 0), "post", [("reels", 2), ("hikaye", 2)]), (1, "tam"),
         "B: olağan günde 5. yer yok, akşam 5. olacaksa durur")
    # Arşiv günü 5. yer günü değil
    esit(gun(saatler(2026, 11, 25), ["reels", "kisa", "post"]), (["tam", "tam", "yok"], 4), "B: arşiv günü değişmez")
    # K-a: rehber bölümü 2 hikâye videosu (rehber 3 sayılır; önceden var olan durum). Sabah R + H 2 + rehber 3 = 5:
    # akşam özeti onaysız durur; onayla HİKÂYESİZ 6. olarak gider (7 olmaz).
    iki_video = [("reels", 2), ("bilgi", 3)]
    esit(karar(utc(2026, 12, 2, 17, 0), "post", iki_video), (1, "tam"), "B, rehber 2 video: akşam özeti onaysız durur")
    esit(karar(utc(2026, 12, 2, 17, 0), "post", iki_video, onay=True), (0, "yok"),
         "B, rehber 2 video: onaylı akşam özeti hikâyesiz (gün 6, 7 değil)")
    esit(karar(utc(2026, 12, 1, 17, 0), "post", [("reels", 2), ("ay", 2), ("hikaye", 1)], onay=True), (0, "yok"),
         "B, aylık günü 5 doluyken onaylı akşam özeti hikâyesiz")
    # Sabah hikâyesi gitmediyse onay her zamanki gibi (hikâyesiyle) — 5. yer kullanılmadı
    esit(karar(utc(2026, 12, 2, 17, 0), "post", [("reels", 1), ("bilgi", 3), ("hikaye", 1)], onay=True), (0, "tam"),
         "B, sabah hikâyesi gitmediyse onay her zamanki gibi")
    # Ö1 açık hâlde de: gece giden dünkü özet sabah hikâyesi sayılmaz (tür post)
    esit(sinir.sabah_5e_izin("post", utc(2026, 12, 2, 17, 0), [(1, utc(2026, 12, 1, 22, 0), "paylaşıldı", "reels", 2)]),
         0, "B: gece giden Reels bugünün sabah hikâyesi sayılmaz")
finally:
    sinir.SABAH_HIKAYE_5E_IZIN = False
a_hali()   # kapatılınca davranış yine A
sinir.SABAH_HIKAYE_5E_IZIN = True

print(f"Tamam: {gecen} sınama geçti.")
